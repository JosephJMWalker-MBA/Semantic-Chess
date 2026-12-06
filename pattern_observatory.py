"""Retrospective, geometric observations. No engine, search or live advice."""
import chess

SLIDERS=(chess.BISHOP,chess.ROOK,chess.QUEEN)
MAJOR_TARGETS=(chess.KNIGHT,chess.BISHOP,chess.ROOK,chess.QUEEN,chess.KING)

def name(square):
    return chess.square_name(square)

def piece_map(board):
    return {name(sq):piece.symbol() for sq,piece in sorted(board.piece_map().items())}

def attacks(board,source,color):
    # Pinned pieces still attack geometrically under chess rules. For the
    # tactical observations, exclude directions outside an absolute pin.
    return board.attacks(source) & board.pin(color,source)

def pins(board,color):
    king=board.king(not color)
    if king is None:return set()
    result=set()
    for source in sorted(chess.SquareSet(board.occupied_co[color])):
        piece=board.piece_at(source)
        if piece.piece_type not in SLIDERS:continue
        for target in board.attacks(source):
            victim=board.piece_at(target)
            if victim is None or victim.color==color or victim.piece_type==chess.KING:continue
            if board.is_pinned(not color,target) and source in board.pin(not color,target) and target in chess.SquareSet(chess.between(source,king)):
                result.add((source,target,king))
    return result

def observations(before,after,move):
    """New relationships established by this committed move, not all existing ones."""
    color=before.turn
    moved={move.to_square:move.from_square}
    if before.is_castling(move):
        rank=chess.square_rank(move.from_square)
        kingside=before.is_kingside_castling(move)
        moved[chess.square(5 if kingside else 3,rank)]=chess.square(7 if kingside else 0,rank)
    side="white" if color else "black"
    items=[]
    def add(kind,title,edges,description,study=None):
        items.append(dict(kind=kind,title=title,edges=[[name(a),name(b)] for a,b in edges],
                          description=description,study_id=study+"-"+side if study else None))
    for source in sorted(moved):
        piece=after.piece_at(source)
        if piece.piece_type!=chess.KNIGHT:continue
        def targets(board,sq):
            return {t for t in attacks(board,sq,color) if (p:=board.piece_at(t)) and p.color!=color and p.piece_type in MAJOR_TARGETS}
        new=targets(after,source)
        old=targets(before,moved[source])
        if len(new)>=2 and new-old:
            add("fork","Knight fork",[(source,t) for t in sorted(new)],
                "The knight now attacks multiple opposing non-pawn pieces; this does not establish a forced gain.","fork")
    prior=pins(before,color)
    for source,target,king in sorted(pins(after,color)):
        if (moved.get(source,source),target,king) not in prior:
            add("pin","Absolute pin",[(source,target),(target,king)],
                "The intervening piece is pinned to its king along this line.","pin")
    for source in sorted(chess.SquareSet(after.occupied_co[color])):
        piece=after.piece_at(source)
        if source in moved or piece.piece_type not in SLIDERS:continue
        for target in sorted(attacks(after,source,color)-attacks(before,source,color)):
            victim=after.piece_at(target)
            if victim and victim.color!=color and any(origin in chess.SquareSet(chess.between(source,target)) for origin in moved.values()):
                add("discovery","Discovered attack",[(source,target)],
                    "The committed move vacated a line, uncovering this stationary piece's attack. No forced outcome is asserted.","discovery")
    # New friendly protection involving the moved character(s), including the
    # castling rook. Restrict targets to non-pawn, non-king pieces for clarity.
    support=[]
    for source in sorted(chess.SquareSet(after.occupied_co[color])):
        for target in sorted(attacks(after,source,color)):
            victim=after.piece_at(target)
            if not victim or victim.color!=color or victim.piece_type not in (chess.KNIGHT,chess.BISHOP,chess.ROOK,chess.QUEEN):continue
            if source not in moved and target not in moved:continue
            old_source=moved.get(source,source)
            old_target=moved.get(target,target)
            if old_target not in attacks(before,old_source,color):
                support.append((source,target))
    if support:
        add("coordination","New friendly protection",support,
            "These friendly attack-map links were newly established by the move. They do not guarantee a legal recapture or prove effective coordination.")
    return items

def observe(game):
    result,_=game.result_info()
    if not result:
        return dict(version=1,eligible=False,items=[],reason="Pattern observations are available for finished records only.")
    board=chess.Board()
    moments=[]
    for ply,event in enumerate(game.history,1):
        move=chess.Move.from_uci(event["uci"])
        before=board.copy(stack=False)
        san=before.san(move)
        board.push(move)
        items=observations(before,board,move)
        if items:
            moments.append(dict(ply=ply,side="white" if before.turn else "black",san=san,uci=move.uci(),
                                before=piece_map(before),after=piece_map(board),patterns=items))
    return dict(version=1,eligible=True,items=moments,
                reason="Observed relationships created by committed moves, not missed opportunities, player weaknesses or engine evaluations.")
