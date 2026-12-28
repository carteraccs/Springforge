import datetime, pathlib, plistlib, subprocess, os, json
from layout import ROOT,read,encode,digest,save
from editor import validate
STORE=ROOT/'private'; STORE.mkdir(mode=0o700,exist_ok=True)

def unique(prefix): return STORE/(prefix+'-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.plist')
def device_id():
    ids=subprocess.check_output(['idevice_id','-l'],text=True).splitlines()
    if len(ids)!=1: raise RuntimeError('Connect exactly one USB iPhone')
    return ids[0].strip()
def snapshot():
    uid=device_id(); data=read()
    if device_id()!=uid: raise RuntimeError('Connected device changed')
    return uid,data

def preview(before,after,uid):
    validate(before,after); path=unique('preview');save(path,{'device':uid,'base':digest(before),'layout':after});return path

def load_record(path):
    path=pathlib.Path(path).resolve()
    if path.parent!=STORE.resolve(): raise ValueError('Choose a local private preview or backup')
    record=plistlib.loads(path.read_bytes())
    if not isinstance(record,dict) or not {'device','base','layout'}<=record.keys(): raise ValueError('Invalid record')
    return record

def apply(path,restore=False):
    record=load_record(path);uid,before=snapshot()
    if uid!=record['device']: raise ValueError('Record belongs to another phone')
    if not restore and digest(before)!=record['base']: raise ValueError('Layout changed; create a new preview')
    after=validate(before,record['layout']); backup=unique('backup');save(backup,{'device':uid,'base':digest(before),'layout':before})
    if device_id()!=uid: raise RuntimeError('Device changed before write')
    subprocess.run([str(ROOT/'bridge'),'write'],input=encode(after),check=True)
    _,actual=snapshot()
    if actual!=after: raise RuntimeError(f'Write not verified. Stop and inspect. Backup: {backup}')
    return backup
