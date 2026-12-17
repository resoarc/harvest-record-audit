import json
import tempfile
import unittest
from pathlib import Path
from declarative_record_audit import audit, load

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.spec = {"schema":1,"name":"Fixture","fields":{"amount":{"type":"integer"},"active":{"type":"boolean"}},"compare":["amount","active"],"protected":True}
        self.rows = [{"id":"a","amount":3,"active":True}]
    def test_equal(self):
        self.assertFalse(audit(self.spec,self.rows,self.rows,["a"])["review_required"])
    def test_changes(self):
        out=audit(self.spec,self.rows,[{"id":"a","amount":4,"active":True}],["a"])
        self.assertEqual(out["protected_changed"],["a"])
        self.assertEqual(out["changes"],[{"id":"a","fields":["amount"]}])
    def test_missing_added(self):
        out=audit(self.spec,self.rows,[{"id":"b","amount":3,"active":True}],["a"])
        self.assertEqual((out["missing"],out["added"],out["protected_missing"]),(["a"],["b"],["a"]))
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError): audit(self.spec,self.rows*2,self.rows,[])
    def test_bool_not_int(self):
        with self.assertRaises(ValueError): audit(self.spec,self.rows,[{"id":"a","amount":True,"active":True}],[])
    def test_empty_requires_review(self):
        self.assertTrue(audit(self.spec,[],[],[])["review_required"])
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.json"
            p.write_text('{"x":1,"x":2}',encoding="utf8")
            with self.assertRaises(ValueError): load(p)

if __name__=="__main__": unittest.main()
