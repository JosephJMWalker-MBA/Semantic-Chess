import unittest
import chess
from academy import CATALOG,attempt
from investment_lab import candidates,optimal,locations
import journey_rules as journey

class InvestmentLabTests(unittest.TestCase):
    def test_exact_optima_and_quotes(self):
        cases=[
            ("economy","a1c1",{"a1c1":(4,0,True),"f1c1":(6,0,True)}),
            ("preservation","f1c1",{"a1c1":(4,0,False),"f1c1":(6,0,True)}),
            ("context","f3c3",{"a1c1":(4,15,True),"f3c3":(6,0,True)}),
        ]
        for kind,solution,expected in cases:
            with self.subTest(kind=kind):
                uid="investment-"+kind;x=CATALOG[uid];b=chess.Board(x["fen"])
                self.assertEqual(optimal(x,b),[solution])
                rows=candidates(x,b)
                self.assertEqual({r["move"]:(r["quote"]["travel_seconds"],r["quote"]["context_seconds"],r["preservation_met"]) for r in rows},expected)
                for m in b.legal_moves:
                    result=attempt(uid,m.uci())
                    self.assertEqual(result["status"]=="solved",m.uci()==solution)
                    r=result["investment_report"]["attempt"]
                    self.assertEqual(r["quote"],journey.quote(b,m,locations(x["context"])))
                    if m.uci()!=solution:self.assertNotIn("pieces",result)
                self.assertEqual(attempt(uid,reveal=True)["move"],solution)
                self.assertEqual(b.fen(),x["fen"])
    def test_frozen_context_is_a_quote_not_acknowledgment(self):
        row=attempt("investment-context","a1c1")["investment_report"]["attempt"]
        self.assertEqual(row["quote"]["total_seconds"],19)
        self.assertEqual(row["quote"]["acknowledgments"],[journey.BRIEFING_ID])
        self.assertFalse(row["within_budget"])
        self.assertEqual(CATALOG["investment-context"]["investment"]["briefing"],journey.BRIEFING)
        self.assertEqual(attempt("investment-context","a1b1")["status"],"retry")
        with self.assertRaises(ValueError):attempt("investment-context",reveal=True,step=1)
