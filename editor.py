"""Conservative layout editing: preserve opaque records, never invent widgets."""
import copy, collections, plistlib

def pages(data):
    if not isinstance(data,list) or len(data)<2 or not all(isinstance(p,list) for p in data):
        raise ValueError('Unsupported layout: expected flat page arrays including dock')
    return data

def app(x):
    return isinstance(x,dict) and isinstance(x.get('displayIdentifier'),str) and 'iconLists' not in x and 'listType' not in x and not any('widget' in k.lower() for k in x)

def folder(x):
    return isinstance(x,dict) and isinstance(x.get('iconLists'),list) and all(isinstance(p,list) for p in x['iconLists'])

def widget(x):
    return isinstance(x,dict) and not app(x) and not folder(x) and any('widget' in k.lower() for k in x)

def get(data,p,s):
    pages(data)
    if not isinstance(p,int) or not isinstance(s,int) or p<1 or p>=len(data) or s<0 or s>=len(data[p]): raise ValueError('Invalid slot; dock excluded')
    return data[p][s]

def inventory(data):
    return [{'page':p,'slot':s,'type':'app' if app(x) else 'folder' if folder(x) else 'widget' if widget(x) else 'opaque','name':str(x.get('displayName',x.get('displayIdentifier','Widget' if widget(x) else 'Unknown'))) if isinstance(x,dict) else str(x),'bundle_id':x.get('displayIdentifier') if app(x) else None} for p,page in enumerate(pages(data)) if p for s,x in enumerate(page)]

def swap(data,p,s,q,t):
    a,b=get(data,p,s),get(data,q,t)
    if not ((app(a) or folder(a)) and (app(b) or folder(b)) or widget(a) and widget(b)):
        raise ValueError('Only app/folder swaps or same-size widget swaps supported')
    if widget(a):
        # Require explicit matching geometry metadata rather than guessing size.
        keys=[k for k in a if k.lower() in ('size','widgetsize','family','widgetfamily','width','height')]
        if not keys or any(a[k]!=b.get(k) for k in keys): raise ValueError('Widget size unknown or mismatched')
    d=copy.deepcopy(data);d[p][s],d[q][t]=d[q][t],d[p][s];return d

def create_folder(data,name,positions,template_position):
    pages(data)
    if not isinstance(name,str) or not name.strip() or len(name)>64: raise ValueError('Invalid folder name')
    if len(positions)<2 or len(positions)>9 or len(set(map(tuple,positions)))!=len(positions): raise ValueError('Select 2–9 unique apps')
    template=get(data,*template_position)
    if not folder(template): raise ValueError('An existing folder template is required')
    # Only the simple known folder schema can be cloned; IDs/metadata may not be duplicated.
    if set(template)-{'displayName','iconLists','listType'} or template.get('listType') not in (None,'folder'): raise ValueError('Unknown folder schema; refusing to clone')
    items=[get(data,*pos) for pos in positions]
    if not all(app(x) for x in items): raise ValueError('Only direct apps can be grouped')
    d=copy.deepcopy(data); f=copy.deepcopy(template);f['displayName']=name.strip();f['iconLists']=[copy.deepcopy(items)]
    # Replace first selected app and remove remaining selected apps, preserving order of other records.
    first=tuple(positions[0]); selected=set(map(tuple,positions))
    for p in range(1,len(d)):
        d[p]=[f if (p,s)==first else x for s,x in enumerate(d[p]) if (p,s)==first or (p,s) not in selected]
    return d

def leaves(data):
    result=[]
    def visit(x):
        if folder(x):
            for p in x['iconLists']:
                for y in p: visit(y)
        else: result.append(plistlib.dumps(x,sort_keys=True))
    for page in pages(data):
        for x in page: visit(x)
    return collections.Counter(result)

def validate(before,after):
    pages(before);pages(after)
    if before[0]!=after[0] or leaves(before)!=leaves(after): raise ValueError('Dock or item inventory changed')
    if len(before)!=len(after):
        def fixed(d):
            return [(p,s,x) for p,row in enumerate(d) if p for s,x in enumerate(row) if not (app(x) or folder(x))]
        if fixed(before)!=fixed(after): raise ValueError('Cannot change page count while moving protected records')
    return after

def rename_folder(data,p,s,name):
    if not folder(get(data,p,s)) or not name.strip() or len(name)>64: raise ValueError('Invalid folder or name')
    d=copy.deepcopy(data); d[p][s]['displayName']=name.strip(); return d

def folder_swap(data,p,s,a,b):
    d=copy.deepcopy(data); f=get(d,p,s)
    if not folder(f): raise ValueError('Not a folder')
    x,y=a; u,v=b
    if min(x,y,u,v)<0: raise ValueError('Invalid folder slot')
    f['iconLists'][x][y],f['iconLists'][u][v]=f['iconLists'][u][v],f['iconLists'][x][y]
    return d

def alphabetical(data):
    from layout import plan,describe
    return plan(data,[i['bundle_id'] for i in sorted(describe(data),key=lambda i:i['name'].casefold())])
