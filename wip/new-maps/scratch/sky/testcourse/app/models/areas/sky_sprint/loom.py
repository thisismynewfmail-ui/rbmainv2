"""The Great Loom (a throwaway course that uses every machine)."""
AREA = {"name": "The Great Loom", "blurb": "Every machine there is, one after another."}
TWIST = {"kind": "overtime", "line": "Overtime! The whole loom is running fast!", "mind": "mind the shuttle",
         "says": "the weaver calls overtime and everything runs faster",
         "place": "a weaving shed the size of a cathedral"}
BADGES = []
SPEECH = [("ss_loom_shed", "The shed", 20, "A racer was caught by the shuttle.")]
CANNED = {("ss_loom_shed", "actor"): ["ow"], ("ss_loom_shed", "ally"): ["ouch"], ("ss_loom_shed", "enemy"): ["lol"]}


def describe(kind, event, name, team):
    by = str(event.get("by") or "somebody")
    if by == name:
        return ("The shuttle caught you.", "actor")
    return ("The shuttle caught %s." % by, "ally" if team and event.get("team") == team else "enemy")
