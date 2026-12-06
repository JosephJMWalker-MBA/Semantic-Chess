import tempfile
from pathlib import Path
import unittest
from semantic import Game
from decision_clock import POLICY,INITIAL_MS,INCREMENT_MS
from session import Session,StaleState
from test_journey_rules import fixture

def game():
    return fixture().fresh_layout("human","standard",mode=POLICY)

class DecisionClockTests(unittest.TestCase):
    def test_explicit_start_and_elapsed_increment(self):
        g=game();self.assertEqual(g.state()["legal"],[])
        self.assertRaises(ValueError,g.commit_move,"e2e4",[],1000)
        g.start_clock(1000)
        q=g.state()["journey"]["quotes"]["e2e4"]
        before=g.record()
        self.assertRaises(ValueError,g.commit_move,"e2e4",[],2000)
        self.assertEqual(g.record(),before)
        g.commit_move("e2e4",q["acknowledgments"],6000)
        self.assertEqual(g.decision,{"white":INITIAL_MS-5000+INCREMENT_MS,"black":INITIAL_MS})
        self.assertEqual(g.running_since_ms,6000)
        self.assertEqual(g.remaining["white"],281)
        self.assertEqual(Game.from_record(g.record()).state(),g.state())
        self.assertEqual(g.at_ply(0).clock_state()["status"],"historical")
        self.assertEqual(g.at_ply(0).decision["white"],INITIAL_MS)
        self.assertRaises(ValueError,g.undo)
    def test_timeout_without_move_and_replay(self):
        g=game();g.start_clock(1000)
        self.assertFalse(g.settle_timeout(1000+INITIAL_MS-1))
        self.assertTrue(g.settle_timeout(1000+INITIAL_MS))
        self.assertEqual(g.result_info(),("0-1","decision clock exhausted"))
        self.assertEqual(g.state()["legal"],[])
        self.assertEqual(Game.from_record(g.record()).state(),g.state())
        self.assertFalse(g.settle_timeout(1000+INITIAL_MS+1))
    def test_validation_and_legacy(self):
        g=game();g.start_clock(1000)
        q=g.state()["journey"]["quotes"]["e2e4"]
        self.assertRaises(ValueError,g.commit_move,"e2e4",q["acknowledgments"],999)
        self.assertRaises(ValueError,g.commit_move,"e2e4",q["acknowledgments"],1000+INITIAL_MS)
        g.commit_move("e2e4",q["acknowledgments"],2000)
        for fields in ({"elapsed_ms":[-1]},{"elapsed_ms":[True]},{"elapsed_ms":[INITIAL_MS]},{"running_since_ms":None},{"timeout":True}):
            record=g.record();record["clock"].update(fields)
            self.assertRaises(ValueError,Game.from_record,record)
        self.assertEqual(g.fresh_layout("human","standard",mode="standard").record()["version"],1)
        self.assertEqual(g.fresh_layout("human","standard",mode="journey-v1").record()["version"],2)
    def test_persisted_deadline_and_stale_revision(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"session.json"
            s=Session(path);s.replace_game(s.revision,lambda _:game(),now=1000)
            s.transact(s.revision,lambda g:(g.start_clock(1000) or g),now=1000)
            original=s.revision
            self.assertEqual(s.state(2000)["decision_clock"]["server_now_ms"],2000)
            self.assertEqual(s.revision,original)
            reopened=Session(path);rev=reopened.revision
            state=reopened.state(1000+INITIAL_MS)
            self.assertEqual(state["result"],"0-1");self.assertNotEqual(reopened.revision,rev)
            self.assertRaises(StaleState,reopened.transact,rev,lambda g:g,now=1000+INITIAL_MS)
            self.assertEqual(Session(path).state(1000+INITIAL_MS)["termination"],"decision clock exhausted")
