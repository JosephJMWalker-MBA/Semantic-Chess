"""Disposable browser-test fixture only; no fixture routes in production."""
from http.server import HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import serve
from session import Session
from semantic import Game
from community import Community,db_path

def main():
    with TemporaryDirectory(prefix="semantic-rehearsal-fixture-") as directory:
        path=Path(directory)/"session.json"
        serve.session=Session(path)
        serve.community=Community(db_path(path))
        s=serve.session
        s.replace_game(s.revision,lambda _:Game(seed=42,opponent="stockfish"),intelligence=True)
        s.declare_priority(s.revision,[],"preservation")
        s.dream(s.revision,["d2d4"])
        s.dream(s.revision,["g1f3"])
        with patch("intelligence.analyze",return_value={"best":{"uci":"g1f3","san":"Nf3"},"depth":6}):
            s.intelligence_scan(s.revision)
        for uci in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7".split():
            def op(g):
                g.move(uci)
                return g
            s.transact(s.revision,op)
        with HTTPServer(("127.0.0.1",0),serve.Handler) as server:
            print(f"Semantic Chess: http://127.0.0.1:{server.server_port}",flush=True)
            server.serve_forever()

if __name__=="__main__":
    main()
