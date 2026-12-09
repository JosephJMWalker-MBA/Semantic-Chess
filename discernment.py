"""Explicit player-selected priorities and retrospective self-assessment, never engine scoring."""
PRIORITIES={
    "preservation": ("Preservation", "What am I trying to retain?"),
    "opportunity": ("Opportunity", "What possibility am I trying to create?"),
    "defense": ("Defense", "What threat am I trying to address?"),
    "development": ("Development", "What capability or coordination am I trying to improve?"),
    "resolution": ("Resolution", "What am I trying to bring to a conclusion?")
}
REFLECTIONS={"served":"Served my priority","partly":"Partly served my priority","did-not":"Did not serve my priority","uncertain":"Still uncertain"}
MAX_DECLARATIONS=256

def describe(priority):
    if not isinstance(priority,str) or priority not in PRIORITIES:raise ValueError("Unknown discernment priority.")
    title,question=PRIORITIES[priority]
    return dict(priority=priority,title=title,question=question)
