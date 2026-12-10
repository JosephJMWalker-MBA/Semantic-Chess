"""Local-only, single-game HTTP server; client never adjudicates moves."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json
import os
from semantic import Game
from session import Session, StaleState
from archive import MAX_RECORD_BYTES
from opponent import computer_move, engine_path
from score_analysis import ScoreWorker
from community import Community,db_path
from importlib import import_module
import logging
import sqlite3

ROOT=Path(__file__).parent
session=None
community=None
score_worker=ScoreWorker()

def load_academy():
    """Optional curriculum admission must not prevent the core game from starting."""
    try:return import_module("academy")
    except Exception:
        logging.exception("Academy catalog admission failed")
        return None

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, kind="application/json", download=None):
        body=json.dumps(data).encode() if kind=="application/json" else data
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        if download:
            self.send_header("Content-Disposition",f'attachment; filename="{download}"')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            if self.path.startswith("/api/") and not self.path.startswith(("/api/community","/api/academy","/api/judgment","/api/challenges")):session.refresh_clock()
            self.get_resource()
        except (ValueError,KeyError,TypeError) as e:self.reply(400,{"error":str(e)})
        except (OSError,sqlite3.Error):self.reply(500,{"error":"Could not access local storage."})

    def get_resource(self):
        if self.path=="/api/academy":
            academy=load_academy()
            if academy is None:self.reply(503,{"error":"Academy unavailable: curriculum validation failed."})
            else:self.reply(200,academy.catalog())
        elif self.path=="/api/challenges":
            self.reply(200,session.challenge_status())
        elif self.path=="/api/judgment":
            from judgment_lab import catalog
            self.reply(200,catalog())
        elif self.path=="/api/community":
            self.reply(200,community.public())
        elif self.path.startswith("/api/community/audio/"):
            recording=community.audio(self.path.rsplit("/",1)[1])
            if recording is None:self.reply(404,{"error":"Recording not available"})
            else:self.reply(200,recording[1],recording[0])
        elif self.path=="/api/state":
            self.reply(200,session.state())
        elif self.path=="/api/archive":
            self.reply(200,session.archive.listing())
        elif self.path=="/api/export/json":
            data=json.dumps(session.game.record(),indent=2).encode()
            self.reply(200,data,"application/json; charset=utf-8","semantic-chess.json")
        elif self.path=="/api/export/pgn":
            self.reply(200,session.game.pgn().encode(),"application/x-chess-pgn","semantic-chess.pgn")
        elif self.path in ("/","/web/board3d.js","/web/geography.js","/web/journey.mjs","/web/layers.js","/web/board2d.js","/web/history.js","/web/commands.js","/web/transport.js","/web/panels.js","/web/interaction.js","/web/projection.js","/web/diagnostics.js","/web/collections.js","/web/soundtrack.js","/web/soundscape.js","/web/music-director.js","/web/community.js","/web/story.js","/web/academy.js","/web/personal-lab.js","/web/learning-journal.js","/web/judgment.js","/web/dream.js","/web/rehearsal.js","/web/private-transfer.js","/web/seasons.js"):
            name,kind=("index.html","text/html; charset=utf-8") if self.path=="/" else (self.path.rsplit("/",1)[1],"text/javascript; charset=utf-8")
            self.reply(200,(ROOT/"web"/name).read_bytes(),kind)
        else:
            self.reply(404,{"error":"Not found"})

    def do_POST(self):
        try:
            if self.headers.get("Origin") not in (None,f"http://127.0.0.1:{self.server.server_port}"):
                raise ValueError("Invalid origin")
            n=int(self.headers.get("Content-Length","0"))
            limit=MAX_RECORD_BYTES if self.path=='/api/import' else 8192 if self.path=="/api/community/submit" else 1024
            if not 0<n<=limit:
                raise ValueError("Invalid body size")
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict):
                raise ValueError("Expected JSON object")
            if self.path=="/api/community/submit":
                self.reply(200,community.submit(data));return
            if self.path=="/api/academy/attempt":
                if set(data)-{"id","move","reveal","step","priority"}:raise ValueError("Unexpected puzzle fields")
                academy=load_academy()
                if academy is None:self.reply(503,{"error":"Academy unavailable: curriculum validation failed."})
                else:self.reply(200,academy.attempt(data.get("id"),data.get("move"),data.get("reveal",False),data.get("step",0),data.get("priority")))
                return
            if self.path=="/api/judgment/attempt":
                if set(data)-{"case_id","priority","move","compare"}:raise ValueError("Unexpected judgment fields")
                from judgment_lab import attempt
                self.reply(200,attempt(data.get("case_id"),data.get("priority"),data.get("move"),data.get("compare",False)))
                return
            if self.path=="/api/vault/transfer":
                required={"revision","id","root","line","origin","kind","mode","variant","action"}
                if not required<=set(data) or set(data)-required-{"move","category"}:raise ValueError("Unexpected private transfer fields")
                fields={k:v for k,v in data.items() if k not in ("revision","id")}
                try:self.reply(200,session.vault_transfer(data["revision"],uid=data["id"],**fields))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/vault/patterns":
                if set(data)!={"revision","ids"}:raise ValueError("Unexpected private pattern fields")
                try:self.reply(200,session.vault_patterns(data["revision"],data["ids"]))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/vault":
                if set(data)-{"revision","action","id","confirm"}:raise ValueError("Unexpected vault fields")
                self.reply(200,session.vault_action(data.get("revision"),data.get("action"),data.get("id"),data.get("confirm",False)));return
            if self.path=="/api/vault/rehearsal":
                if set(data)-{"revision","id","action","ply","level","move"}:raise ValueError("Unexpected vault rehearsal fields")
                fields={k:data[k] for k in ("ply","level","move") if k in data}
                self.reply(200,session.vault_rehearsal(data.get("revision"),data.get("id"),data.get("action"),**fields));return
            if self.path=="/api/rehearsal":
                if set(data)-{"revision","action","ply","level","move"}:raise ValueError("Unexpected rehearsal fields")
                fields={k:data[k] for k in ("ply","level","move") if k in data}
                try:self.reply(200,session.rehearse_decision(data.get("revision"),data.get("action"),**fields))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/decision-audit":
                if set(data)!={"revision"}:raise ValueError("Unexpected decision audit fields")
                try:self.reply(200,session.private_decision_report(data["revision"]))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/discernment":
                if set(data)!={"revision","line","priority"}:raise ValueError("Unexpected discernment fields")
                try:self.reply(200,session.declare_priority(data["revision"],data["line"],data["priority"]))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/discernment/reflect":
                if set(data)!={"revision","declaration_id","reflection"}:raise ValueError("Unexpected reflection fields")
                try:self.reply(200,session.reflect_priority(data["revision"],data["declaration_id"],data["reflection"]))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/council":
                if set(data)!={"revision","line","perspective","level"}:raise ValueError("Unexpected Council fields")
                try:self.reply(200,session.consult_council(data["revision"],data["line"],data["perspective"],data["level"]))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/dream":
                if set(data)-{"revision","line","scan"}:raise ValueError("Unexpected dream fields")
                try:self.reply(200,session.dream(data.get("revision"),data.get("line"),data.get("scan",False)))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/intelligence":
                if set(data)!={"revision"}:raise ValueError("Unexpected intelligence fields")
                try:self.reply(200,session.intelligence_scan(data["revision"]))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/challenges":
                if set(data)-{"revision","action","offer","side"}:raise ValueError("Unexpected challenge fields")
                try:self.reply(200,session.challenge_action(data.get("revision"),data.get("action"),data.get("offer"),data.get("side")))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            if self.path=="/api/personal-lab":
                if set(data)-{"revision","record_id","action","ply","pattern_index","mode","move","variant"}:raise ValueError("Unexpected laboratory fields")
                fields={k:data[k] for k in ("ply","pattern_index","mode","move","variant") if k in data}
                try:self.reply(200,session.personal_lab(data.get("revision"),data.get("record_id"),data.get("action"),**fields))
                except StaleState as e:self.reply(409,{"error":str(e)})
                return
            now=session.refresh_clock()
            if self.path=="/api/score":
                session.require_revision(data.get("revision"))
                if data.get("mode")!="engine-assisted":raise ValueError("Explicit engine-assisted mode required")
                if session.game.result_info()[0]:
                    self.reply(200,dict(revision=session.revision,status="ready",mood="resolution",source="board"))
                else:
                    self.reply(200,score_worker.request(session.revision,session.game.board))
                return
            if self.path=="/api/review":
                self.reply(200,session.review(data.get("revision"),data.get("ply")))
                return
            if self.path=="/api/report":
                self.reply(200,session.report(data.get("revision"),data.get("archive_id")))
                return
            if self.path=="/api/pattern-memory":
                if set(data)-{"revision","ids"}:raise ValueError("Unexpected memory fields")
                self.reply(200,session.pattern_memory(data.get("revision"),data.get("ids")))
                return
            if self.path=="/api/archive/save":
                self.reply(200,session.archive_current(data.get("revision")))
                return
            if self.path=="/api/archive/load":
                self.reply(200,session.replace_game(data.get("revision"),lambda _:session.archive.read(data.get("id"))))
                return
            if self.path=="/api/import":
                self.reply(200,session.replace_game(data.get("revision"),lambda _:Game.from_record(data.get("record"))))
                return
            def operation(game):
                if self.path=="/api/clock/start":
                    game.start_clock(now)
                    return game
                if self.path=="/api/reset":
                    opponent=data.get("opponent","human")
                    if opponent=="stockfish" and not engine_path():
                        raise ValueError("Install Stockfish first (brew install stockfish)")
                    if data.get("same_layout") is True:
                        return game.fresh_layout(opponent,data.get("difficulty","standard"),data.get("human_side","white"),data.get("mode","standard"))
                    return Game(seed=data.get("seed"),opponent=opponent,difficulty=data.get("difficulty","standard"),human_side=data.get("human_side","white"),mode=data.get("mode","standard"))
                if self.path=="/api/undo":
                    return game.undo()
                if self.path=="/api/move":
                    if game.computer_due():
                        raise ValueError("It is the computer's turn")
                    game.commit_move(data["uci"],data.get("acknowledgments"),now)
                elif self.path=="/api/computer":
                    if not game.computer_due():
                        raise ValueError("No computer move due")
                    game.move(computer_move(game.board,game.difficulty))
                return game
            if self.path not in ("/api/reset","/api/undo","/api/move","/api/computer","/api/clock/start"):
                self.reply(404,{"error":"Not found"})
                return
            if self.path=="/api/reset":
                self.reply(200,session.replace_game(data.get("revision"),operation,now=now,intelligence=data.get("intelligence",False)))
            else:self.reply(200,session.transact(data.get("revision"),operation,now=now))
        except StaleState as e:
            self.reply(409,{"error":str(e),"state":session.state()})
        except (ValueError,KeyError,TypeError) as e:
            self.reply(400,{"error":str(e)})
        except (OSError,sqlite3.Error):
            self.reply(500,{"error":"Could not access local game storage; previous live state retained."})

if __name__=="__main__":
    session=Session(os.environ.get("SEMANTIC_SAVE_PATH") or ROOT/".semantic-chess"/"session.json")
    community=Community(db_path(session.path))
    port=int(os.environ.get("SEMANTIC_PORT","8766"))
    with HTTPServer(("127.0.0.1",port),Handler) as server:
        print(f"Semantic Chess: http://127.0.0.1:{server.server_port}",flush=True)
        server.serve_forever()
