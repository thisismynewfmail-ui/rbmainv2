"""What the landing page says about Roblox, and where every word comes from.

The parent landing page (``/parent_signup_l``) names one other platform, in
one section ("Out there"), and only with facts a parent can check for
themselves:

* every **quote** is verbatim from the report linked beside it;
* every **lawsuit** is what the government that filed it *alleges* -- the
  company disputes them, and the page says so;
* every **criminal case** is as reported by police, prosecutors or the local
  press, and a person charged is not a person convicted -- the page says
  that too;
* every **safety tool** the page shows struck out is stamped with what a
  government suing the company says happened to it, and quoted, word for
  word, from that government's own announcement of its lawsuit.

Each entry carries its date, its source and the link the page shows, so a
claim can never drift away from its evidence, and ``tools/familytests.py``
checks that every entry still has all three.

To add a story: primary sources first (an attorney general's, a county's or
a police force's own release), then established news outlets.  Never a law
firm's marketing page, never a tracker that aggregates other trackers, and
never a paraphrase inside quotation marks.  Headlines are copied as
published (shortened only with an ellipsis); the page sets them in sentence
case.  Anything that could not be checked against its source is left out --
a page that asks parents to trust it cannot afford one claim that fails.
"""
from __future__ import annotations

import datetime as _dt
from typing import Any, Dict, List

# The year the "this year alone" wall speaks for.  Every story on it must be
# from this year; the tests hold the list to it.
YEAR = 2026

# ------------------------------------------------------------------ quotes
# Two sentences, side by side: what the company's chief executive said, and
# what a government suing it said.  ``cue`` is the line above a quote (what
# it answers), ``mark`` the words in it the page underlines -- they must be
# in ``text`` word for word.
QUOTES: List[Dict[str, Any]] = [
    {
        "id": "ceo",
        "cue": "Asked about putting betting inside Roblox, its CEO said:",
        "text": "It sounds very fun and obvious; I love that.",
        "mark": "I love that.",
        "aside": "…a brilliant idea if it can be done in an educational way that’s legal.",
        "who": "David Baszucki",
        "role": "Roblox CEO",
        "context": "asked on The New York Times’ Hard Fork podcast whether he’d put "
                   "a prediction market — betting on outcomes — inside Roblox",
        "date": "2025-11-21",
        "outlet": "PCGamesN",
        "url": "https://www.pcgamesn.com/roblox/interview-child-safety",
    },
    {
        "id": "county",
        "cue": "Suing Roblox, Los Angeles County said:",
        "text": "This is not about a minor lapse in safety. It is about a company that gives "
                "pedophiles powerful tools to prey on innocent and unsuspecting children.",
        "mark": "gives pedophiles powerful tools to prey on innocent and unsuspecting children",
        "aside": "",
        "who": "Dawyn R. Harrison",
        "role": "Los Angeles County Counsel",
        "context": "announcing the county’s lawsuit against Roblox",
        "date": "2026-02-19",
        "outlet": "County of Los Angeles",
        "url": "https://counsel.lacounty.gov/la-county-sues-roblox-for-unfair-and-deceptive-business-"
               "practices-that-endanger-and-exploit-children-gaming-platform-fails-to-protect-"
               "children-from-predators-and-inappropriate-content/",
    },
]

# ----------------------------------------------------------------- stories
# ``date`` is ISO, to the day where the source gives one and to the month
# where it doesn't.  ``kind`` picks the stamp: a lawsuit, or a stage of a
# criminal case (arrested, charged, sentenced).
KINDS = {
    "lawsuit": "Lawsuit",
    "arrested": "Arrested",
    "charged": "Charged",
    "sentenced": "Sentenced",
}

