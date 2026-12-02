"""Local content-addressed game snapshots. No user-supplied filesystem paths."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile
from semantic import Game

MAX_RECORD_BYTES=512*1024

def canonical(record):
    return json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("utf-8")

def atomic_write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            temporary=Path(f.name)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary,path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

class Archive:
    def __init__(self,path):
        self.path=Path(path)

    def _file(self,uid):
        if not isinstance(uid,str) or not re.fullmatch(r"[0-9a-f]{64}",uid):
            raise ValueError("Invalid archive ID")
        return self.path/(uid+".json")

    def save(self,game):
        data=canonical(game.record())
        uid=sha256(data).hexdigest()
        path=self._file(uid)
        if path.exists():
            # Never overwrite an existing damaged snapshot.
            if path.read_bytes()!=data:
                raise ValueError("Archive integrity mismatch; existing file preserved")
        else:
            atomic_write(path,data)
        return uid

    def read(self,uid):
        path=self._file(uid)
        if not path.is_file():
            raise ValueError("Archived game not found")
        if path.stat().st_size>MAX_RECORD_BYTES:
            raise ValueError("Archive too large")
        data=path.read_bytes()
        if sha256(data).hexdigest()!=uid:
            raise ValueError("Archive integrity mismatch")
        return Game.from_record(json.loads(data))

    def listing(self):
        entries=[];unreadable=0
        if not self.path.exists():
            return dict(entries=entries,unreadable=0)
        for path in sorted(self.path.glob("*.json"), key=lambda p:p.stat().st_mtime,reverse=True):
            try:
                game=self.read(path.stem)
                outcome=game.board.outcome()
                entries.append(dict(id=path.stem,seed=game.seed,plies=len(game.history),
                    opponent=game.opponent,human_side=game.human_side,difficulty=game.difficulty,
                    result=outcome.result() if outcome else "*",
                    saved_at=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()))
            except (OSError,ValueError,KeyError,TypeError):
                unreadable+=1
        return dict(entries=entries,unreadable=unreadable)
