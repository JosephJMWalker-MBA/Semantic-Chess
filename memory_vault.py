"""Explicit local private snapshots. Integrity is not encryption or authentication."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from types import SimpleNamespace
from archive import canonical,atomic_write
from semantic import Game
from rehearsal import MAX_PLIES,roots,run

MAX_ENTRIES=24
MAX_BYTES=2*1024*1024

class MemoryVault:
    def __init__(self,path):
        self.path=Path(path)

    def _directory(self,create=False):
        if self.path.is_symlink():raise ValueError("Vault directory cannot be a symbolic link.")
        if create:self.path.mkdir(mode=0o700,parents=True,exist_ok=True)
        if self.path.exists() and not self.path.is_dir():raise ValueError("Vault storage is not a directory.")

    def _file(self,uid):
        self._directory()
        if not isinstance(uid,str) or not re.fullmatch(r"[0-9a-f]{64}",uid):
            raise ValueError("Invalid vault ID.")
        path=self.path/(uid+".json")
        if path.is_symlink():raise ValueError("Vault snapshot cannot be a symbolic link.")
        return path

    def _read_bytes(self,uid):
        path=self._file(uid)
        if not path.is_file():raise ValueError("Vault snapshot not found.")
        with path.open("rb") as stream:data=stream.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES or sha256(data).hexdigest()!=uid:
            raise ValueError("Vault integrity mismatch; snapshot preserved.")
        return data

    @staticmethod
    def decode(data):
        snapshot=json.loads(data)
        if not isinstance(snapshot,dict) or snapshot.get("version")!=1:
            raise ValueError("Unsupported vault snapshot version.")
        record=snapshot["game"];report=snapshot["audit"]
        if not isinstance(record["moves"],list) or len(record["moves"])>MAX_PLIES:
            raise ValueError("Vault game exceeds replay limit.")
        if report.get("version")!=1 or report["record_sha256"]!=sha256(canonical(record)).hexdigest():
            raise ValueError("Vault audit does not match the game.")
        game=Game.from_record(record)
        if game.opponent!="stockfish" or game.mode!="standard" or not game.result_info()[0]:
            raise ValueError("Vault requires a finished standard training game.")
        if (report["result"],report["termination"])!=game.result_info():
            raise ValueError("Vault result mismatch.")
        for name,limit in (("lines",512),("scans",3),("council",256),("priorities",256)):
            rows=report[name]
            if not isinstance(rows,list) or len(rows)>limit:raise ValueError("Vault evidence limit exceeded.")
            for row in rows:
                if not isinstance(row,dict) or type(row["ply"]) is not int or row["ply"]<0 or type(row["superseded"]) is not bool:
                    raise ValueError("Invalid vault evidence root.")
                if not isinstance(row["line"],list) or len(row["line"])>24 or not isinstance(row["san"],list) or len(row["line"])!=len(row["san"]):
                    raise ValueError("Invalid vault evidence line.")
        audit=SimpleNamespace(lines=dict(enumerate(report["lines"])),scans=report["scans"],
            council=dict(enumerate(report["council"])),declarations=report["priorities"],
            reflections={row["id"]:row["reflection"] for row in report["priorities"]})
        if not roots(game,audit):raise ValueError("No eligible decisions in vault snapshot.")
        return game,audit,report

    def save(self,game,audit,remaining):
        if not roots(game,audit):raise ValueError("No eligible decisions to preserve.")
        report=audit.report(game,remaining)
        data=canonical(dict(version=1,game=game.record(),audit=report))
        if len(data)>MAX_BYTES:raise ValueError("Vault snapshot exceeds 2 MiB.")
        self.decode(data)
        uid=sha256(data).hexdigest()
        self._directory(create=True)
        path=self._file(uid)
        if path.exists():
            if self._read_bytes(uid)!=data:raise ValueError("Vault integrity mismatch; snapshot preserved.")
            return uid
        if sum(1 for _ in self.path.glob("*.json"))>=MAX_ENTRIES:
            raise ValueError("Vault is full (24 snapshots). Delete a selected snapshot to make room.")
        atomic_write(path,data)
        return uid

    def listing(self):
        self._directory()
        entries=[];unreadable=0
        if not self.path.exists():return dict(entries=entries,unreadable=0,limit=MAX_ENTRIES,truncated=False)
        # The application writes at most 24 files. Fail boundedly on externally populated directories.
        from itertools import islice
        candidates=list(islice(self.path.glob("*.json"),MAX_ENTRIES+1))
        truncated=len(candidates)>MAX_ENTRIES
        for path in candidates[:MAX_ENTRIES]:
            try:
                uid=path.stem;game,audit,report=self.decode(self._read_bytes(uid))
                entries.append(dict(id=uid,record_sha256=report["record_sha256"],saved_at=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat(),
                    result=report["result"],side=game.human_side,plies=len(game.history),decisions=len(roots(game,audit))))
            except (OSError,ValueError,KeyError,TypeError,AttributeError):
                unreadable+=1
        entries.sort(key=lambda x:(x["saved_at"],x["id"]),reverse=True)
        return dict(entries=entries,unreadable=unreadable,limit=MAX_ENTRIES,truncated=truncated)

    def rehearse(self,uid,action,**fields):
        game,audit,_=self.decode(self._read_bytes(uid))
        return run(game,audit,action,**fields)

    def delete(self,uid):
        # Explicit deletion of exactly the selected, verified snapshot.
        self._read_bytes(uid)
        self._file(uid).unlink()
        return dict(deleted=uid)
