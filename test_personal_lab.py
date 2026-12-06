import tempfile
import unittest
from pathlib import Path
from semantic import Game
from session import Session,StaleState
from personal_lab import run

class PersonalLabTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.s=Session(Path(d.name)/"session.json")
        self.game=Game(seed=42)
        for m in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():self.game.move(m)
        self.uid=self.s.archive.save(self.game)
    def call(self,action,**kw):
        return self.s.personal_lab(self.s.revision,self.uid,action,**kw)
    def test_hidden_reference_and_exact_recall(self):
        before=self.s.state();raw=self.s.path.read_bytes()
        listed=self.call("list")
        item=next(i for i in listed["items"] if i["ply"]==7 and i["kind"]=="coordination")
        fields=dict(ply=item["ply"],pattern_index=item["pattern_index"])
        self.assertNotIn("san",item);self.assertNotIn("uci",item)
        opened=self.call("open",**fields)
        self.assertNotIn("reference",opened);self.assertEqual(opened["pieces"]["h5"],"Q")
        self.assertRegex(opened["position_id"],r"^[a-f0-9]{64}$")
        self.assertEqual(opened["position_id"],self.call("open",mode="application",**fields)["position_id"])
        self.assertEqual(self.call("attempt",move="a2a8",**fields)["status"],"illegal")
        alternative=self.call("attempt",move="a2a3",**fields)
        self.assertEqual(alternative["status"],"different");self.assertNotIn("reference",alternative)
        exact=self.call("attempt",move="h5f7",**fields)
        self.assertEqual(exact["status"],"recorded");self.assertEqual(exact["reference"]["pieces"]["f7"],"Q")
        self.assertEqual(self.call("reveal",**fields)["reference"],exact["reference"])
        self.assertEqual(self.s.state(),before);self.assertEqual(self.s.path.read_bytes(),raw)
    def test_application_is_not_recall(self):
        import chess
        from pattern_observatory import observations
        found=None
        for item in self.call("list")["items"]:
            board=chess.Board()
            for e in self.game.history[:item["ply"]-1]:board.push_uci(e["uci"])
            recorded=self.game.history[item["ply"]-1]["uci"]
            for m in board.legal_moves:
                if m.uci()==recorded:continue
                after=board.copy();after.push(m)
                if any(p["kind"]==item["kind"] for p in observations(board,after,m)):
                    found=(item,m.uci());break
            if found:break
        self.assertIsNotNone(found)
        item,move=found
        fields=dict(ply=item["ply"],pattern_index=item["pattern_index"],move=move)
        recall=self.call("attempt",mode="recall",**fields)
        application=self.call("attempt",mode="application",**fields)
        self.assertEqual(recall["status"],"different")
        self.assertEqual(application["status"],"related")
        self.assertNotIn("reference",application)
    def test_no_clock_refresh_for_practice(self):
        import io,json
        from unittest.mock import Mock,patch
        import serve
        h=serve.Handler.__new__(serve.Handler)
        h.path="/api/personal-lab";h.reply=Mock();h.server=Mock(server_port=8766)
        raw=json.dumps(dict(revision=self.s.revision,record_id=self.uid,action="list")).encode()
        h.headers={"Content-Length":str(len(raw))};h.rfile=io.BytesIO(raw)
        with patch("serve.session",self.s),patch.object(self.s,"refresh_clock",side_effect=AssertionError("practice must not settle clock")):
            h.do_POST()
        self.assertEqual(h.reply.call_args.args[0],200)
    def test_transfer_admission_and_hidden_answer(self):
        item=next(i for i in self.call("list")["items"] if i["kind"]=="coordination")
        fields=dict(ply=item["ply"],pattern_index=item["pattern_index"])
        for mode in ("transfer","mixed-transfer"):
            opened=self.call("open",mode=mode,**fields)
            self.assertEqual(opened["status"],"ready")
            self.assertGreater(opened["variant_count"],0)
            self.assertNotIn("study_id",opened);self.assertNotIn("reference",opened);self.assertNotIn("kind",opened)
            cue=self.call("cue",mode=mode,**fields)
            self.assertIn("cue",cue);self.assertNotIn("reference",cue)
            ref=self.call("reveal",mode=mode,**fields)
            self.assertTrue(ref["reference"]["patterns"])
            outcome=self.call("attempt",mode=mode,move=ref["reference"]["uci"],**fields)
            self.assertEqual(outcome["status"],"transferred")
            self.assertEqual(outcome["study_id"],ref["study_id"])
            with self.assertRaises(ValueError):self.call("open",mode=mode,variant=999,**fields)
    def test_admission(self):
        incomplete=Game(seed=8);incomplete.move("e2e4")
        uid=self.s.archive.save(incomplete)
        with self.assertRaises(ValueError):run(self.s.archive,uid,"list")
        with self.assertRaises(ValueError):self.call("open",ply=7,pattern_index=-1)
        with self.assertRaises(ValueError):self.call("open",ply=True,pattern_index=0)
        with self.assertRaises(StaleState):self.s.personal_lab("stale",self.uid,"list")
        from unittest.mock import patch
        with patch("personal_lab.MAX_PLIES",6):
            with self.assertRaises(ValueError):self.call("list")
        self.s.archive._file(self.uid).write_text("bad")
        with self.assertRaises(ValueError):self.call("list")
