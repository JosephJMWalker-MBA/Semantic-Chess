"""Authored transfer positions independently admitted against the motif detector."""
from hashlib import sha256
import chess
from pattern_observatory import observations,piece_map
from practice_identity import position_id

MOTIFS=("fork","pin","discovery","coordination")
# No new Academy IDs or implicit curriculum credit.
def candidates(catalog,source,kind,mode,seed):
    source_key=(source.board_fen(),source.turn,source.castling_xfen(),source.ep_square)
    mirror=source.mirror()
    mirrored_key=(mirror.board_fen(),mirror.turn,mirror.castling_xfen(),mirror.ep_square)
    result=[]
    for uid,lesson in sorted(catalog.items()):
        motif=lesson.get("motif")
        if lesson.get("course")=="coordination" and uid in ("coordination-arabian","coordination-opera"):
            motif="coordination"
        elif lesson.get("course")!="tactics":continue
        if motif not in MOTIFS or (mode=="transfer" and motif!=kind):continue
        board=chess.Board(lesson["fen"])
        key=(board.board_fen(),board.turn,board.castling_xfen(),board.ep_square)
        if key in (source_key,mirrored_key):continue
        move=chess.Move.from_uci(lesson["solution"])
        if not board.is_valid() or move not in board.legal_moves:continue
        after=board.copy(stack=False);after.push(move)
        if not any(p["kind"]==motif for p in observations(board,after,move)):continue
        result.append((uid,motif,lesson))
    # Stable for the exact record/moment, without exposing the answer in a token.
    result.sort(key=lambda x:sha256((seed+":"+x[0]).encode()).hexdigest())
    return result

def practice(catalog,source,kind,mode,seed,variant,action,move=None):
    pool=candidates(catalog,source,kind,mode,seed)
    if type(variant) is not int or not 0<=variant<len(pool):
        if not pool and variant==0:return dict(status="unavailable",variant_count=0)
        raise ValueError("Invalid transfer position")
    uid,motif,lesson=pool[variant]
    board=chess.Board(lesson["fen"])
    response=dict(status="ready",variant=variant,variant_count=len(pool),mode=mode,
                  side="white" if board.turn else "black",pieces=piece_map(board),position_id=position_id(board),
                  check=board.is_check(),castling=board.castling_xfen(),
                  en_passant=chess.square_name(board.ep_square) if board.has_legal_en_passant() else None,
                  scope="Independently authored Academy position. Prior exposure is unknown. No claim of general mastery or equivalent strategic value.")
    if action=="open":return response
    if action=="cue":return dict(response,status="cued",cue=motif,goal=lesson["goal"])
    if action=="reveal":
        m=chess.Move.from_uci(lesson["solution"])
        after=board.copy(stack=False);after.push(m)
        return dict(response,status="revealed",study_id=uid,reference=dict(uci=m.uci(),san=board.san(m),pieces=piece_map(after),
            patterns=[p for p in observations(board,after,m) if p["kind"]==motif]))
    try:
        if not isinstance(move,str) or len(move) not in (4,5):raise ValueError()
        m=chess.Move.from_uci(move)
    except ValueError:return dict(response,status="illegal")
    if m not in board.legal_moves:return dict(response,status="illegal")
    after=board.copy(stack=False);after.push(m)
    patterns=[p for p in observations(board,after,m) if p["kind"]==motif]
    return dict(response,status="transferred" if patterns else "different",
                attempt=dict(uci=m.uci(),san=board.san(m),pieces=piece_map(after),patterns=patterns),
                **({"study_id":uid,"matched_motif":motif} if patterns else {}))
