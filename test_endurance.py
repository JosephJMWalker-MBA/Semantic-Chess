"""Deterministic prolonged session and process-restart acceptance."""
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from semantic import Game
from session import Session
from report import build_report

ROOT=Path(__file__).resolve().parent

class EnduranceTests(unittest.TestCase):
    def test_long_session_with_periodic_reopens(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"session.json"
            s=Session(path)
            s.replace_game(s.revision,lambda _:Game(seed=77))
            rng=random.Random(77)
            moves=0
            while moves<160 and not s.game.board.is_game_over():
                uci=rng.choice(sorted(m.uci() for m in s.game.board.legal_moves))
                def apply(game):
                    game.move(uci)
                    return game
                s.transact(s.revision,apply)
                moves+=1
                if moves%20==0:
                    before=s.game.record()
                    uid=s.archive_current(s.revision)["id"]
                    self.assertEqual(s.archive.read(uid).record(),before)
                    self.assertEqual(s.review(s.revision,moves//2)["history"],s.game.history[:moves//2])
                    self.assertEqual(s.report(s.revision),build_report(s.game))
                    reopened=Session(path)
                    self.assertEqual(reopened.game.record(),before)
                    self.assertEqual(reopened.game.roster(),s.game.roster())
                    s=reopened
            self.assertGreaterEqual(moves,100,"Fixture must exercise a prolonged session")
            self.assertEqual(len(s.game.history),moves)
            self.assertEqual(s.game.record(),json.loads(path.read_text()))

    def test_killed_server_preserves_acknowledged_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"session.json"
            env=dict(os.environ,SEMANTIC_SAVE_PATH=str(path),SEMANTIC_PORT="0")
            def boot():
                proc=subprocess.Popen([sys.executable,"-u","serve.py"],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                self.addCleanup(proc.stdout.close)
                def stop():
                    if proc.poll() is None:
                        proc.kill()
                    proc.wait(timeout=5)
                self.addCleanup(stop)
                # Server emits address after binding. poll via separate daemon reader
                # with a bounded startup timeout.
                from queue import Queue,Empty
                from threading import Thread
                queue=Queue()
                Thread(target=lambda:queue.put(proc.stdout.readline()),daemon=True).start()
                try:line=queue.get(timeout=10).decode()
                except Empty:self.fail("Server startup timeout")
                match=re.search(r"http://127\.0\.0\.1:\d+",line)
                self.assertIsNotNone(match,line)
                return proc,match.group()
            def call(base,route,body=None):
                req=Request(base+route,data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json"})
                with urlopen(req,timeout=10) as response:
                    return json.loads(response.read())
            proc,base=boot()
            initial=call(base,"/api/state")
            committed=call(base,"/api/move",dict(revision=initial["revision"],uci="e2e4"))
            record=call(base,"/api/export/json")
            proc.kill();proc.wait(timeout=5)
            _,base=boot()
            recovered=call(base,"/api/state")
            self.assertNotEqual(recovered["revision"],committed["revision"])
            self.assertEqual({k:v for k,v in recovered.items() if k!="revision"},{k:v for k,v in committed.items() if k!="revision"})
            self.assertEqual(call(base,"/api/export/json"),record)
            with self.assertRaises(HTTPError) as failure:
                call(base,"/api/move",dict(revision=committed["revision"],uci="e7e5"))
            self.assertEqual(failure.exception.code,409)
            failure.exception.close()
            self.assertEqual(call(base,"/api/state"),recovered)
