"""The Pocket Worlds' server half: runs, scores, saves and the pages.

The desktop worlds run on game hosts, processes of their own that simulate a
round and report in.  A pocket world runs in the phone; what is left for the
server is everything a phone cannot be trusted with or cannot know: which
map is live, whether a child may play right now, what a score is worth, who
is above whom, and who is playing what at this moment.

    store.py    the tables (best scores, today's scores, saves) and the
                saves themselves
    device.py   which side of the site a visitor sees: a phone or a tablet
                ("touch") or a computer ("desk")
    play.py     live runs: a run's signed token, the beats that keep a player
                "in" a world, the ticker that reports them the way a game host
                would, and booking a finished run
    scores.py   the boards, places, stars, ghosts and the crowd
    stats.py    what a run may add to a player's badges
    bots.py     the platform's synthetic players having a go now and then
    qr.py       the square a phone's camera reads off a computer's screen
    views.py    the game page of every pocket world, and /api/pocket/*

What a world *is* -- its maps, its star scores, its badges -- is
``app/models/pocket_worlds/``; the games themselves are
``static/js/pocket/``.  ``tools/pockettests.py`` holds all of this to its
rules, with no server running.
"""
