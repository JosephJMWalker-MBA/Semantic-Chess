"""Local content-addressed game snapshots. No user-supplied filesystem paths."""
from collections import OrderedDict
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile
from semantic import Game

MAX_RECORD_BYTES=512*1024
MAX_METADATA_CACHE=256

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
        self._metadata=OrderedDict()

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

    def _verified_bytes(self,uid):
        path=self._file(uid)
        if not path.is_file():
            raise ValueError("Archived game not found")
        # Bounded read even if a file grows after stat.
        with path.open("rb") as f:
            data=f.read(MAX_RECORD_BYTES+1)
        if len(data)>MAX_RECORD_BYTES:
            raise ValueError("Archive too large")
        if sha256(data).hexdigest()!=uid:
            raise ValueError("Archive integrity mismatch")
        return data

    def read_record(self,uid):
        return json.loads(self._verified_bytes(uid))

    def read(self,uid):
        return Game.from_record(self.read_record(uid))

    def _summary(self,uid,data):
        # Call only after verifying the full byte digest. Metadata is derived from
        # immutable content, never from timestamps or an untrusted sidecar.
        if uid in self._metadata:
            self._metadata.move_to_end(uid)
            return dict(self._metadata[uid])
        game=Game.from_record(json.loads(data))
        result,_=game.result_info()
        summary=dict(id=uid,seed=game.seed,plies=len(game.history),
            opponent=game.opponent,human_side=game.human_side,difficulty=game.difficulty,
            result=result or "*")
        if game.remaining is not None:summary["mode"]=game.mode
        self._metadata[uid]=summary
        if len(self._metadata)>MAX_METADATA_CACHE:
            self._metadata.popitem(last=False)
        return dict(summary)

    def listing(self):
        entries=[];unreadable=0
        if not self.path.exists():
            return dict(entries=entries,unreadable=0)
        candidates=[]
        for path in self.path.glob("*.json"):
            try:
                candidates.append((path.stat().st_mtime,path))
            except OSError:
                unreadable+=1
        for modified,path in sorted(candidates,key=lambda item:(item[0],item[1].name),reverse=True):
            try:
                uid=path.stem
                data=self._verified_bytes(uid)
                summary=self._summary(uid,data)
                entries.append(dict(summary,saved_at=datetime.fromtimestamp(modified,timezone.utc).isoformat()))
            except (OSError,ValueError,KeyError,TypeError):
                self._metadata.pop(path.stem,None)
                unreadable+=1
        return dict(entries=entries,unreadable=unreadable)
