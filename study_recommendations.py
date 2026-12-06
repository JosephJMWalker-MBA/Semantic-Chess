"""Finished-record study links. No engine, weakness inference or Academy import."""
import chess

# Exact observed opening position, not a comprehensive opening classifier.
OPENINGS=[
 ("opening-italian","Italian Game","e2e4 e7e5 g1f3 b8c6 f1c4"),
 ("opening-ruy-lopez","Ruy Lopez","e2e4 e7e5 g1f3 b8c6 f1b5"),
 ("opening-sicilian","Sicilian Defense","e2e4 c7c5"),
 ("opening-french","French Defense","e2e4 e7e6"),
 ("opening-caro-kann","Caro-Kann","e2e4 c7c6"),
 ("opening-queens-gambit","Queen's Gambit","d2d4 d7d5 c2c4"),
]
STRUCTURES=[
 ("structure-french-chain","French Advance","e2e4 e7e6 d2d4 d7d5 e4e5"),
 ("structure-carlsbad","Carlsbad exchange position","d2d4 d7d5 c2c4 e7e6 b1c3 g8f6 c4d5 e6d5"),
 ("structure-sicilian-files","Open Sicilian position","e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6 b1c3 a7a6"),
 ("structure-isolated-queen-pawn","Isolated queen pawn position","d2d4 d7d5 c2c4 d5c4 g1f3 g8f6 e2e3 e7e6 f1c4 c7c5 e1g1 a7a6 d1e2 c5d4 e3d4"),
]

def position_key(board):
    return tuple(board.fen(en_passant="legal").split()[:4])

def targets(rows):
    result={}
    for uid,label,path in rows:
        board=chess.Board()
        for uci in path.split():board.push_uci(uci)
        result[position_key(board)]=(uid,label)
    return result

def recommend(game):
    result,termination=game.result_info()
    if not result:return dict(version=1,eligible=False,items=[],reason="Recommendations are available for finished records only.")
    opening=targets(OPENINGS);structures=targets(STRUCTURES)
    found_open=None;found_structure=None;promotion=None;context=None;castle=None
    board=chess.Board()
    for ply,event in enumerate(game.history,1):
        move=chess.Move.from_uci(event["uci"])
        side="white" if board.turn else "black"
        if move.promotion and promotion is None:promotion=(ply,side)
        if board.is_castling(move) and castle is None:castle=(ply,side)
        if context is None and event.get("journey",{}).get("context_seconds",0)>0:context=(ply,side)
        board.push(move)
        if ply<=20:
            key=position_key(board)
            if key in opening:found_open=(*opening[key],ply)
            if key in structures:found_structure=(*structures[key],ply)
    items=[]
    def add(uid,title,reason,ply,side=None):
        if uid not in {r["id"] for r in items}:items.append(dict(id=uid,title=title,reason=reason,ply=ply,side=side))
    if found_open:
        uid,label,ply=found_open
        add(uid,label,"The recorded game reached this opening position (exact board, turn, castling rights and legal en passant).",ply)
    if found_structure:
        uid,label,ply=found_structure
        add(uid,label,"The record reached the exact starting position of this structure study, possibly by transposition.",ply)
    if castle:
        ply,side=castle
        add("sequence-italian-two-knights","Development and castling","Castling occurred in the record. This illustrative opening sequence practices development before castling, regardless of the opening actually played.",ply,side)
    if promotion:
        ply,side=promotion
        add("endgame-escort-"+side,"Pawn advancement and promotion","A pawn promoted in the record. Practice a related bounded promotion objective.",ply,side)
    if context:
        ply,side=context
        add("investment-context","Context and travel expenditure","A recorded Journey arrival incurred a context surcharge. Compare costs in a separate fixed-map exercise.",ply,side)
    if board.is_checkmate():
        ply=len(game.history);side="black" if board.turn else "white"
        if len(board.piece_map())==32:
            add("conversion-full-board","Resolution without attrition","The record ended in checkmate with all 32 pieces remaining.",ply,side)
        else:
            add("conversion-material-temptation","Resolution rather than material","The record ended in checkmate. Practice recognizing resolution rather than collecting material.",ply,side)
    elif board.is_stalemate():
        add("conversion-stalemate","Distinguish stalemate from checkmate","The final board is stalemate.",len(game.history))
    if not items:
        return dict(version=1,eligible=True,items=[],reason="No linked study trigger was found. Free practice remains available.")
    return dict(version=1,eligible=True,items=items,reason="Related practice from observable events, not a diagnosis of errors or an engine evaluation.")
