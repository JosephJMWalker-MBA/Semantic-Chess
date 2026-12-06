"""Authoritative chess state and persistent semantic identities."""
import chess
import chess.pgn
import random
import secrets
import journey_rules as jr

ROWS = [
"US:America CA:Canada MX:Mexico BR:Brazil GB-ENG:England FR:France DE:Germany IT:Italy",
"ES:Spain PT:Portugal NL:Netherlands BE:Belgium CH:Switzerland SE:Sweden NO:Norway FI:Finland",
"PL:Poland UA:Ukraine RU:Russia TR:Turkey GR:Greece EG:Egypt DZ:Algeria MA:Morocco",
"TN:Tunisia LY:Libya KE:Kenya ET:Ethiopia NG:Nigeria ZA:South_Africa SA:Saudi_Arabia IR:Iran",
"IL:Israel IQ:Iraq IN:India CN:China JP:Japan KR:South_Korea ID:Indonesia PH:Philippines",
"VN:Vietnam TH:Thailand MY:Malaysia SG:Singapore AU:Australia NZ:New_Zealand PG:Papua_New_Guinea FJ:Fiji",
"AR:Argentina CL:Chile PE:Peru CO:Colombia VE:Venezuela BO:Bolivia UY:Uruguay PY:Paraguay",
"IE:Ireland GB-WLS:Wales GB-SCT:Scotland DK:Denmark IS:Iceland AT:Austria HU:Hungary RO:Romania"]
LOCATIONS = {}
for row, line in enumerate(ROWS):
    for col, item in enumerate(line.split()):
        code, name = item.split(":")
        LOCATIONS[chess.square(col, 7-row)] = dict(code=code.lower(), name=name.replace("_"," "))

# Curated visual-confusion groups; avoid edge AND corner adjacency.
SIMILAR = [
    {"au","nz","fj"}, {"co","ve","ec"}, {"id","pl","sg"},
    {"ro","td"}, {"ie","it","mx"}, {"nl","ru","py"},
    {"hu","ir","bg"}, {"no","is","dk","fi","se"},
    {"eg","iq","sy"}, {"ma","tr","tn"}, {"jp","bd"},
]
def lottery(seed):
    rng = random.Random(seed)
    entries = list(LOCATIONS.values())
    for _ in range(10000):
        rng.shuffle(entries)
        layout = dict(zip(chess.SQUARES, entries))
        positions = {value["code"]: sq for sq,value in layout.items()}
        groups = [[positions[c] for c in sorted(group) if c in positions] for group in SIMILAR]
        if all(chess.square_distance(a,b) > 1 for group in groups
               for i,a in enumerate(group) for b in group[i+1:]):
            return {sq: dict(value) for sq,value in layout.items()}
    raise RuntimeError("Unable to produce separated flag layout")

NAMES = {7:"Rex Blake Carter Diana Arthur Elliot Graham Harris",
         6:"Jack Doug Fred Sam Luke Owen Max Ben",
         1:"Alice Beth Clara Daisy Eva Flora Grace Hope",
         0:"Miles Noah Caleb Eliza Henry Victor Ethan Leo"}

