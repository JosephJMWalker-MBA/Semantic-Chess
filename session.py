"""Transactional local session persistence. Never overwrite unreadable saves."""
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
from uuid import uuid4
from time import time_ns
from semantic import Game
from investment_ledger import build_ledger
from archive import Archive

class StaleState(ValueError):
    pass

class Session:
    def __init__(self, path):
        self.path = Path(path)
        self.archive = Archive(self.path.with_name(self.path.name+'.archive'))
        from memory_vault import MemoryVault
        self.vault=MemoryVault(self.path.with_name(self.path.name+'.private-vault'))
        self.revision = uuid4().hex
        self.challenge = None
        self.intelligence = None  # explicit new training game only; no restart refill
        self.decision_audit = None
        if self.path.exists():
            try:
                self.game = Game.from_record(json.loads(self.path.read_text(encoding="utf-8")))
            except (OSError, ValueError, KeyError, TypeError) as exc:
                raise RuntimeError(f"Cannot load {self.path}; original save preserved: {exc}") from exc
        else:
            self.game = Game()
            self._save(self.game)

    def _save(self, game):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent, delete=False) as f:
                temporary = Path(f.name)
                json.dump(game.record(), f, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def refresh_clock(self,now=None):
        now=time_ns()//1_000_000 if now is None else now
        if self.game.running_since_ms is not None:
            # Only a timeout changes durable state/revision during a read.
            # Ordinary observations never rewrite the save.
            side=self.game.turn_side()
            if now<self.game.running_since_ms:
                raise ValueError("Server clock moved backwards; correct system time")
            if now-self.game.running_since_ms>=self.game.decision[side]:
                candidate=deepcopy(self.game)
                if candidate.settle_timeout(now):
                    self._save(candidate)
                    self.game=candidate;self.revision=uuid4().hex
        return now

    def state(self,now=None):
        now=self.refresh_clock(now)
        roster=self.game.roster()
        result=dict(self.game.state(), revision=self.revision, roster=roster, investment_ledger=build_ledger(self.game,roster))
        if self.game.decision is not None:result["decision_clock"]["server_now_ms"]=now
        if self.intelligence is not None:result["intelligence"]=self.intelligence_status()
        return result

    def review(self, revision, ply):
        if revision != self.revision:
            raise StaleState("Game changed; return to live play and retry.")
        game = self.game.at_ply(ply)
        roster=game.roster()
        return dict(game.state(), revision=self.revision, roster=roster, review_ply=ply, investment_ledger=build_ledger(game,roster))

    def require_revision(self,revision):
        if revision != self.revision:
            raise StaleState("Game changed in another request; refreshed state. Retry your move.")

    def report(self, revision, archive_id=None):
        from report import build_report
        self.require_revision(revision)
        return build_report(self.archive.read(archive_id) if archive_id is not None else self.game)

    def pattern_memory(self,revision,ids):
        from pattern_memory import build_memory
        self.require_revision(revision)
        return build_memory(self.archive,ids)

    def personal_lab(self,revision,uid,action,**fields):
        from personal_lab import run
        self.require_revision(revision)
        return run(self.archive,uid,action,**fields)

    def intelligence_status(self):
        remaining=self.intelligence["remaining"] if self.intelligence is not None else 0
        available=(self.intelligence is not None and self.game.mode=="standard" and self.game.opponent=="stockfish"
                   and not self.game.result_info()[0] and self.game.turn_side()==self.game.human_side)
        cached=bool(available and self.intelligence.get("revision")==self.revision)
        return dict(enabled=self.intelligence is not None,remaining=remaining,available=bool(available and (remaining or cached)),cached=cached)

    def vault_idle(self):
        return bool(self.game.result_info()[0] or (not self.game.history and self.game.running_since_ms is None))

    def vault_action(self,revision,action,uid=None,confirm=False):
        self.require_revision(revision)
        if not self.vault_idle():raise ValueError("Finish the current game before opening the Memory Vault.")
        if action=="list":return self.vault.listing()
        if confirm is not True:raise ValueError("Explicit confirmation required for saving or deleting private memory.")
        if action=="save":
            if self.decision_audit is None or not self.game.result_info()[0]:
                raise ValueError("No current completed private audit to preserve.")
            return dict(id=self.vault.save(self.game,self.decision_audit,self.intelligence["remaining"]))
        if action=="delete":return self.vault.delete(uid)
        raise ValueError("Unknown vault action.")

    def vault_transfer(self,revision,**fields):
        from private_transfer import run
        self.require_revision(revision)
        if not self.vault_idle():raise ValueError('Finish the current game before private pattern transfer.')
        return run(self.vault,**fields)

    def vault_patterns(self,revision,ids):
        from private_pattern_memory import build
        self.require_revision(revision)
        if not self.vault_idle():raise ValueError('Finish the current game before studying private patterns.')
        return build(self.vault,ids)

    def vault_rehearsal(self,revision,uid,action,**fields):
        self.require_revision(revision)
        if not self.vault_idle():raise ValueError("Finish the current game before rehearsing private memory.")
        return self.vault.rehearse(uid,action,**fields)

    def rehearse_decision(self,revision,action,**fields):
        from rehearsal import run
        self.require_revision(revision)
        return run(self.game,self.decision_audit,action,**fields)

    def private_decision_report(self,revision):
        self.require_revision(revision)
        if self.decision_audit is None:raise ValueError('No session-local decision audit for this game.')
        return self.decision_audit.report(self.game,self.intelligence['remaining'])

    def dream_available(self):
        return bool(self.intelligence is not None and self.game.mode=="standard" and self.game.opponent=="stockfish"
                    and not self.game.result_info()[0] and self.game.turn_side()==self.game.human_side)

    def declare_priority(self,revision,line,priority):
        from dream import project
        self.require_revision(revision)
        if not self.dream_available():raise ValueError("Discernment requires an assisted standard Stockfish game on your turn.")
        _,data=project(self.game.board,line)
        declared=self.decision_audit.declare(revision,len(self.game.history),data,priority)
        return dict(revision=revision,priority=declared)
    def reflect_priority(self,revision,declaration_id,reflection):
        self.require_revision(revision)
        if self.decision_audit is None:raise ValueError("No session-local decision audit for this game.")
        self.decision_audit.reflect(self.game,declaration_id,reflection)
        return self.private_decision_report(revision)

    def consult_council(self,revision,line,perspective,level):
        from dream import project
        from council import prompt
        self.require_revision(revision)
        if not self.dream_available():raise ValueError("Council requires an assisted standard Stockfish game on your turn.")
        _,data=project(self.game.board,line)
        phase="end" if data["result"] else "branch" if line else "root"
        reflection=prompt(perspective,level,phase)
        self.decision_audit.consulted(revision,len(self.game.history),data,reflection)
        return dict(revision=revision,line=data["line"],prompt=reflection,remaining=self.intelligence["remaining"])

    def dream(self,revision,line,scan=False):
        from dream import project
        from intelligence import analyze
        self.require_revision(revision)
        if not self.dream_available():raise ValueError("Dream requires an assisted standard Stockfish game on your turn.")
        if type(scan) is not bool:raise ValueError("Invalid scan flag.")
        board,data=project(self.game.board,line)
        self.decision_audit.explore(revision,len(self.game.history),data)
        cache=self.intelligence.setdefault("dream_scans",{})
        key=tuple(line)
        result=None
        if not line and self.intelligence_status()["cached"]:
            result=self.intelligence["scan"]
        elif key in cache:
            result=cache[key]
        if scan and result is None:
            if data["result"]:raise ValueError("Hypothetical game already ended.")
            if not self.intelligence["remaining"]:raise ValueError("Intelligence exhausted.")
            if not line:
                result=self.intelligence_scan(revision,source="dream")["scan"]
            else:
                result=analyze(board)
                cache[key]=result
                self.intelligence["remaining"]-=1
                self.decision_audit.scanned(revision,len(self.game.history),line,data["san"],data["side"],result,"dream")
        return dict(revision=revision,**data,scan=result,remaining=self.intelligence["remaining"],
                    intelligence=self.intelligence_status(),priority=self.decision_audit.current_priority(revision),hypothetical=True)

    def intelligence_scan(self,revision,source='live'):
        from intelligence import analyze
        self.require_revision(revision)
        info=self.intelligence_status()
        if not info["available"]:raise ValueError("Intelligence unavailable. Start an assisted standard game against Stockfish.")
        if info["cached"]:return dict(revision=self.revision,**info,scan=self.intelligence["scan"])
        scan=analyze(self.game.board.copy(stack=True))
        self.intelligence.update(remaining=self.intelligence["remaining"]-1,revision=self.revision,scan=scan)
        self.decision_audit.scanned(revision,len(self.game.history),[],[],self.game.turn_side(),scan,source)
        return dict(revision=self.revision,**self.intelligence_status(),scan=scan)

    def challenge_status(self):
        from challenges import catalog,eligible,evaluate
        active=None
        if self.challenge is not None:
            offer,side=self.challenge
            active=dict(id=offer,side=side,outcome=evaluate(self.game,offer,side))
        return dict(version=1,revision=self.revision,offers=catalog(),active=active,
                    can_accept=eligible(self.game) and active is None,
                    allowed_sides=["white","black"] if self.game.opponent=="human" else [self.game.human_side],
                    scope="Optional standard-game objective. No live progress or move advice. Acceptance is in memory for this server session; reset, load, import, undo or restart clears it.")

    def challenge_action(self,revision,action,offer=None,side=None):
        from challenges import OFFERS,eligible
        self.require_revision(revision)
        if action=="accept":
            if not eligible(self.game) or self.challenge is not None:raise ValueError("Accept one challenge before the first move of a standard game.")
            if not isinstance(offer,str) or offer not in OFFERS or side not in ("white","black"):raise ValueError("Invalid challenge selection")
            if self.game.opponent!="human" and side!=self.game.human_side:raise ValueError("Choose the human side")
            self.challenge=(offer,side)
        elif action=="cancel":
            if self.challenge is None:raise ValueError("No active challenge")
            self.challenge=None
        else:raise ValueError("Invalid challenge action")
        return self.challenge_status()

    def archive_current(self, revision):
        self.require_revision(revision)
        uid=self.archive.save(self.game)
        return dict(id=uid, **self.archive.listing())

    def replace_game(self,revision,operation,now=None,*,intelligence=False):
        self.require_revision(revision)
        # Validate candidate first. Preserve outgoing history before replacing live state.
        candidate=operation(deepcopy(self.game))
        if type(intelligence) is not bool or intelligence and (candidate.mode!='standard' or candidate.opponent!='stockfish' or candidate.history):
            raise ValueError('Intelligence requires a new standard training game against Stockfish.')
        if self.game.history or self.game.decision is not None and (self.game.running_since_ms is not None or self.game.clock_timeout):
            self.archive.save(self.game)
        self._save(candidate)
        self.game=candidate
        self.challenge=None
        self.intelligence=dict(remaining=3,revision=None,scan=None) if intelligence else None
        from decision_audit import DecisionAudit
        self.decision_audit=DecisionAudit() if intelligence else None
        self.revision=uuid4().hex
        return self.state(now)

    def transact(self, revision, operation,now=None):
        if revision != self.revision:
            raise StaleState("Game changed in another request; refreshed state. Retry your move.")
        candidate = operation(deepcopy(self.game))
        self._save(candidate)
        if len(candidate.history)<len(self.game.history) or any(a['uci']!=b['uci'] for a,b in zip(candidate.history,self.game.history)):
            self.challenge=None
            if self.decision_audit is not None:self.decision_audit.undo(len(candidate.history))
        self.game = candidate
        if self.intelligence is not None:self.intelligence.update(revision=None,scan=None,dream_scans={})
        self.revision = uuid4().hex
        return self.state(now)
