"""Stable position identity independent of archive, objective, or variant ordering."""
from hashlib import sha256

def position_id(board):
    # Halfmove/fullmove counters do not change the immediate geometry objective.
    return sha256(("classical-geometry-v1:"+" ".join(board.fen(en_passant="legal").split()[:4])).encode()).hexdigest()
