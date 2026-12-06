"""Optional analysis-assisted soundtrack, isolated from game/clock authority.

One worker, at most one pending board copy, no queued analyses or move suggestions.
The coarse mood is intentionally not a strength, risk or psychological measurement.
"""
from concurrent.futures import ThreadPoolExecutor
import chess
import chess.engine
from opponent import engine_path

def board_mood(board):
    if board.is_game_over():return "resolution"
    if board.is_check():return "tense"
    captures=sum(board.is_capture(m) for m in board.legal_moves)
    return "tense" if captures>=4 else "building" if captures else "calm"

def mood_from_scores(base,scores,side):
    if not scores:return base
    scores=[s.pov(side) for s in scores]
    if any(s.is_mate() for s in scores):return "tense"
    values=[s.score() for s in scores]
    if any(v is None for v in values):return base
    # A substantial gap between the best and next-best evaluated choice
    # is a proxy for a forcing decision, not proof of tactical danger.
    gap=max(values)-min(values) if len(values)>1 else 0
    if gap>=90:return "tense"
    if gap>=40 and base=="calm":return "building"
    return base

def analyse(board):
    base=board_mood(board)
    if base=="resolution":return dict(status="ready",mood=base,source="board")
    path=engine_path()
    if not path:return dict(status="unavailable",mood=base,source="board")
    try:
        with chess.engine.SimpleEngine.popen_uci(path,timeout=2) as engine:
            info=engine.analyse(board,chess.engine.Limit(time=.20),multipv=2)
        scores=[row["score"] for row in info if "score" in row]
        if not scores:return dict(status="unavailable",mood=base,source="board")
        return dict(status="ready",mood=mood_from_scores(base,scores,board.turn),source="engine")
    except (OSError,ValueError,TypeError,KeyError,TimeoutError,chess.engine.EngineError):
        return dict(status="unavailable",mood=base,source="board")

class ScoreWorker:
    """Called only from the serial HTTP handler; worker owns a detached board."""
    def __init__(self,executor=None,analyzer=analyse):
        self.executor=executor if executor is not None else ThreadPoolExecutor(max_workers=1,thread_name_prefix="score")
        self.analyzer=analyzer
        self.revision=None
        self.future=None

    def request(self,revision,board):
        if self.future is not None:
            if not self.future.done():
                return dict(revision=revision,status="pending")
            if revision==self.revision:
                try:result=self.future.result()
                except Exception:result=dict(status="unavailable",mood=board_mood(board),source="board")
                return dict(revision=revision,**result)
        self.revision=revision
        self.future=self.executor.submit(self.analyzer,board.copy(stack=True))
        return dict(revision=revision,status="pending")
