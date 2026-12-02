"""Transactional local session persistence. Never overwrite unreadable saves."""
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
from uuid import uuid4
from semantic import Game
from archive import Archive

class StaleState(ValueError):
    pass

class Session:
    def __init__(self, path):
        self.path = Path(path)
        self.archive = Archive(self.path.with_name(self.path.name+'.archive'))
        self.revision = uuid4().hex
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

    def state(self):
        return dict(self.game.state(), revision=self.revision, roster=self.game.roster())

    def review(self, revision, ply):
        if revision != self.revision:
            raise StaleState("Game changed; return to live play and retry.")
        game = self.game.at_ply(ply)
        return dict(game.state(), revision=self.revision, roster=game.roster(), review_ply=ply)

    def require_revision(self,revision):
        if revision != self.revision:
            raise StaleState("Game changed in another request; refreshed state. Retry your move.")

    def report(self, revision, archive_id=None):
        from report import build_report
        self.require_revision(revision)
        return build_report(self.archive.read(archive_id) if archive_id is not None else self.game)

    def archive_current(self, revision):
        self.require_revision(revision)
        uid=self.archive.save(self.game)
        return dict(id=uid, **self.archive.listing())

    def replace_game(self,revision,operation):
        self.require_revision(revision)
        # Validate candidate first. Preserve outgoing history before replacing live state.
        candidate=operation(deepcopy(self.game))
        if self.game.history:
            self.archive.save(self.game)
        self._save(candidate)
        self.game=candidate
        self.revision=uuid4().hex
        return self.state()

    def transact(self, revision, operation):
        if revision != self.revision:
            raise StaleState("Game changed in another request; refreshed state. Retry your move.")
        candidate = operation(deepcopy(self.game))
        self._save(candidate)
        self.game = candidate
        self.revision = uuid4().hex
        return self.state()