STORIES: List[Dict[str, Any]] = [
    {
        "date": "2026-02-04", "kind": "arrested", "where": "Florida",
        "headline": "Nebraska man arrested in Georgia with Florida sisters he met on Roblox…",
        "outlet": "Yahoo News",
        "url": "https://www.yahoo.com/news/articles/nebraska-man-arrested-georgia-florida-164757462.html",
    },
    {
        "date": "2026-02-19", "kind": "lawsuit", "where": "Los Angeles",
        "headline": "LA County sues Roblox for unfair and deceptive business practices that "
                    "endanger and exploit children",
        "outlet": "County of Los Angeles",
        "url": "https://counsel.lacounty.gov/la-county-sues-roblox-for-unfair-and-deceptive-business-"
               "practices-that-endanger-and-exploit-children-gaming-platform-fails-to-protect-"
               "children-from-predators-and-inappropriate-content/",
    },
    {
        "date": "2026-03-04", "kind": "lawsuit", "where": "Nebraska",
        "headline": "Nebraska Attorney General Hilgers files lawsuit against Roblox for enabling "
                    "child exploitation…",
        "outlet": "Nebraska Attorney General",
        "url": "https://ago.nebraska.gov/nebraska-attorney-general-hilgers-files-lawsuit-against-"
               "roblox-enabling-child-exploitation-and",
    },
    {
        "date": "2026-04-09", "kind": "sentenced", "where": "England",
        "headline": "Man jailed after grooming girl he met on Roblox",
        "outlet": "BBC News, via AOL",
        "url": "https://www.aol.com/articles/man-jailed-grooming-girl-met-135941315.html",
    },
    {
        "date": "2026-05-07", "kind": "lawsuit", "where": "Indiana",
        "headline": "To protect Hoosier children from online predators, Attorney General Todd "
                    "Rokita sues Roblox Corp. and Discord Inc.",
        "outlet": "State of Indiana",
        "url": "https://events.in.gov/event/to-protect-hoosier-children-from-online-predators-"
               "attorney-general-todd-rokita-sues-roblox-corp-and-discord-inc",
    },
    {
        "date": "2026-05-14", "kind": "lawsuit", "where": "Oklahoma",
        "headline": "Drummond files lawsuit against Roblox for endangering children and "
                    "deceiving parents",
        "outlet": "Oklahoma Attorney General",
        "url": "https://oklahoma.gov/oag/news/newsroom/2026/may/drummond-files-lawsuit-against-"
               "roblox-for-endangering-children-and-deceiving-parents.html",
    },
    {
        "date": "2026-06-22", "kind": "lawsuit", "where": "Arkansas",
        "headline": "Attorney General Griffin sues Roblox and Discord for knowingly profiting "
                    "from putting children at risk",
        "outlet": "Arkansas Attorney General",
        "url": "https://arkansasag.gov/news-release/attorney-general-griffin-sues-roblox-and-"
               "discord-for-knowingly-profiting-from-putting-children-at-risk/",
    },
    {
        "date": "2026-11-10", "kind": "charged", "where": "New Jersey",
        "headline": "East Newark man accused of soliciting explicit images from minor through Roblox",
        "outlet": "RLS Media",
        "url": "https://www.rlsmedia.com/article/east-newark-man-accused-soliciting-explicit-"
               "images-minor-through-roblox",
    },
    {
        "date": "2026-11-12", "kind": "charged", "where": "British Columbia",
        "headline": "Alberta man charged after allegedly luring B.C. girl through Roblox, "
                    "Kelowna RCMP say",
        "outlet": "Peace Arch News",
        "url": "https://peacearchnews.com/2026/11/12/alberta-man-charged-after-allegedly-luring-"
               "b-c-girl-through-roblox-kelowna-rcmp-say/",
    },
    {
        "date": "2026-11-30", "kind": "sentenced", "where": "Connecticut",
        "headline": "Santa Clarita man sentenced to 6 years for grooming girl he met on Roblox",
        "outlet": "KHTS Hometown Station",
        "url": "https://www.hometownstation.com/santa-clarita-news/crime/court/santa-clarita-man-"
               "sentenced-to-6-years-for-grooming-girl-he-met-on-roblox-620608",
    },
]

# --------------------------------------------------------- the missing tools
# Why the headlines keep coming: the safety tools Roblox didn't build, in the
# words of the governments suing it.  ``VERDICT`` is the line over them (its
# ``mark`` underlined, as in the quotes).  Each tool carries the word the page
# stamps on it, the icon struck out in its slot, and the sentence the stamp
# stands for -- word for word from that government's own announcement of its
# lawsuit, starting where the quote starts; ``cut`` marks one that stops before
# its sentence does.
_ARKANSAS = ("https://arkansasag.gov/news-release/attorney-general-griffin-sues-roblox-and-"
             "discord-for-knowingly-profiting-from-putting-children-at-risk/")

VERDICT: Dict[str, Any] = {
    "text": "These companies didn’t stumble into a child safety problem. They engineered one.",
    "mark": "They engineered one.",
    "who": "Tim Griffin",
    "role": "Arkansas Attorney General",
    "context": "suing Roblox and Discord",
    "date": "2026-06-22",
    "outlet": "Arkansas Attorney General",
    "url": _ARKANSAS,
}

