import unittest
from editor import rename_folder,folder_swap,alphabetical,validate
class VisualEditorTest(unittest.TestCase):
 def setUp(self):
    self.a={'displayIdentifier':'a','displayName':'Zebra'};self.b={'displayIdentifier':'b','displayName':'Alpha'};self.f={'displayName':'Folder','iconLists':[[self.a,self.b]]};self.data=[[],[self.f,{'displayIdentifier':'c','displayName':'Z'},{'displayIdentifier':'d','displayName':'A'}]]
 def test_rename(self):
    d=rename_folder(self.data,1,0,'Tools');self.assertEqual(d[1][0]['displayName'],'Tools');validate(self.data,d)
 def test_swap(self):
    d=folder_swap(self.data,1,0,(0,0),(0,1));self.assertEqual(d[1][0]['iconLists'][0][0],self.b);validate(self.data,d)
 def test_sort(self):
    d=alphabetical(self.data);self.assertEqual(d[1][1]['displayIdentifier'],'d');validate(self.data,d)
