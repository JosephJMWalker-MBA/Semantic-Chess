"""Deterministic metamorphic checks; python-chess is also the production rules dependency."""
import random
import unittest
import chess
from semantic import Game, lottery, SIMILAR
from report import build_report

class Invariants(unittest.TestCase):
    def test_lottery_population(self):
        for seed in range(256):
            layout=lottery(seed)
            self.assertEqual(layout,lottery(seed),seed)
            positions={v["code"]:s for s,v in layout.items()}
            self.assertEqual(len(positions),64,seed)
            for group in SIMILAR:
                cells=[positions[c] for c in group if c in positions]
                for i,a in enumerate(cells):
                    for b in cells[i+1:]:
                        self.assertGreater(chess.square_distance(a,b),1,seed)

    def test_cross_layout_and_identity_conservation(self):
        for seed in range(16):
            rng=random.Random(seed)
            a,b=Game(seed=seed),Game(seed=seed+1000)
            oracle=chess.Board()
            ids={s:chess.square_name(s) for s in oracle.piece_map()}
            captured=set()
            layouts=[g.record()["layout"] for g in (a,b)]
            for ply in range(100):
                legal=sorted(m.uci() for m in oracle.legal_moves) if not oracle.is_game_over() else []
                for g in (a,b):
                    self.assertEqual(sorted(g.state()["legal"]),legal,(seed,ply))
                    self.assertEqual(g.board.fen(),oracle.fen(),(seed,ply))
                    self.assertEqual({s:p["id"] for s,p in g.ids.items()},ids)
                if not legal:break
                uci=rng.choice(legal);m=chess.Move.from_uci(uci)
                src,dst=m.from_square,m.to_square
                actor=ids.pop(src)
                if oracle.is_capture(m):
                    capture=dst if not oracle.is_en_passant(m) else dst+(-8 if oracle.turn else 8)
                    captured.add(ids.pop(capture))
                if oracle.is_castling(m):
                    rank=chess.square_rank(src)
                    k=oracle.is_kingside_castling(m)
                    ids[chess.square(5 if k else 3,rank)]=ids.pop(chess.square(7 if k else 0,rank))
                ids[dst]=actor
                oracle.push(m)
                for g in (a,b):g.move(uci)
                self.assertEqual(len(set(ids.values())|captured),32)
                self.assertFalse(set(ids.values())&captured)
                self.assertEqual(a.history[-1]["actor"],b.history[-1]["actor"])
                self.assertEqual(a.history[-1]["captured"],b.history[-1]["captured"])
                if ply%25==0:
                    for g in (a,b):self.assertEqual(Game.from_record(g.record()).state(),g.state())
            for g,layout in zip((a,b),layouts):
                self.assertEqual(g.record()["layout"],layout)
                roster=g.roster()
                self.assertEqual({p["id"] for p in roster if not p["active"]},captured)
                r=build_report(g)
                self.assertEqual(sum(v["captures"] for v in r["sides"].values()),len(captured))
                self.assertEqual(len(r["material_timeline"]),len(g.history)+1)
                self.assertEqual(Game.from_record(g.record()).state(),g.state())
            self.assertEqual(a.board.fen(),b.board.fen())
            self.assertEqual(build_report(a)["material_timeline"],build_report(b)["material_timeline"])

    def test_terminal_lock_and_automatic_repetition(self):
        for sequence,result in [
            (["f2f3","e7e5","g2g4","d8h4"],"0-1"),
            (["g1f3","g8f6","f3g1","f6g8"]*4,"1/2-1/2")]:
            g=Game(seed=42)
            for move in sequence:g.move(move)
            self.assertEqual(g.state()["result"],result)
            self.assertFalse(g.state()["legal"])
            before=g.record()
            with self.assertRaises(ValueError):g.move("e2e4")
            self.assertEqual(g.record(),before)
