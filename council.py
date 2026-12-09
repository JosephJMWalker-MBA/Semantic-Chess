"""Authored reflective prompts. No engine, evaluation, move selection or inferred intent."""
PERSPECTIVES={
    "empathy": ("Empathy", {
        "root": ("What possibilities might your opponent see?", ["Consider their available choices.", "Separate observable facts from your assumptions about intent."]),
        "branch": ("If this imagined position were your opponent's, what might deserve their attention?", ["Consider both sides' opportunities.", "Treat possible motives as hypotheses, not facts."]),
        "end": ("How might each side describe this imagined outcome?", ["Distinguish the board result from anyone's feelings."])}),
    "wisdom": ("Wisdom", {
        "root": ("What is worth preserving, and what trade-off are you willing to accept?", ["Name your own objective before comparing lines.", "Distinguish immediate gain from longer-term priorities."]),
        "branch": ("What does this imagined continuation preserve or give up?", ["Compare the continuation with your declared objective.", "Ask whether you would accept its consequences."]),
        "end": ("What trade-offs led to this imagined outcome?", ["Consider what was preserved and what was surrendered."])}),
    "precision": ("Precision", {
        "root": ("What can you verify before making your decision?", ["Check the exact move and its consequences.", "Distinguish verified legality from an estimate of quality."]),
        "branch": ("Which consequences have you actually checked in this line?", ["Check the sequence one ply at a time.", "Do not assume that an unexamined reply is impossible."]),
        "end": ("Which facts establish the hypothetical result?", ["Read the recorded result, not a guess about the position."])}),
    "foresight": ("Foresight", {
        "root": ("Which possible future deserves your attention?", ["Consider more than one continuation.", "Decide whether uncertainty merits spending intelligence."]),
        "branch": ("What could happen if the next response differs from your imagined line?", ["Revisit an earlier branch and compare alternatives.", "Remember that explored lines are possibilities, not predictions."]),
        "end": ("What alternative earlier decision would you want to examine?", ["Return to a previous branch rather than treating one outcome as inevitable."])})
}

def prompt(perspective,level,phase):
    if not isinstance(perspective,str) or perspective not in PERSPECTIVES:raise ValueError("Unknown Council perspective.")
    if level not in ("guided","question"):raise ValueError("Choose question or guided Council mode.")
    if phase not in ("root","branch","end"):raise ValueError("Invalid Council phase.")
    title,phases=PERSPECTIVES[perspective]
    question,steps=phases[phase]
    return dict(id="council-v1:"+perspective+":"+phase,perspective=perspective,title=title,phase=phase,level=level,
                question=question,steps=list(steps) if level=="guided" else [],
                scope="Authored reflection, not an AI adviser, engine evaluation, move recommendation or knowledge of another player's intent.")
