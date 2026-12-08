import unittest
from judgment_lab import catalog,attempt

class JudgmentTests(unittest.TestCase):
    def test_resolution_and_material_are_distinct(self):
        a=attempt("resolution","mate","e1e8",True)
        b=attempt("resolution","capture","e1b1")
        self.assertTrue(a["met"]);self.assertTrue(a["attempt"]["checkmate"])
        self.assertTrue(b["met"]);self.assertFalse(b["attempt"]["checkmate"])
        self.assertFalse(attempt("resolution","capture","e1e8")["met"])
        self.assertEqual(a["attempt"],attempt("resolution","mate","e1e8")["attempt"])
        self.assertEqual({r["priority"] for r in a["comparison"]},{"mate","capture"})
        self.assertNotIn("comparison",b)
    def test_assignments(self):
        for priority,move in (("center","c3d5"),("flank","c3b5")):
            self.assertTrue(attempt("assignment",priority,move)["met"])
        self.assertFalse(attempt("assignment","center","c3b5")["met"])
    def test_safeguard(self):
        risky=attempt("preservation","mobility","a1b3")
        self.assertTrue(risky["met"]);self.assertEqual(risky["attempt"]["counterexample"],"axb3")
        self.assertFalse(attempt("preservation","guarded","a1b3")["met"])
        self.assertTrue(attempt("preservation","guarded","a1c2")["met"])
    def test_admission(self):
        data=catalog();self.assertEqual(len(data["cases"]),3)
        self.assertTrue(all("solution" not in c for c in data["cases"]))
        self.assertEqual(attempt("resolution","mate","e1e2q")["status"],"illegal")
        for args in (("unknown","mate","e1e8"),("resolution",None,"e1e8"),("resolution","mate",None),("resolution","mate","e1e8",1)):
            with self.assertRaises(ValueError):attempt(*args)
