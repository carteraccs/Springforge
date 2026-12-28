import argparse
from workflow import apply,snapshot,STORE,unique
from layout import save,digest
p=argparse.ArgumentParser();p.add_argument('action',choices=['apply','restore','backup']);p.add_argument('file',nargs='?');p.add_argument('--confirm',action='store_true');a=p.parse_args()
if a.action=='backup':
 uid,data=snapshot();path=unique('backup');save(path,{'device':uid,'base':digest(data),'layout':data});print(path)
else:
 if not a.confirm or not a.file:p.error('File and explicit --confirm required')
 print('Verified; previous layout saved at',apply(a.file,restore=a.action=='restore'))