TOOLS: List[Dict[str, Any]] = [
    {
        "tool": "Age checks", "stamp": "Withheld", "icon": "id-card",
        "quote": "Roblox deliberately withheld age-verification technology it already possessed",
        "cut": True,
        "by": "Arkansas", "date": "2026-06-22", "outlet": "Arkansas Attorney General",
        "url": _ARKANSAS,
    },
    {
        "tool": "Moderation", "stamp": "Not effective", "icon": "eye",
        "quote": "Roblox has failed to implement effective moderation or age verification systems, "
                 "despite repeated public assurances that its platform is safe for kids.",
        "cut": False,
        "by": "Los Angeles County", "date": "2026-02-19", "outlet": "County of Los Angeles",
        "url": "https://counsel.lacounty.gov/la-county-sues-roblox-for-unfair-and-deceptive-business-"
               "practices-that-endanger-and-exploit-children-gaming-platform-fails-to-protect-"
               "children-from-predators-and-inappropriate-content/",
    },
    {
        "tool": "Safety precautions", "stamp": "Refused", "icon": "shield",
        "quote": "Roblox has long refused to implement reasonable, common-sense, and feasible "
                 "safety precautions.",
        "cut": False,
        "by": "Nebraska", "date": "2026-03-04", "outlet": "Nebraska Attorney General",
        "url": "https://ago.nebraska.gov/nebraska-attorney-general-hilgers-files-lawsuit-against-"
               "roblox-enabling-child-exploitation-and",
    },
    {
        "tool": "Child-safety changes", "stamp": "Avoided", "icon": "sliders",
        "quote": "Roblox employees reported feeling explicit pressure to avoid changes that could "
                 "reduce platform engagement, even when those changes would protect children "
                 "from predators.",
        "cut": False,
        "by": "Oklahoma", "date": "2026-05-14", "outlet": "Oklahoma Attorney General",
        "url": "https://oklahoma.gov/oag/news/newsroom/2026/may/drummond-files-lawsuit-against-"
               "roblox-for-endangering-children-and-deceiving-parents.html",
    },
]

# What the page says under the wall, in full, so the fairness note travels
# with the facts it qualifies.
FAIRNESS = ("Quotes are word for word from the reports linked. Lawsuits are the allegations "
            "of the governments that filed them, and Roblox disputes them. Criminal cases are "
            "as reported by police, prosecutors and the press; anyone charged is presumed "
            "innocent unless proven guilty.")

_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _when(iso: str) -> Dict[str, Any]:
    """``2026-11-30`` -> {"short": "Nov 30", "long": "Nov 30, 2026", ...};
    a month-only date reads as the month."""
    parts = [int(p) for p in iso.split("-")]
    year, month = parts[0], parts[1]
    day = parts[2] if len(parts) > 2 else 0
    name = _MONTHS[month - 1]
    short = "%s %d" % (name, day) if day else name
    return {"iso": iso, "year": year, "month": month, "day": day, "short": short,
            "long": "%s, %d" % (short, year) if day else "%s %d" % (name, year)}


def _quoted(quote: Dict[str, Any]) -> Dict[str, Any]:
    """A quote dated, and in three pieces so the page can underline the
    marked words."""
    row = dict(quote)
    row["when"] = _when(quote["date"])
    before, mark, after = quote["text"], "", ""
    if quote.get("mark") and quote["mark"] in quote["text"]:
        before, after = quote["text"].split(quote["mark"], 1)
        mark = quote["mark"]
    row["before"], row["marked"], row["after"] = before, mark, after
    return row


def for_landing() -> Dict[str, Any]:
    """Everything the "Out there" section shows, oldest story first."""
    stories = []
    for story in sorted(STORIES, key=lambda s: s["date"]):
        row = dict(story)
        row["when"] = _when(story["date"])
        row["label"] = KINDS.get(story["kind"], story["kind"].title())
        row["legal"] = story["kind"] == "lawsuit"
        stories.append(row)
    quotes = [_quoted(quote) for quote in QUOTES]
    tools = []
    for tool in TOOLS:
        row = dict(tool)
        row["when"] = _when(tool["date"])
        tools.append(row)
    return {
        "year": YEAR,
        "quotes": {q["id"]: q for q in quotes},
        "verdict": _quoted(VERDICT),
        "tools": tools,
        "stories": stories,
        "lawsuits": sum(1 for s in stories if s["legal"]),
        "cases": sum(1 for s in stories if not s["legal"]),
        "fairness": FAIRNESS,
        "checked": _dt.date(2026, 12, 6).isoformat(),
    }