class Game:
    def __init__(self, seed=None, opponent="human", difficulty="standard", human_side="white", mode="standard"):
        self._initialize(seed,opponent,difficulty,human_side,mode=mode)

    def _initialize(self,seed,opponent,difficulty,human_side,validated_layout=None,mode="standard"):
        """Shared fresh-board initialization; only from_record supplies a validated layout."""
        if seed is not None and (type(seed) is not int or not 0 <= seed < 2**32):
            raise ValueError("Invalid lottery seed")
        if opponent not in ("human", "stockfish"):
            raise ValueError("Invalid opponent")
        if difficulty not in ("casual", "standard", "challenge"):
            raise ValueError("Invalid difficulty")
        if human_side not in ("white", "black"):
            raise ValueError("Invalid human side")
        if mode not in ("standard",jr.POLICY) or (mode==jr.POLICY and opponent!="human"):
            raise ValueError("Journey pilot requires two human players")
        self.mode=mode
        self.remaining={"white":jr.INITIAL_SECONDS,"black":jr.INITIAL_SECONDS} if mode==jr.POLICY else None
        self.human_side = human_side
        self.difficulty = difficulty
        self.seed = secrets.randbits(32) if seed is None else seed
        self.locations = lottery(self.seed) if validated_layout is None else validated_layout
        self.opponent = opponent
        self.board = chess.Board()
        self.ids = {sq: {"id": chess.square_name(sq), "name": NAMES[chess.square_rank(sq)].split()[chess.square_file(sq)]}
                    for sq in self.board.piece_map()}
        self.history = []

    def computer_due(self):
        return (self.opponent == "stockfish"
                and self.board.turn != (self.human_side == "white")
                and not self.board.is_game_over())

    def result_info(self):
        if self.remaining is not None:
            for side,seconds in self.remaining.items():
                if seconds==0:
                    return ("0-1" if side=="white" else "1-0","journey budget exhausted")
        outcome=self.board.outcome()
        return (outcome.result(),outcome.termination.name.lower().replace("_"," ")) if outcome else (None,None)

    def journey_state(self,include_quotes=False):
        if self.remaining is None:return None
        data=dict(policy=jr.POLICY,initial_seconds=jr.INITIAL_SECONDS,remaining=dict(self.remaining),
            seconds_per_step=jr.SECONDS_PER_STEP,context_seconds=jr.CONFLICT_SECONDS,
            coverage="Dated Ukraine/Russia pilot only; unlisted places are not classified as peaceful.",
            briefings={jr.BRIEFING_ID:dict(jr.BRIEFING)},
            conflict_locations=[dict(square=chess.square_name(s),country=v['name'],code=v['code'],briefing=jr.DESTINATIONS[v['code']],context_seconds=jr.CONFLICT_SECONDS)
                for s,v in sorted(self.locations.items()) if v['code'] in jr.DESTINATIONS])
        if include_quotes:
            data["quotes"]={m.uci():jr.quote(self.board,m,self.locations) for m in self.board.legal_moves} if self.result_info()[0] is None else {}
        return data

    def move(self, uci, acknowledgments=None):
        if not isinstance(uci, str):
            raise ValueError('Expected move notation')
        m = chess.Move.from_uci(uci)
        b = self.board
        if self.result_info()[0] is not None or m not in b.legal_moves:
            raise ValueError("Illegal move or game over")
        estimate=None
        if self.remaining is not None:
            estimate=jr.quote(b,m,self.locations)
            jr.verify_acknowledgments(estimate,[] if acknowledgments is None else acknowledgments)
        elif acknowledgments not in (None,[]):
            raise ValueError("Conflict acknowledgment is not a standard chess move field")
        side="white" if b.turn else "black"
        src, dst = m.from_square, m.to_square
        actor = self.ids[src]
        capture_sq = dst
        if b.is_en_passant(m):
            capture_sq = dst - 8 if b.turn else dst + 8
        captured = self.ids.get(capture_sq) if b.is_capture(m) else None
        event = dict(uci=uci, san=b.san(m), actor=actor.copy(),
                     origin=self.locations[src]["name"], destination=self.locations[dst]["name"],
                     captured=captured.copy() if captured else None,
                     promotion=chess.piece_name(m.promotion) if m.promotion else None)
        if b.is_castling(m):
            rank = chess.square_rank(src)
            kingside = b.is_kingside_castling(m)
            rook_src = chess.square(7 if kingside else 0,rank)
            rook_dst = chess.square(5 if kingside else 3,rank)
            rook = self.ids.pop(rook_src)
            self.ids[rook_dst] = rook
            event["rook"] = dict(actor=rook.copy(), origin=self.locations[rook_src]["name"], destination=self.locations[rook_dst]["name"])
        if captured:
            self.ids.pop(capture_sq)
        self.ids.pop(src)
        self.ids[dst] = actor
        b.push(m)
        if estimate is not None:
            before=self.remaining[side]
            self.remaining[side]=max(0,before-estimate["total_seconds"])
            event["journey"]=dict(estimate,side=side,before_seconds=before,after_seconds=self.remaining[side])
        self.history.append(event)
        assert set(self.ids) == set(b.piece_map())
        return event

    def record(self):
        """Portable versioned record; history is derived by legal replay."""
        record=dict(version=1, seed=self.seed, opponent=self.opponent,
                    difficulty=self.difficulty, human_side=self.human_side,
                    layout={chess.square_name(s): v["code"] for s,v in self.locations.items()},
                    moves=[e["uci"] for e in self.history])
        if self.remaining is not None:
            record.update(version=2,policy=jr.POLICY,acknowledgments=[e["journey"]["acknowledgments"] for e in self.history])
        return record

    @classmethod
    def from_record(cls, record):
        if not isinstance(record, dict) or type(record.get("version")) is not int or record["version"] not in (1,2):
            raise ValueError("Unsupported game record")
        seed = record["seed"]
        if type(seed) is not int or not 0 <= seed < 2**32:
            raise ValueError("Invalid saved seed")
        layout = record["layout"]
        by_code = {v["code"]:v for v in LOCATIONS.values()}
        if (not isinstance(layout, dict) or set(layout) != set(chess.SQUARE_NAMES)
                or any(not isinstance(v,str) for v in layout.values())
                or set(layout.values()) != set(by_code)):
            raise ValueError("Invalid saved layout")
        moves = record["moves"]
        if not isinstance(moves, list) or len(moves)>18000:
            raise ValueError("Invalid move history")
        mode="standard"
        acknowledgments=[None]*len(moves)
        if record["version"]==2:
            if record.get("policy")!=jr.POLICY:raise ValueError("Unsupported journey policy")
            mode=jr.POLICY
            acknowledgments=record.get("acknowledgments")
            if not isinstance(acknowledgments,list) or len(acknowledgments)!=len(moves) or any(not isinstance(a,list) for a in acknowledgments):
                raise ValueError("Invalid journey acknowledgment history")
        # The explicit saved permutation is authoritative, including valid legacy
        # layouts that differ from today's seeded lottery. Do not generate a
        # new layout merely to throw it away. Replay still checks every move.
        validated_layout = {chess.parse_square(s):dict(by_code[c]) for s,c in layout.items()}
        game = cls.__new__(cls)
        game._initialize(seed,record["opponent"],record["difficulty"],
                         record.get("human_side","white"),validated_layout,mode=mode)
        for move,ack in zip(moves,acknowledgments):
            game.move(move,ack)
        return game

    def at_ply(self, ply):
        """Read-only historical position, preserving the exact flag layout."""
        if type(ply) is not int or not 0 <= ply <= len(self.history):
            raise ValueError("Invalid review ply")
        record = self.record()
        record["moves"] = record["moves"][:ply]
        if record["version"]==2:record["acknowledgments"]=record["acknowledgments"][:ply]
        return self.from_record(record)

    def fresh_layout(self, opponent, difficulty, human_side="white",mode=None):
        record = self.record()
        record.update(moves=[], opponent=opponent, difficulty=difficulty, human_side=human_side)
        mode=self.mode if mode is None else mode
        if mode==jr.POLICY:record.update(version=2,policy=jr.POLICY,acknowledgments=[])
        elif mode=="standard":
            record.update(version=1);record.pop("policy",None);record.pop("acknowledgments",None)
        else:raise ValueError("Invalid mode")
        return self.from_record(record)

    def roster(self):
        """All 32 original identities, including captured characters."""
        result = {}
        initial = chess.Board()
        for rank, names in NAMES.items():
            for file, name in enumerate(names.split()):
                sq = chess.square(file, rank)
                uid = chess.square_name(sq)
                result[uid] = dict(id=uid, name=name,
                    side="white" if rank < 2 else "black",
                    capability=chess.piece_name(initial.piece_type_at(sq)),
                    location=self.locations[sq]["name"], square=uid,
                    active=True, moves=0, captures=0, self_actualized=False,
                    captured_by=None, journey=[self.locations[sq]["name"]])
        for e in self.history:
            p = result[e["actor"]["id"]]
            p["moves"] += 1
            p["journey"].append(e["destination"])
            p["location"] = e["destination"]
            if e["promotion"]:
                p.update(capability=e["promotion"], self_actualized=True)
            if e["captured"]:
                p["captures"] += 1
                victim = result[e["captured"]["id"]]
                victim.update(active=False, square=None, captured_by=p["name"])
            if e.get("rook"):
                rook = result[e["rook"]["actor"]["id"]]
                rook["moves"] += 1
                rook["location"] = e["rook"]["destination"]
                rook["journey"].append(e["rook"]["destination"])
        for sq, identity in self.ids.items():
            # Custom test fixtures may intentionally supply noncanonical names.
            p = result.get(identity["id"])
            if p and p["name"] == identity["name"]:
                p.update(square=chess.square_name(sq), active=True,
                         location=self.locations[sq]["name"])
        return sorted(result.values(), key=lambda p:(p["side"]!="white",p["name"]))

    def undo(self):
        if not self.history:
            raise ValueError("No moves to undo")
        record = self.record()
        # Undo the latest human decision plus its computer reply, if any.
        # When the human is Black, preserve the computer's opening move.
        if self.opponent == "stockfish":
            human_parity = 0 if self.human_side == "white" else 1
            last_human = next((i for i in range(len(self.history)-1, -1, -1)
                               if i % 2 == human_parity), None)
            if last_human is None:
                raise ValueError("No human move to undo")
            record["moves"] = record["moves"][:last_human]
        else:
            record["moves"] = record["moves"][:-1]
        if record["version"]==2:record["acknowledgments"]=record["acknowledgments"][:len(record["moves"])]
        return self.from_record(record)

    def pgn(self):
        game = chess.pgn.Game.from_board(self.board)
        game.headers["Event"] = "Semantic Chess"
        game.headers["White"] = "Stockfish" if self.opponent=="stockfish" and self.human_side=="black" else "Human / White"
        game.headers["Black"] = "Stockfish" if self.opponent=="stockfish" and self.human_side=="white" else "Human / Black"
        game.headers["SemanticSeed"] = str(self.seed)
        if self.remaining is not None:
            result,termination=self.result_info();game.headers["Result"]=result or "*";game.headers["SemanticPolicy"]=jr.POLICY
            if termination:game.headers["Termination"]=termination
        return str(game) + "\n"

    def state(self):
        b = self.board
        result,termination=self.result_info()
        state=dict(seed=self.seed, opponent=self.opponent, difficulty=self.difficulty, human_side=self.human_side,
                    computer_due=self.computer_due(), can_undo=len(self.history) > (1 if self.opponent=="stockfish" and self.human_side=="black" else 0), fen=b.fen(), turn="white" if b.turn else "black",
                    check=b.is_check(), result=result,
                    termination=termination,
                    legal=[m.uci() for m in b.legal_moves] if result is None else [],
                    squares=[dict(square=chess.square_name(s), **self.locations[s],
                                  piece=dict(**self.ids[s], symbol=b.piece_at(s).symbol(),
                                             capability=chess.piece_name(b.piece_type_at(s)),
                                             self_actualized=bool(b.promoted & chess.BB_SQUARES[s]))
                                  if s in self.ids else None)
                             for s in sorted(self.locations, key=lambda s: (-chess.square_rank(s),chess.square_file(s)))],
                    history=self.history)
        if self.remaining is not None:state["journey"]=self.journey_state(include_quotes=True)
        return state
