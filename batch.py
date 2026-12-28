"""Batch plans operate on stable bundle IDs and never write to the device."""
import copy
from editor import pages, app, folder, widget, create_folder, get, validate

def describe_all(data):
    def item(x):
        out={'type':'app' if app(x) else 'folder' if folder(x) else 'widget' if widget(x) else 'opaque'}
        if isinstance(x,dict):
            out['name']=str(x.get('displayName',x.get('displayIdentifier',out['type'])))
            if app(x): out['bundle_id']=x['displayIdentifier']
            if folder(x):
                out['cloneable']=not (set(x)-{'displayName','iconLists','listType'}) and x.get('listType') in (None,'folder')
                out['contents']=[[item(y) for y in p] for p in x['iconLists']]
        else: out['name']=str(x)
        return out
    return [[dict(item(x),page=p,slot=s) for s,x in enumerate(row)] for p,row in enumerate(pages(data))]

def direct(data):
    result={}
    for p,row in enumerate(pages(data)[1:],1):
        for s,x in enumerate(row):
            if app(x):
                k=x['displayIdentifier']
                if k in result: raise ValueError('Duplicate direct bundle ID: '+k)
                result[k]=(p,s)
    return result

def protected(data):
    return {p: [x for x in row if not (app(x) or folder(x))] for p,row in enumerate(data) if p and any(not(app(x) or folder(x)) for x in row)}

def build(data,groups,order=None,compact=False):
    d=copy.deepcopy(pages(data)); locked=set(protected(data))
    used=set()
    for group in groups:
        ids=group['bundle_ids']; name=group['name']
        if len(ids)!=len(set(ids)) or used.intersection(ids): raise ValueError('Repeated group member')
        used.update(ids)
        loc=direct(d)
        if any(k not in loc for k in ids): raise ValueError('Group contains missing or nested app')
        positions=[loc[k] for k in ids]
        if any(p in locked for p,s in positions): raise ValueError('Cannot group apps on pages containing widgets or unknown records')
        template=next(((p,s) for p,row in enumerate(d) if p for s,x in enumerate(row) if folder(x) and not(set(x)-{'displayName','iconLists','listType'}) and x.get('listType') in (None,'folder')),None)
        if template is None: raise ValueError('No compatible existing folder template')
        d=create_folder(d,name,positions,template)
    loc=direct(d)
    if order is not None:
        if len(order)!=len(set(order)) or set(order)!=set(loc): raise ValueError('Order must contain every remaining direct app exactly once')
        movable=[k for k in order if loc[k][0] not in locked]
        positions=sorted(loc[k] for k in movable)
        records=[copy.deepcopy(get(d,*loc[k])) for k in movable]
        for (p,s),x in zip(positions,records): d[p][s]=x
    if compact:
        # Fill earlier unprotected pages with later records, respecting original observed capacity.
        cap=max((len(row) for p,row in enumerate(data) if p and p not in locked),default=0)
        for p in range(1,len(d)):
            if p in locked: continue
            # Never infer more slots than the largest observed unprotected page.
            for q in range(p+1,len(d)):
                if q in locked: continue
                while len(d[p])<cap and d[q]: d[p].append(d[q].pop(0))
                if len(d[p])>=cap: break
        while len(d)>2 and not d[-1]: d.pop()
    if any(d[p]!=data[p] for p in locked): raise ValueError('Protected page changed')
    return validate(data,d)
