import unittest
from editor import *
class EditorTest(unittest.TestCase):
 def setUp(self):
    self.a={'displayIdentifier':'a'};self.b={'displayIdentifier':'b'};self.f={'displayName':'Old','iconLists':[[{'displayIdentifier':'c'}]],'listType':'folder'};self.w={'widget':'one','size':'small'};self.v={'widget':'two','size':'small'};self.d=[[],[self.a,self.b,self.f,self.w,self.v]]
 def test_folder(self):
    out=create_folder(self.d,'New',[(1,0),(1,1)],(1,2));validate(self.d,out);self.assertEqual(out[1][0]['displayName'],'New');self.assertEqual(len(self.d[1]),5)
 def test_widget(self):validate(self.d,swap(self.d,1,3,1,4))
 def test_bad_widget(self):
    with self.assertRaises(ValueError):swap(self.d,1,0,1,3)
 def test_missing(self):
    with self.assertRaises(ValueError):validate(self.d,[[],[self.a]])
 def test_dock(self):
    with self.assertRaises(ValueError):swap(self.d,0,0,1,0)
 def test_unknown_folder(self):
    self.f['id']='unique'
    with self.assertRaises(ValueError):create_folder(self.d,'New',[(1,0),(1,1)],(1,2))
if __name__=='__main__':unittest.main()
