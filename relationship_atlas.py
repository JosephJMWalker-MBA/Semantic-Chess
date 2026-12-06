"""Bounded descriptive character relationships from admitted finished records."""
from collections import defaultdict
import chess
from semantic import NAMES
from pattern_observatory import piece_map

MAX_LINKS_PER_CHARACTER=40
MAX_EXAMPLES=2
KINDS=("coordination","fork","discovery","restriction","king_line","capture")

class Atlas:
    def __init__(self):
        board=chess.Board()
        self.characters={}
        for rank,names in NAMES.items():
            for file,name in enumerate(names.split()):
                sq=chess.square(file,rank)
                uid=chess.square_name(sq)
                piece=board.piece_at(sq)
                self.characters[uid]=dict(id=uid,name=name,side="white" if piece.color else "black",initial=piece.symbol())
        self.links={}
        self.promotions=defaultdict(dict)
        self.events={}

    def character(self,uid,symbol):
        return dict(id=uid,name=self.characters[uid]["name"],capability=symbol)

    def add(self,kind,source,target,evidence):
        key=(kind,source["id"],source["capability"],target["id"],target["capability"])
        entry=self.links.setdefault(key,dict(kind=kind,source=source,target=target,occurrences=0,records=set(),examples=[]))
        self.count(entry,evidence)

    @staticmethod
    def count(entry,evidence):
        uid=evidence["record_id"]
        entry["occurrences"]+=1
        if uid not in entry["records"] and len(entry["examples"])<MAX_EXAMPLES:
            entry["examples"].append(evidence)
        entry["records"].add(uid)

    def pattern(self,kind,edge_index,source,target,evidence):
        # A pin is a typed two-edge relation, not two attacks.
        if kind=="pin":kind="restriction" if edge_index==0 else "king_line"
        self.add(kind,source,target,evidence)

    def lifecycle(self,uid,ply,event,board,move,ids):
        if not (board.is_capture(move) or move.promotion):return
        actor_id=ids[move.from_square]
        actor=self.character(actor_id,board.piece_at(move.from_square).symbol())
        after=board.copy(stack=False);after.push(move)
        key=uid+":"+str(ply)
        evidence=dict(record_id=uid,ply=ply,san=board.san(move),side="white" if board.turn else "black",event_key=key)
        details=dict(record_id=uid,ply=ply,san=evidence["san"],before=piece_map(board),after=piece_map(after),
                     source=chess.square_name(move.from_square),destination=chess.square_name(move.to_square))
        if board.is_capture(move):
            sq=move.to_square
            if board.is_en_passant(move):sq+=-8 if board.turn else 8
            victim=self.character(ids[sq],board.piece_at(sq).symbol())
            details.update(capture=dict(actor=actor,victim=victim,square=chess.square_name(sq)))
            self.add("capture",actor,victim,evidence)
        if move.promotion:
            symbol=after.piece_at(move.to_square).symbol()
            details.update(promotion=dict(character=actor,capability=symbol))
            entry=self.promotions[actor_id].setdefault(symbol,dict(capability=symbol,occurrences=0,records=set(),examples=[]))
            self.count(entry,evidence)
        self.events[key]=details

    @staticmethod
    def finish(entry):
        return dict(entry,records=len(entry["records"]))

    def result(self):
        ordered=sorted(self.links.values(),key=lambda e:(-len(e["records"]),-e["occurrences"],e["kind"],e["source"]["id"],e["target"]["id"],e["source"]["capability"],e["target"]["capability"]))
        characters=[]
        admitted={}
        event_keys=set()
        for uid,c in sorted(self.characters.items()):
            links=[e for e in ordered if uid in (e["source"]["id"],e["target"]["id"])]
            chosen=links[:MAX_LINKS_PER_CHARACTER]
            link_ids=[]
            for e in chosen:
                key=":".join((e["kind"],e["source"]["id"],e["source"]["capability"],e["target"]["id"],e["target"]["capability"]))
                link_ids.append(key);admitted[key]=self.finish(e)
            promotions=[self.finish(e) for _,e in sorted(self.promotions[uid].items())]
            for e in promotions:
                event_keys.update(x["event_key"] for x in e["examples"])
            characters.append(dict(c,link_ids=link_ids,link_total=len(links),
                                   link_occurrences=sum(e["occurrences"] for e in links),promotions=promotions))
        for e in admitted.values():
            event_keys.update(x["event_key"] for x in e["examples"] if "event_key" in x)
        return dict(version=1,characters=characters,links=admitted,
                    events={key:self.events[key] for key in sorted(event_keys)},
                    limits=dict(links_per_character=MAX_LINKS_PER_CHARACTER,examples=MAX_EXAMPLES),
                    reason="Recorded relationships and capture/promotion events, not inferred intentions, sacrifices, ability or causality. Character IDs denote original starting positions across snapshots.")
