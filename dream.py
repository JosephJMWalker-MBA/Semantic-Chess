"""Hypothetical lines anchored to an authoritative live revision. Never commit."""
import chess
from pattern_observatory import piece_map

MAX_PLIES=24

def replay(board,line):
    if not isinstance(line,list) or len(line)>MAX_PLIES:
        raise ValueError("Dream line must contain at most 24 hypothetical plies.")
    b=board.copy(stack=True);sans=[]
    for uci in line:
        if not isinstance(uci,str) or len(uci) not in (4,5):
            raise ValueError("Invalid hypothetical move.")
        if b.is_game_over():raise ValueError("Hypothetical line already ended.")
        move=chess.Move.from_uci(uci)
        if move not in b.legal_moves:raise ValueError("Illegal hypothetical move.")
        sans.append(b.san(move));b.push(move)
    return b,sans

def project(board,line):
    b,sans=replay(board,line)
    outcome=b.outcome()
    return b,dict(line=line,san=sans,pieces=piece_map(b),side="white" if b.turn else "black",
        check=b.is_check(),result=outcome.result() if outcome else None,
        legal=[m.uci() for m in b.legal_moves] if not outcome and len(line)<MAX_PLIES else [],
        max_plies=MAX_PLIES)
