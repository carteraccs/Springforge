#!/usr/bin/env python3
import argparse, copy, datetime, hashlib, os, pathlib, plistlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parent

def read():
    return plistlib.loads(subprocess.check_output([str(ROOT/'bridge'),'read']))

def encode(data): return plistlib.dumps(data,sort_keys=True)
def digest(data): return hashlib.sha256(encode(data)).hexdigest()
def slots(data):
    if not isinstance(data,list): raise ValueError('Unsupported layout root')
    found=[]
    # Only direct app dictionaries on flat pages; never edit folders, widgets, or dock.
    for pi,page in enumerate(data):
        if pi==0 or not isinstance(page,list): continue
        for si,item in enumerate(page):
            if isinstance(item,dict) and isinstance(item.get('displayIdentifier'),str) and 'iconLists' not in item and 'listType' not in item and not any('widget' in k.lower() for k in item):
                found.append((pi,si,item))
    return found

def describe(data):
    return [{'page':p,'slot':s,'bundle_id':i['displayIdentifier'],'name':i.get('displayName',i['displayIdentifier'])} for p,s,i in slots(data)]

def plan(data,order):
    locations=slots(data); ids=[i['displayIdentifier'] for _,_,i in locations]
    if not ids or len(ids)!=len(set(ids)): raise ValueError('No unique supported app slots; layout format may be incompatible')
    if len(order)!=len(ids) or set(order)!=set(ids): raise ValueError('Order must contain every supported app exactly once')
    lookup={i['displayIdentifier']:i for _,_,i in locations}; out=copy.deepcopy(data)
    for (p,s,_),identifier in zip(locations,order): out[p][s]=copy.deepcopy(lookup[identifier])
    return out

def save(path,data):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as f: f.write(encode(data))

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('inspect'); b=sub.add_parser('backup');b.add_argument('file');a=sub.add_parser('apply');a.add_argument('file');a.add_argument('--expected-hash',required=True);a.add_argument('--confirm',action='store_true'); args=p.parse_args()
    current=read()
    if args.cmd=='inspect':
        import json;print(json.dumps({'hash':digest(current),'apps':describe(current)},indent=2));return
    if args.cmd=='backup':save(args.file,current);return
    if not args.confirm:raise ValueError('Explicit --confirm required')
    if digest(current)!=args.expected_hash:raise ValueError('Layout changed since preview; refusing write')
    proposed=plistlib.loads(pathlib.Path(args.file).read_bytes()); expected=plan(current,[i['bundle_id'] for i in describe(proposed)])
    if proposed!=expected:raise ValueError('Only reordering supported existing app slots is permitted')
    backup=ROOT/('backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.plist');save(backup,current);print('Backup:',backup,flush=True)
    subprocess.run([str(ROOT/'bridge'),'write'],input=encode(proposed),check=True)
    if read()!=proposed:raise RuntimeError('Device did not return expected layout; inspect before retrying')
    print('Verified layout')
if __name__=='__main__':
    try:main()
    except Exception as e: print(str(e),file=sys.stderr);sys.exit(1)
