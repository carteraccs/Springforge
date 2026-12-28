import unittest
from layout import plan,describe
class Test(unittest.TestCase):
 def test_swap(self):
  a={'displayIdentifier':'a'};b={'displayIdentifier':'b'};w={'widget':'x'};d=[[a],[a,w,b]]
  self.assertEqual(plan(d,['b','a']),[[a],[b,w,a]])
  self.assertEqual(d[1],[a,w,b])
 def test_missing(self):
  with self.assertRaises(ValueError):plan([[],[{'displayIdentifier':'a'}]],[])
if __name__=='__main__':unittest.main()
