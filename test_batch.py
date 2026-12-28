import unittest
from batch import build,describe_all
from editor import validate

def a(k):return {'displayIdentifier':k}
class Batch(unittest.TestCase):
 def setUp(self):
  self.d=[[a('dock')],[{'displayName':'Old','iconLists':[[a('nested')]]},a('a'),a('b'),a('c')],[a('d'),a('e'),a('f')],[{'widget':'x'},a('g')],[a('h'),a('i')]]
 def test_groups(self):
  out=build(self.d,[{'name':'One','bundle_ids':['a','d']},{'name':'Two','bundle_ids':['b','e']}],compact=True)
  validate(self.d,out);validate(out,self.d)
  self.assertEqual(out[3],self.d[3]);self.assertEqual(out[0],self.d[0]);self.assertLess(len(out),len(self.d))
  names=[x.get('displayName') for row in out for x in row];self.assertIn('One',names);self.assertIn('Two',names)
 def test_nested(self):self.assertEqual(describe_all(self.d)[1][0]['contents'][0][0]['bundle_id'],'nested')
 def test_protected(self):
  with self.assertRaises(ValueError):build(self.d,[{'name':'No','bundle_ids':['a','g']}])
 def test_duplicate(self):
  with self.assertRaises(ValueError):build(self.d,[{'name':'No','bundle_ids':['a','a']}])
 def test_order(self):
  out=build(self.d,[],['i','h','g','f','e','d','c','b','a']);self.assertEqual(out[1][1],a('i'));self.assertEqual(out[3],self.d[3])
