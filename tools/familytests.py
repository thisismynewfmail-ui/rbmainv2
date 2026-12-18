#!/usr/bin/env python3
"""Family accounts: parents, child accounts, the controls and Safe Chat.

Needs no server and works in a throwaway data directory:

    python3 tools/familytests.py            # everything
    python3 tools/familytests.py shield     # one group (shield, accounts,
                                            # social, privacy, play, money,
                                            # bots, game, insights, evidence,
                                            # pages, reset, modern)

The groups prove the rules rather than assume them: a child in "approve"
mode really cannot gain a friend without the parent's OK, a phone number in
a message really never reaches the other side, the daily limit really kicks
a child out of a round, and nothing a stranger can see says an account is a
child's or has a parent.
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
import time
import traceback

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from app import config  # noqa: E402

_tmp = tempfile.mkdtemp(prefix="bh-familytests-")
config.DATA_DIR = config.Path(_tmp)
config.DB_PATH = config.DATA_DIR / "t.sqlite3"
os.environ["BLOCKHAVEN_BOTS"] = "0"

from app import db  # noqa: E402

RESULTS = {"pass": 0, "fail": 0}


def check(cond, label):
    if cond:
        RESULTS["pass"] += 1
    else:
        RESULTS["fail"] += 1
        print("  FAIL  %s" % label)


def raises(fn, exc_type, label):
    try:
        fn()
    except exc_type:
        RESULTS["pass"] += 1
        return
    except Exception as exc:  # pragma: no cover - reported
        RESULTS["fail"] += 1
        print("  FAIL  %s (raised %r)" % (label, exc))
        return
    RESULTS["fail"] += 1
    print("  FAIL  %s (did not raise)" % label)


def setup():
    from app import bootstrap
    db.init_db()
    bootstrap.sync_catalog()
    from app.models import worlds
    worlds.ensure_rows()


# ------------------------------------------------------------------ fixtures

_n = [0]


def player(prefix="Player"):
    from app.models import users
    _n[0] += 1
    return users.create_user("%s%d" % (prefix, _n[0]), "pass1234")


def parent(prefix="Mum"):
    from app.family import accounts
    _n[0] += 1
    name = "%s%d" % (prefix, _n[0])
    return accounts.create(name, "longenough1", "Sam", "%s@example.com" % name.lower(),
                           "parent", "America/New_York", -300, {"utm_source": "facebook"})


def kid(par, name=None, controls=None, year=None):
    from app.family import children
    _n[0] += 1
    return children.create(par, "Mia", year or (time.gmtime().tm_year - 9),
                           name or "Kid%d" % _n[0], "kidpass9",
                           {"body_type": "female", "colors": {"torso": "#c4281c"}},
                           controls or {})


def befriend(a, b):
    db.execute("INSERT OR REPLACE INTO friendships(user_low,user_high,requester_id,status,"
               "created_at,updated_at) VALUES(?,?,?,'accepted',?,?)",
               (min(a, b), max(a, b), a, int(time.time()), int(time.time())))


def make_bot():
    from app.models import users
    bot = player("Bot")
    db.execute("UPDATE users SET is_bot=1 WHERE id=?", (bot["id"],))
    return users.get_by_id(int(bot["id"]))


# -------------------------------------------------------------------- groups

def test_shield():
    from app.family import shield
    allow = ["gg", "good game. gg", "3 in a row!", "only 1 way in", "10 kills in a row",
             "my phone is dead brb", "my xbox is broken", "meet me at the flag",
             "follow me to the cart", "add me", "i have 1000000 noogets",
             "call me when ur ready", "score is 12 - 8", "push the steam cart",
             "hold the signal cabin", "my number one fan", "2nd place again",
             "we won 12 games in a row", "cockpit view", "nice shot!", "lol",
             "join the other team", "lets try the other map", "this app is fun",
             "talk to me in the lobby", "come talk to me at spawn"]
    for text in allow:
        check(shield.scan(text).action == "allow", "allowed: %r" % text)
    check(shield.scan("are you alone? need help", channel="game").action == "allow",
          "game chat: 'are you alone' is gameplay")
    block = ["my number is 555-123-4567", "five five five one two three four",
             "email me bob.smith@gmail.com", "its bob at gmail dot com",
             "i live at 42 maple street", "123 Oak Way is my house", "add me on snap",
             "add me on s n a p", "dm me on d1sc0rd", "my snap is coolkid_22",
             "r u on discord", "discord.gg/abc", "check out www.example.com",
             "where do you live", "dont tell your parents", "send me a pic", "kys",
             "are you home alone", "are you alone right now", "whats your real name",
             "asl?", "my xbox gamertag is Kid123", "text me",
             "add me on my other app", "talk to me on a different app",
             "find me on another platform", "lets chat on another app",
             "talk to me on snap", "chat with me on discord"]
    for text in block:
        check(shield.scan(text).blocked, "blocked: %r" % text)
    check(shield.scan("i want to die lol").action == "flag", "wellbeing flagged")
    check(shield.scan("this is shit").masked == "this is •••", "language masked")
    check(shield.scan("sh1t").action == "mask", "leetspeak language masked")
    v = shield.scan("call 555 123 4567 now")
    check("555" not in v.masked, "phone number blanked in the excerpt")
    # asking to meet somewhere: stopped in private, left alone in a game
    for text in ("meet me at the park after school", "wanna meet up?", "can we meet tomorrow",
                 "lets meet at the mall"):
        check(shield.scan(text).blocked, "meet-up blocked: %r" % text)
    for text in ("nice to meet you", "i want to meet new friends", "lets meet in the lobby",
                 "meet me at the spawn"):
        check(shield.scan(text).action == "allow", "not a meet-up: %r" % text)
    check(shield.scan("meet me at the park", channel="game").action == "allow",
          "game chat: meeting places are gameplay")
    # the parent's excerpt blanks the details and keeps the words around them
    ex = shield.excerpt("my number is 555 201 3344 text me")
    check("555" not in ex and ex.startswith("my number is"), "excerpt keeps context: %r" % ex)
    check(shield.excerpt("meet me at the park") == "meet me at the park", "meet-up quoted whole")
    check("maple" not in shield.excerpt("i live at 42 maple street"), "address blanked")
    check("fuck" not in shield.excerpt("this fucking map"), "language blanked for parents")
    check(shield.username_warnings("Mia2015", "Mia", 2015), "username warnings")
    check(not shield.username_warnings("PixelPanda42", "Mia", 2015), "clean username")


def test_accounts():
    from app.family import accounts, children
    from app.models import users
    p = parent()
    check(p["display_name"] == "Sam" and p["timezone"] == "America/New_York", "parent stored")
    check(accounts.authenticate(p["username"], "longenough1")["id"] == p["id"], "auth by name")
    check(accounts.authenticate(p["email"].upper(), "longenough1")["id"] == p["id"],
          "auth by email (any case)")
    raises(lambda: accounts.authenticate(p["username"], "wrong"), accounts.ParentError,
           "wrong password refused")
    raises(lambda: accounts.create("signup_l", "longenough1", "X", "a@b.co"),
           accounts.ParentError, "reserved name refused")
    pl = player()
    raises(lambda: accounts.create(pl["username"], "longenough1", "X", "q@b.co"),
           accounts.ParentError, "a player's name cannot be a parent's")
    raises(lambda: users.create_user(p["username"], "pass1234"), users.AuthError,
           "a parent's name cannot be a player's")
    raises(lambda: accounts.create("NewMum1", "short", "X", "x@y.co"), accounts.ParentError,
           "short parent password refused")
    raises(lambda: accounts.create("NewMum2", "longenough1", "X", p["email"]),
           accounts.ParentError, "duplicate email refused")
    sess = accounts.start_session(int(p["id"]))
    got = accounts.session_for(sess["token"])
    check(got and got["parent"]["id"] == p["id"] and got["csrf"] == sess["csrf"], "session")
    accounts.end_session(sess["token"])
    check(accounts.session_for(sess["token"]) is None, "session ended")
    # children: up to the limit, and the link private to this parent
    kids = [kid(p) for _ in range(config.FAMILY_MAX_CHILDREN)]
    raises(lambda: kid(p), children.ChildError, "a fifth child refused")
    other = parent()
    check(children.get(int(other["id"]), kids[0]["id"]) is None,
          "another parent cannot reach my child")
    check(children.get(int(p["id"]), kids[0]["username"])["id"] == kids[0]["id"],
          "child by username")
    check(children.directory.is_child(kids[0]["id"]), "directory knows the child")
    check(not children.directory.is_child(pl["id"]), "a player is not a child")
    from app.models import avatars
    raw = avatars.raw_avatar(int(kids[0]["id"]))
    check(raw["body_type"] == "female" and raw["colors"]["torso"] == "#c4281c", "look applied")
    privacy = users.privacy_of(users.get_by_id(int(kids[0]["id"])))
    check(privacy["wall"] == "friends" and privacy["online"] == "friends",
          "child privacy defaults")
    raises(lambda: kid(other, name="5551234567"), children.ChildError,
           "phone-number username refused")
    # pausing signs the child out and stops sign-in
    child = kids[1]
    users.start_session(int(child["id"]))
    children.set_paused(int(p["id"]), int(child["id"]), True)
    check(db.scalar("SELECT COUNT(*) FROM sessions WHERE user_id=?", (child["id"],)) == 0,
          "pause ends sessions")
    raises(lambda: users.authenticate(child["username"], "kidpass9"), users.AuthError,
           "paused child cannot sign in")
    children.set_paused(int(p["id"]), int(child["id"]), False)
    check(users.authenticate(child["username"], "kidpass9")["id"] == child["id"],
          "resumed child signs in")
    children.reset_password(int(p["id"]), int(child["id"]), "newpass77")
    check(users.authenticate(child["username"], "newpass77")["id"] == child["id"],
          "parent reset the child's password")
    # deleting the family deletes the children with it
    theirs = kid(other)
    gone = accounts.delete(int(other["id"]))
    check(gone == 1 and accounts.get(int(other["id"])) is None, "family deleted")
    check(users.get_by_id(int(theirs["id"])) is None, "their child's account went too")
    check(not children.directory.is_child(theirs["id"]), "directory forgot the child")


def test_social():
    from app.family import children, guard
    from app.models import users
    from app.social import comments, friends, messages
    p = parent()
    child = kid(p)
    cid = int(child["id"])
    stranger = player()
    pal = player()
    # messages: friends only by default, both ways, without saying why
    raises(lambda: messages.send(cid, stranger["username"], "", "hi"),
           messages.MessageError, "child cannot message a non-friend")
    try:
        messages.send(int(stranger["id"]), child["username"], "", "hi there")
        check(False, "stranger reached the child")
    except messages.MessageError as exc:
        check("child" not in str(exc).lower() and "parent" not in str(exc).lower(),
              "refusal does not give the child away: %s" % exc)
    befriend(cid, int(pal["id"]))
    check(messages.send(cid, pal["username"], "", "want to play sky sprint?") > 0,
          "child messages a friend")
    raises(lambda: messages.send(cid, pal["username"], "", "my number is 555 123 4567"),
           messages.MessageError, "child's phone number stopped")
    raises(lambda: messages.send(int(pal["id"]), child["username"], "", "add me on snap"),
           messages.MessageError, "invite to another app stopped on the way in")
    alerts = db.query("SELECT kind FROM family_alerts WHERE user_id=?", (cid,))
    kinds = {r["kind"] for r in alerts}
    check({"blocked_out", "blocked_in"} <= kinds, "parent told about both: %s" % kinds)
    mid = messages.send(int(pal["id"]), child["username"], "", "that was shit lol")
    body = db.scalar("SELECT body FROM messages WHERE id=?", (mid,))
    check("shit" not in body, "strong language blanked for the child")
    # friends: a new child chooses their own friends until the parent switches
    # approval on; then "approve" holds every new friendship for the parent
    fresh = children.get(int(p["id"]), child["username"])["controls"]
    check(fresh["friends"] == "open", "new friends: they choose, by default")
    check(fresh["weekday_minutes"] is None and fresh["weekend_minutes"] is None,
          "no daily limits, by default")
    check(fresh["quiet"] is False, "quiet hours off, by default")
    check(guard.check_join(cid, "sky_sprint") is None, "a new child can join at any hour")
    children.set_controls(int(p["id"]), cid, {"friends": "approve"})
    other = player()
    state = friends.request(cid, int(other["id"]))
    check(state == "awaiting_parent", "child's request waits for the parent")
    check(friends.relationship(cid, int(other["id"])) is None, "nothing sent yet")
    appr = db.query_one("SELECT id FROM family_approvals WHERE child_id=? AND other_id=?",
                        (cid, other["id"]))
    check(appr is not None, "approval queued")
    check(children.decide_approval(int(p["id"]), cid, int(appr["id"]), True) == "requested",
          "parent OK sends the request")
    check(friends.accept(int(other["id"]), cid) == "friends", "the other side accepts")
    check(friends.are_friends(cid, int(other["id"])), "now friends")
    asker = player()
    check(friends.request(int(asker["id"]), cid) == "pending_out", "someone asks the child")
    check(friends.accept(cid, int(asker["id"])) == "awaiting_parent", "child says yes: held")
    check(not friends.are_friends(cid, int(asker["id"])), "not friends before the OK")
    appr = db.query_one("SELECT id FROM family_approvals WHERE child_id=? AND other_id=?",
                        (cid, asker["id"]))
    check(children.decide_approval(int(p["id"]), cid, int(appr["id"]), True) == "friends",
          "parent OK completes it")
    check(friends.are_friends(cid, int(asker["id"])), "friends after the OK")
    rude = player()
    friends.request(int(rude["id"]), cid)
    friends.accept(cid, int(rude["id"]))
    appr = db.query_one("SELECT id FROM family_approvals WHERE child_id=? AND other_id=?",
                        (cid, rude["id"]))
    children.decide_approval(int(p["id"]), cid, int(appr["id"]), False)
    check(friends.relationship(cid, int(rude["id"])) is None, "declined request removed")
    children.set_controls(int(p["id"]), cid, {"friends": "off"})
    raises(lambda: friends.request(int(player()["id"]), cid), friends.FriendError,
           "friends off: requests refused")
    children.set_controls(int(p["id"]), cid, {"friends": "open"})
    newbie = player()
    friends.request(int(newbie["id"]), cid)
    check(friends.accept(cid, int(newbie["id"])) == "friends", "open: child decides")
    # profile comments: friends only, and Safe Chat
    raises(lambda: comments.add_to_profile(cid, int(stranger["id"]), "hi!"),
           comments.CommentError, "stranger cannot comment on the child's wall")
    check(comments.add_to_profile(cid, int(pal["id"]), "gg today!") > 0, "friend comments")
    raises(lambda: comments.add_to_profile(cid, int(pal["id"]), "where do you live?"),
           comments.CommentError, "risky comment stopped")
    raises(lambda: comments.add_to_profile(int(pal["id"]), cid, "my insta is mia_rocks"),
           comments.CommentError, "child's own risky comment stopped")
    # the guard costs nothing for everybody else
    check(guard.filter_message(int(stranger["id"]), dict(pal), "", "add me on snap")
          == ("", "add me on snap"), "adults are not filtered")


def test_privacy():
    from app.family import children
    from app.models import users
    from app.social import feed
    p = parent()
    child = kid(p, name="HiddenKid%d" % int(time.time() % 10000))
    cid = int(child["id"])
    users.set_privacy(cid, {"wall": "public", "online": "public", "friends_list": "public"})
    priv = users.privacy_of(users.get_by_id(cid))
    check(priv["wall"] == "friends" and priv["online"] == "friends"
          and priv["friends_list"] == "friends", "child cannot loosen past the rules")
    users.set_privacy(cid, {"wall": "private"})
    check(users.privacy_of(users.get_by_id(cid))["wall"] == "private",
          "child can tighten further")
    children.set_controls(int(p["id"]), cid, {"presence": "nobody"})
    check(users.privacy_of(users.get_by_id(cid))["online"] == "private",
          "parent's presence rule applies at once")
    users.update_profile(cid, "I love dragons! call me 555-123-4567", "Springfield, Ohio")
    row = users.get_by_id(cid)
    check("555" not in row["blurb"] and "dragons" in row["blurb"], "About Me scrubbed")
    check(row["location"] == "", "no location for a child")
    names = [u["username"] for u in users.recent(50)]
    check(child["username"] not in names, "child not in the newest arrivals")
    check(child["username"] not in [u["username"] for u in users.search("hiddenkid")],
          "child not found by a partial search")
    check(child["username"] in [u["username"] for u in users.search(child["username"])],
          "child found by their exact username")
    check(child["username"] not in [u["username"] for u in users.suggest("hiddenk")],
          "child not suggested by a partial name")
    check(child["username"] in [u["username"] for u in users.search("hiddenkid", 40,
                                                                    include_children=True)],
          "admin search sees the child")
    pal = player()
    befriend(cid, int(pal["id"]))
    texts = " ".join(e["text"] for e in feed.recent_activity(40))
    check(child["username"] not in texts, "a child's friendships are not news")
    public = users.public(users.get_by_id(cid))
    check(not any(k in public for k in ("parent", "family", "child")), "public() is clean")


def test_play():
    from app.family import activity, children, guard
    p = parent()
    child = kid(p, controls={"weekday_minutes": 30, "weekend_minutes": 30, "quiet": False,
                             "worlds_blocked": ["last_light"]})
    cid = int(child["id"])
    check(guard.check_join(cid, "last_light") is not None, "switched-off world refused")
    check(guard.check_join(cid, "sky_sprint") is None, "allowed world joins")
    check(guard.ticket_flags(cid) == {"chat": "safe"}, "ticket carries Safe Chat")
    check(guard.ticket_flags(int(player()["id"])) is None, "players carry nothing")
    beat = {"instances": [{"id": 1, "players": [{"user_id": cid, "bot": False}]}]}
    tr = activity.tracker
    tr.seen.pop(cid, None)
    t0 = time.time()
    tr.on_heartbeat("sky_sprint", beat)
    tr.seen[cid] = ("sky_sprint", time.time() - 8)
    tr.on_heartbeat("sky_sprint", beat)
    check(7 <= tr.seconds_today(children.directory.get(cid)) <= 11, "seconds metered")
    # spend the rest of the day's half hour and the next beat kicks
    info = children.directory.get(cid)
    local = activity._local(info, time.time())
    key = (cid, local.strftime("%Y-%m-%d"), local.hour, "sky_sprint")
    tr.pending[key] = tr.pending.get(key, 0) + 30 * 60
    tr.seen[cid] = ("sky_sprint", time.time() - 2)
    reply = tr.on_heartbeat("sky_sprint", beat)
    check(reply and reply["kick"] and reply["kick"][0]["uid"] == cid, "limit kicks")
    check("play time" in reply["kick"][0]["reason"], "kid-friendly reason")
    check(guard.check_join(cid, "sky_sprint") is not None, "no new rounds once used up")
    tr.flush()
    stored = db.scalar("SELECT SUM(seconds) FROM family_playtime WHERE user_id=?", (cid,))
    check(stored >= 30 * 60, "flushed to the database")
    check(db.scalar("SELECT COUNT(*) FROM family_alerts WHERE user_id=? AND"
                    " kind='limit_reached'", (cid,)) == 1, "parent told once")
    check(db.scalar("SELECT COUNT(*) FROM family_play_log WHERE user_id=?", (cid,)) >= 1,
          "session logged")
    # warnings before the limit
    kid2 = kid(p, controls={"weekday_minutes": 30, "weekend_minutes": 30, "quiet": False})
    k2 = int(kid2["id"])
    info2 = children.directory.get(k2)
    local = activity._local(info2, time.time())
    tr.pending[(k2, local.strftime("%Y-%m-%d"), local.hour, "sky_sprint")] = 26 * 60
    beat2 = {"instances": [{"id": 1, "players": [{"user_id": k2, "bot": False}]}]}
    reply = tr.on_heartbeat("sky_sprint", beat2)
    check(reply and reply["notice"] and "5 minutes" in reply["notice"][0]["text"],
          "five-minute warning")
    check(not (tr.on_heartbeat("sky_sprint", beat2) or {}).get("notice"),
          "warning given once")
    # quiet hours straddling now
    kid3 = kid(p)
    k3 = int(kid3["id"])
    now_local = activity._local(children.directory.get(k3), time.time())
    start = (now_local.hour - 1) % 24
    end = (now_local.hour + 1) % 24
    children.set_controls(int(p["id"]), k3, {"quiet": True,
                                              "quiet_start": "%02d:00" % start,
                                              "quiet_end": "%02d:00" % end})
    check("quiet" in (guard.check_join(k3, "sky_sprint") or ""), "quiet hours refuse")
    banner = guard.banner({"id": k3})
    check(banner and banner["quiet_now"], "the child's strip says quiet time")
    children.set_controls(int(p["id"]), k3, {"weekday_minutes": 0, "weekend_minutes": 0,
                                              "quiet": False})
    check("No games" in (guard.check_join(k3, "sky_sprint") or ""), "a zero-minute day")


def test_money():
    from app.family import children, guard
    p = parent()
    child = kid(p, year=time.gmtime().tm_year - 9)
    cid = int(child["id"])
    check(guard.check_crates(cid) is not None, "crates off by default under 13")
    check(guard.check_spend(cid, "crate_classic") is not None, "buying a crate is a crate")
    check(guard.check_spend(cid, "hat_red_cap") is None, "a hat is fine")
    children.set_controls(int(p["id"]), cid, {"spending": False})
    check(guard.check_spend(cid, "hat_red_cap") is not None, "spending switched off")
    teen = kid(p, year=time.gmtime().tm_year - 14)
    check(guard.check_crates(int(teen["id"])) is None, "crates on by default for 13+")


def test_bots():
    from app.bots import social
    p = parent()
    child = kid(p)
    cid = int(child["id"])
    bot = make_bot()
    bid = int(bot["id"])
    check(social.request_friend(bid, cid) == "blocked", "bot cannot friend a child")
    check(social.dm(bid, child["username"], "hey") is None, "bot cannot DM a child")
    check(social.comment(bid, cid, "nice profile") is None, "bot cannot comment")
    from app.models import users
    check(not social.wall_open_to(users.get_by_id(cid), bid), "child's wall closed to bots")
    from app.social import friends, messages
    raises(lambda: friends.request(cid, bid), friends.FriendError,
           "child cannot friend a bot")
    raises(lambda: messages.send(cid, bot["username"], "", "hi"), messages.MessageError,
           "child cannot DM a bot")


def test_game():
    """Safe Chat in a game instance, with a stand-in host and sockets."""
    from app.game.instance import GameInstance, Player

    class Host:
        def __init__(self):
            self.reports = []

        def queue_report(self, report):
            self.reports.append(report)

    class Sock:
        def __init__(self):
            self.sent = []

        def send_json(self, payload):
            self.sent.append(payload)

    inst = GameInstance.__new__(GameInstance)
    inst.host = Host()
    inst.world_id = "sky_sprint"
    inst.players = {}
    inst.chat_log = []
    inst.bots = None
    import threading
    inst.lock = threading.RLock()

    def seat(pid, uid, name, family=None):
        p = Player(pid, uid, name, {}, Sock())
        p.family = family
        p.team = "red"
        inst.players[pid] = p
        return p

    adult = seat(1, 101, "Adult")
    child = seat(2, 102, "Kiddo", {"chat": "safe"})
    muted = seat(3, 103, "Quiet", {"chat": "off"})
    inst.handle_chat(adult, {"m": "add me on snap: creep99"})
    check(any(m.get("m") == "add me on snap: creep99" for m in adult.ws.sent),
          "adults see adults")
    check(not any(m.get("from") == "Adult" for m in child.ws.sent), "child never sees it")
    check(not any(m.get("from") == "Adult" for m in muted.ws.sent), "chat-off child neither")
    check(any(r["event"] == "heard" for r in inst.host.reports), "reported for the parent")
    inst.handle_chat(adult, {"m": "that was shit lol"})
    seen = [m["m"] for m in child.ws.sent if m.get("from") == "Adult"]
    check(seen and "shit" not in seen[-1], "language blanked for the child")
    before = len(adult.ws.sent)
    inst.handle_chat(child, {"m": "my number is 555 123 4567"})
    check(len(adult.ws.sent) == before, "child's phone number never broadcast")
    check(any("wasn't sent" in m.get("m", "") for m in child.ws.sent), "child told kindly")
    inst.handle_chat(child, {"m": "gg everyone"})
    check(any(m.get("m") == "gg everyone" for m in adult.ws.sent), "child's gg goes out")
    inst.handle_chat(muted, {"m": "hello"})
    check(any("switched off" in m.get("m", "") for m in muted.ws.sent), "chat off says so")
    hist = inst.chat_history_for(child)
    check(all("snap" not in e.get("m", "") for e in hist), "history filtered for the child")
    check(any("snap" in e.get("m", "") for e in inst.chat_history_for(adult)),
          "history unchanged for adults")
    check("family" not in adult.public() and "family" not in child.public(),
          "nobody is told who is a child")


def test_insights():
    from app.family import children, insights
    from app.social import messages
    p = parent()
    child = kid(p)
    cid = int(child["id"])
    pal = player()
    befriend(cid, int(pal["id"]))
    messages.send(cid, pal["username"], "", "see you in prop panic")
    messages.send(int(pal["id"]), child["username"], "", "ok!")
    db.execute("INSERT INTO family_playtime(user_id, day, hour, world_id, seconds)"
               " VALUES(?,?,?,?,?)", (cid, time.strftime("%Y-%m-%d"), 16, "prop_panic", 1500))
    report = insights.child_report(children.get(int(p["id"]), cid))
    for key in ("status", "play", "sessions", "signins", "social", "messages", "wall",
                "alerts", "achievements", "controls"):
        check(key in report, "report has %s" % key)
    check(len(report["play"]["chart"]) == 14, "fourteen days charted")
    check(report["social"]["count"] == 1, "one friend")
    check(report["messages"]["threads"][0]["total"] == 2, "conversation counted")
    tr = insights.transcript(children.get(int(p["id"]), cid), pal["username"])
    check(len(tr["rows"]) == 2 and tr["rows"][0]["mine"], "transcript in order")
    over = insights.family_overview(p, children.list_for(int(p["id"])))
    check(over and over[0]["username"] == child["username"], "hub overview")


def test_evidence():
    """What the landing page says about another platform: every quote word
    for word with who said it, where and when; every story dated, sourced
    and from the year the page says it is."""
    import datetime
    from app.family import evidence

    def day(iso):
        y, m, *d = (int(p) for p in iso.split("-"))
        return datetime.date(y, m, d[0] if d else 1)

    def each(rows, ok, label):
        failing = []
        for row in rows:
            try:
                good = ok(row)
            except Exception:
                good = False
            if not good:
                failing.append(row.get("headline") or row.get("id") or row.get("tool")
                               or row.get("who"))
        check(not failing, label + (": %s" % failing if failing else ""))

    data = evidence.for_landing()
    checked = datetime.date.fromisoformat(data["checked"])
    stories, quotes = evidence.STORIES, evidence.QUOTES
    check(len(stories) >= 5 and len(quotes) == 2, "the wall has its stories and quotes")
    each(stories, lambda s: day(s["date"]).year == evidence.YEAR,
         "every story is from %d" % evidence.YEAR)
    each(stories, lambda s: day(s["date"]) <= checked, "no story dated after the last check")
    each(stories, lambda s: s["kind"] in evidence.KINDS, "every story's stamp is a known kind")
    each(stories, lambda s: s["url"].startswith("https://") and all(
        s[k].strip() for k in ("outlet", "where", "headline")),
        "every story has its link, outlet, place and headline")
    check(len({s["url"] for s in stories}) == len(stories), "no story on the wall twice")
    each(quotes, lambda q: q["url"].startswith("https://") and day(q["date"]) <= checked and all(
        q[k].strip() for k in ("cue", "who", "role", "outlet", "context")),
        "every quote says who, where and when")
    each(quotes, lambda q: q["mark"] and q["mark"] in q["text"],
         "the underlined words are in the quote, word for word")
    each(list(data["quotes"].values()), lambda q: q["before"] + q["marked"] + q["after"] == q["text"],
         "each quote reads whole around its underline")
    dates = [s["date"] for s in data["stories"]]
    check(dates == sorted(dates), "the wall runs oldest first")
    check(data["lawsuits"] > 0 and data["cases"] > 0
          and data["lawsuits"] + data["cases"] == len(stories), "the tally adds up")
    check("disputes" in evidence.FAIRNESS and "presumed innocent" in evidence.FAIRNESS,
          "the fairness note gives both sides")
    # the verdict and the safety tools struck out under it
    verdict, tools = evidence.VERDICT, evidence.TOOLS
    each([verdict], lambda q: q["url"].startswith("https://") and day(q["date"]) <= checked
         and q["mark"] in q["text"] and all(q[k].strip() for k in ("who", "role", "context", "outlet")),
         "the verdict says who, where and when, and its underline is in it word for word")
    v = data["verdict"]
    check(v["marked"] and v["before"] + v["marked"] + v["after"] == v["text"],
          "the verdict reads whole around its underline")
    check(len(tools) >= 3, "the missing safety tools are there")
    each(tools, lambda t: t["url"].startswith("https://") and day(t["date"]) <= checked
         and all(t[k].strip() for k in ("tool", "stamp", "quote", "by", "outlet"))
         and t["quote"] == t["quote"].strip() and isinstance(t["cut"], bool),
         "every missing tool has its stamp, its quote and its source")
    with open(os.path.join(BASE, "templates", "family", "partials", "icons.html"), encoding="utf-8") as f:
        icons = f.read()
    each(tools, lambda t: 'id="i-%s"' % t["icon"] in icons, "every missing tool's icon exists")
    check(len({t["tool"] for t in tools}) == len(tools), "no tool struck out twice")


def test_pages():
    """The family routes through the real dispatcher (no sockets)."""
    from app import webapp
    from app.http.router import Request
    from app.family import accounts

    def call(method, path, body=b"", headers=None, cookies=""):
        hdrs = {"host": "localhost", "user-agent": "tests"}
        if cookies:
            hdrs["cookie"] = cookies
        hdrs.update(headers or {})
        path_only, _, query = path.partition("?")
        req = Request(method, path_only, query, hdrs, body, "127.0.0.1")
        return webapp.dispatch(req)

    resp = call("GET", "/parent_signup_l?utm_source=facebook&utm_campaign=fall")
    check(resp.status == 200 and b"parent-signup?utm_source=facebook" in resp.body,
          "landing page carries the campaign on to sign-up")
    import html
    from app.family import evidence
    page = resp.body.decode("utf-8")
    check("{{" not in page and "{%" not in page, "the landing page renders whole")
    check(all(html.escape(row["url"]) in page
              for row in evidence.STORIES + evidence.QUOTES + [evidence.VERDICT] + evidence.TOOLS),
          "the landing page links the source of every claim")
    check(html.escape(evidence.VERDICT["mark"]) in page
          and all(html.escape(t["quote"]) in page and html.escape(t["stamp"]) in page
                  for t in evidence.TOOLS),
          "the landing page shows the verdict and every missing tool, quoted")
    check(html.escape(evidence.FAIRNESS) in page, "the landing page carries the fairness note")
    check(("This year alone." if time.gmtime().tm_year == evidence.YEAR
           else "In %d alone." % evidence.YEAR) in page, "the wall says which year it speaks for")
    out_there = page.split('id="why"', 1)[1].split('id="safety"', 1)[0]
    check("Roblox" in out_there and "Roblox" not in page.replace(out_there, ""),
          "the other platform is named in its own chapter only")
    resp = call("GET", "/parent-signup")
    check(resp.status == 200 and b"guardian" in resp.body, "sign-up page")
    form = ("display_name=Alex&email=alex%40example.com&username=AlexFamily&password="
            "supersecret1&guardian=1&timezone=Europe%2FLondon&tz_offset=0&utm_source=facebook")
    resp = call("POST", "/parent-signup", form.encode(),
                {"content-type": "application/x-www-form-urlencoded"})
    check(resp.status == 303 and resp.headers["Location"] == "/parent_AlexFamily/setup?welcome=1",
          "sign-up lands on the set-up")
    cookie = [c for c in resp.cookies if c.startswith(config.FAMILY_COOKIE)][0].split(";")[0]
    check(accounts.get_by_username("AlexFamily")["source"].find("facebook") > 0,
          "campaign stored")
    resp = call("GET", "/parent_AlexFamily/setup?welcome=1", cookies=cookie)
    check(resp.status == 200 and b"you'll want your child" in resp.body.lower().replace(b"&rsquo;", b"'"),
          "set-up asks for the child")
    resp = call("GET", "/parent_AlexFamily", cookies=cookie)
    check(resp.status == 200, "the parent's page")
    resp = call("GET", "/parent_SomebodyElse")
    check(resp.status == 303 and resp.headers["Location"].startswith("/parent-signin"),
          "signed out: to the sign-in, whoever it was")
    resp = call("GET", "/parent_SomebodyElse", cookies=cookie)
    check(resp.status == 303 and resp.headers["Location"] == "/parent_AlexFamily",
          "another family's page: back to your own")
    fam = accounts.session_for(cookie.split("=", 1)[1])
    import json
    payload = json.dumps({"first_name": "Robin", "birth_year": time.gmtime().tm_year - 8,
                          "username": "RobinRocket7", "password": "robinpass",
                          "look": {"body_type": "male", "colors": {"torso": "#c4281c"}},
                          "controls": {"weekday_minutes": 45}}).encode()
    resp = call("POST", "/api/family/children", payload,
                {"content-type": "application/json"}, cookies=cookie)
    check(resp.status == 403, "API refuses without the parent's CSRF token")
    resp = call("POST", "/api/family/children", payload,
                {"content-type": "application/json", "x-csrf-token": fam["csrf"]},
                cookies=cookie)
    data = json.loads(resp.body)
    check(resp.status == 200 and data.get("ok"), "child created over the API: %s" % data)
    resp = call("GET", "/parent_AlexFamily/child/RobinRocket7", cookies=cookie)
    check(resp.status == 200 and b"RobinRocket7" in resp.body, "the child's dashboard")
    resp = call("GET", "/profile/RobinRocket7")
    body = resp.body.decode("utf-8", "replace")
    check(resp.status == 200 and "AlexFamily" not in body and "Alex" not in body.split("<title>")[0]
          and "family" not in body.lower().split("for parents")[0].split("parent_signup_l")[0]
          .replace("family-", ""),
          "the child's public profile says nothing of the family")
    check("AlexFamily" not in body, "parent never named on the child's profile")
    resp = call("GET", "/parent_AlexFamily/child/RobinRocket7")
    check(resp.status == 303, "dashboard needs the parent")


def test_reset():
    """A forgotten parent password: /parent-reset emails a one-use link
    (app/family/mailer.py; the outbox when no mail server is set up) that
    sets a new password and signs the account out everywhere else -- and the
    page answers the same whether or not the account exists."""
    import email
    import glob
    import logging
    import smtplib
    from app import webapp
    from app.http.router import Request
    from app.family import accounts, mailer

    def call(method, path, body=b"", headers=None, cookies="", host="localhost:8972"):
        hdrs = {"host": host, "user-agent": "tests"}
        if cookies:
            hdrs["cookie"] = cookies
        hdrs.update(headers or {})
        if body:
            hdrs.setdefault("content-type", "application/x-www-form-urlencoded")
        path_only, _, query = path.partition("?")
        req = Request(method, path_only, query, hdrs, body, "127.0.0.1")
        return webapp.dispatch(req)

    def outbox():
        return sorted(glob.glob(str(mailer.outbox() / "*.eml")))

    def link_in(raw):
        text = email.message_from_bytes(raw).get_payload(decode=True).decode("utf-8")
        match = re.search(r"(\S*)/parent-reset/([A-Za-z0-9_\-]+)", text)
        return (match.group(1), match.group(2)) if match else ("", "")

    def fresh_limits():
        db.execute("DELETE FROM rate_limits WHERE bucket LIKE 'family.reset%'")

    quiet = logging.getLogger("app.family.mailer")
    level = quiet.level
    quiet.setLevel(logging.ERROR)
    saved_env = {k: os.environ.get(k) for k in ("BLOCKHAVEN_SMTP_HOST", "BLOCKHAVEN_PUBLIC_URL")}
    for key in saved_env:
        os.environ.pop(key, None)
    real_smtp = smtplib.SMTP
    try:
        fresh_limits()
        p = parent("Forgetful")
        resp = call("GET", "/parent-reset")
        page = resp.body.decode("utf-8")
        check(resp.status == 200 and "Forgot your password?" in page and 'action="/parent-reset"' in page
              and "{{" not in page, "the reset page asks which account")
        check("can&rsquo;t send email yet" in page,
              "with no mail server the page says the link stays on the server, not 'check your email'")
        before = len(outbox())
        unknown = call("POST", "/parent-reset", b"login=nobody_at_all")
        check(unknown.status == 200 and len(outbox()) == before,
              "an unknown name gets no email")
        known = call("POST", "/parent-reset", ("login=%s" % p["email"].upper()).encode())
        files = outbox()
        check(known.status == 200 and len(files) == before + 1, "a family account's email gets one")

        def headline(resp):
            match = re.search(r'<h1 id="si-title">(.*?)</h1>', resp.body.decode("utf-8"))
            return match.group(1) if match else ""
        check(headline(unknown) == headline(known) and headline(known),
              "the answer is the same whether or not the account exists")
        raw = open(files[-1], "rb").read()
        base, token = link_in(raw)
        check(token and base == "http://localhost:8972",
              "the outbox copy links back to where it was asked from")
        check(b"To: %s" % p["email"].encode() in raw and b"Reset your" in raw,
              "it is addressed to the parent")
        check(db.scalar("SELECT COUNT(*) FROM family_resets WHERE token_hash=?", (token,)) == 0
              and db.scalar("SELECT COUNT(*) FROM family_resets WHERE parent_id=?", (p["id"],)) == 1,
              "only a hash of the link's token is stored")

        resp = call("GET", "/parent-reset/" + token)
        page = resp.body.decode("utf-8")
        check(resp.status == 200 and "Choose a new password" in page and p["username"] in page,
              "the emailed link asks for a new password")
        check(resp.headers.get("Referrer-Policy") == "no-referrer"
              and "no-store" in resp.headers.get("Cache-Control", ""),
              "the link's page is never cached and never sends its address on")
        other = accounts.start_session(int(p["id"]))
        resp = call("POST", "/parent-reset/" + token, b"password=short&confirm=short")
        check(resp.status == 400 and b"at least" in resp.body, "a short password is refused")
        same = ("password=%s&confirm=%s" % (p["username"], p["username"])).encode()
        resp = call("POST", "/parent-reset/" + token, same)
        check(resp.status == 400 and b"username" in resp.body, "the username is refused as a password")
        resp = call("POST", "/parent-reset/" + token, b"password=brandnewpass1&confirm=brandnewpass2")
        check(resp.status == 400 and b"match" in resp.body, "two different passwords are refused")
        check(accounts.reset_for(token) is not None, "and none of that spends the link")
        resp = call("POST", "/parent-reset/" + token, b"password=brandnewpass1&confirm=brandnewpass1")
        check(resp.status == 303 and resp.headers["Location"].startswith("/parent_%s?msg=" % p["username"]),
              "a good password lands on the family's page")
        cookie = [c for c in resp.cookies if c.startswith(config.FAMILY_COOKIE + "=")]
        check(bool(cookie), "signed in on this browser")
        check(accounts.try_authenticate(p["username"], "brandnewpass1") is not None
              and accounts.try_authenticate(p["username"], "longenough1") is None,
              "the new password works and the old one doesn't")
        check(accounts.session_for(other["token"]) is None, "every other session is signed out")
        if cookie:
            mine = cookie[0].split(";")[0]
            resp = call("GET", "/parent_%s" % p["username"], cookies=mine)
            check(resp.status == 200, "the new session opens the family's page")
        resp = call("GET", "/parent-reset/" + token)
        check(resp.status == 200 and b"has expired" in resp.body, "a link works once")
        resp = call("POST", "/parent-reset/" + token, b"password=another1pass&confirm=another1pass")
        check(b"has expired" in resp.body and accounts.try_authenticate(p["username"], "brandnewpass1"),
              "and a spent link changes nothing")

        # a newer link, a changed password or a changed email retires a link
        first = accounts.start_reset(p)
        second = accounts.start_reset(p)
        check(accounts.reset_for(first) is None and accounts.reset_for(second) is not None,
              "asking again retires the last link")
        accounts.change_password(int(p["id"]), "brandnewpass1", "brandnewpass2")
        check(accounts.reset_for(second) is None, "changing the password retires it")
        third = accounts.start_reset(p)
        accounts.update_profile(int(p["id"]), "Sam", "new-%s" % p["email"], "", "")
        check(accounts.reset_for(third) is None, "changing the email retires it")
        fourth = accounts.start_reset(accounts.get(int(p["id"])))
        db.execute("UPDATE family_resets SET expires_at=? WHERE parent_id=?",
                   (int(time.time()) - 1, p["id"]))
        check(accounts.reset_for(fourth) is None, "a link lasts an hour")
        check(accounts.reset_for("x" * 200) is None and accounts.reset_for("") is None,
              "nonsense is not a link")
        off = parent("Switched")
        db.execute("UPDATE family_parents SET is_disabled=1 WHERE id=?", (off["id"],))
        check(accounts.reset_target(off["username"]) is None, "a switched-off account gets no link")

        # a few links an hour per account, however it is named
        fresh_limits()
        q = parent("Flood")
        before = len(outbox())
        for login in (q["username"], q["email"], q["username"], q["email"], q["username"]):
            call("POST", "/parent-reset", ("login=%s" % login).encode())
        check(len(outbox()) == before + 3, "an account gets at most three links an hour")
        fresh_limits()
        for _ in range(11):
            last = call("POST", "/parent-reset", b"login=someone_else")
        check(last.status == 429, "and one connection can only ask so often")
        fresh_limits()
        resp = call("POST", "/parent-reset", b"login=")
        check(resp.status == 400, "an empty request is turned back")

        # with a mail server: a real email, linking to the site's own address
        class FakeSMTP:
            sent = []
            fail = False

            def __init__(self, host, port, timeout=None):
                self.where = (host, port)

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def starttls(self, context=None):
                self.tls = True

            def login(self, user, password):
                self.user = user

            def send_message(self, msg):
                if FakeSMTP.fail:
                    raise smtplib.SMTPException("refused")
                FakeSMTP.sent.append((self.where, msg))

        smtplib.SMTP = FakeSMTP
        os.environ["BLOCKHAVEN_SMTP_HOST"] = "mail.example.com"
        check(not mailer.ready(), "a mail server alone is not enough: links need the site's address")
        os.environ["BLOCKHAVEN_PUBLIC_URL"] = "https://noogblock.example/"
        check(mailer.ready() and mailer.public_url() == "https://noogblock.example",
              "with the site's address, email is on")
        fresh_limits()
        r = parent("Mailed")
        resp = call("GET", "/parent-reset")
        check("can&rsquo;t send email yet" not in resp.body.decode("utf-8"), "and the warning goes")
        before = len(outbox())
        resp = call("POST", "/parent-reset", ("login=%s" % r["username"]).encode(), host="evil.example")
        mailer.flush()
        check(b"Check your email" in resp.body, "the page says to check your email")
        check(len(FakeSMTP.sent) == 1 and FakeSMTP.sent[0][0] == ("mail.example.com", 587)
              and FakeSMTP.sent[0][1]["To"] == r["email"], "the message goes to the mail server")
        if FakeSMTP.sent:
            body = FakeSMTP.sent[0][1].get_content()
            check("https://noogblock.example/parent-reset/" in body and "evil.example" not in body,
                  "its link is the site's own address, never the request's Host header")
        check(len(outbox()) == before, "nothing kept in the outbox")
        FakeSMTP.fail = True
        db.execute("DELETE FROM rate_limits WHERE bucket LIKE 'family.reset%'")
        call("POST", "/parent-reset", ("login=%s" % r["username"]).encode())
        mailer.flush()
        check(len(outbox()) == before + 1, "a message the mail server refuses is kept in the outbox")
    finally:
        smtplib.SMTP = real_smtp
        for key, value in saved_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        quiet.setLevel(level)
        fresh_limits()


def test_modern():
    """The modern interface on the family pages: the "M" button's skin, the
    landing page's modern telling (/parent_signup_l_m) held to the same
    rules of evidence as the classic one, and the device's choice carried
    through the funnel."""
    from app import webapp
    from app.http.router import Request
    import html
    from app.family import evidence

    def call(method, path, body=b"", headers=None, cookies=""):
        hdrs = {"host": "localhost", "user-agent": "tests"}
        if cookies:
            hdrs["cookie"] = cookies
        hdrs.update(headers or {})
        path_only, _, query = path.partition("?")
        req = Request(method, path_only, query, hdrs, body, "127.0.0.1")
        return webapp.dispatch(req)

    def root(page):
        match = re.search(r"<html[^>]*>", page)
        return match.group(0) if match else ""

    resp = call("GET", "/parent_signup_l?utm_source=facebook")
    page = resp.body.decode("utf-8")
    check(resp.status == 200 and 'data-ui="classic"' in root(page) and 'class="lp-hero"' in page,
          "the landing page is classic unless the device chose modern")
    check('data-ui-href-modern="/parent_signup_l_m?utm_source=facebook"' in root(page)
          and "data-ui-toggle" in page, "the classic landing page offers the M button, campaign kept")

    resp = call("GET", "/parent_signup_l_m?utm_source=facebook&utm_campaign=fall")
    page = resp.body.decode("utf-8")
    check(resp.status == 200 and 'data-ui="modern"' in root(page) and 'data-theme="dark"' in root(page),
          "/parent_signup_l_m opens in the modern interface")
    check(any(c.startswith("bh_ui=modern") for c in resp.cookies),
          "/parent_signup_l_m remembers the modern interface on the device")
    check("{{" not in page and "{%" not in page, "the modern landing page renders whole")
    check("parent-signup?utm_source=facebook&amp;utm_campaign=fall" in page
          or "parent-signup?utm_source=facebook&utm_campaign=fall" in page,
          "the modern landing page carries the campaign on to sign-up")
    check('data-ui-href-classic="/parent_signup_l?utm_source=facebook&amp;utm_campaign=fall"' in root(page),
          "its M button goes back to the classic page, campaign kept")
    check("/static/css/site.css" not in page and "/static/css/modern/landing.css" in page,
          "the modern landing page carries only the modern sheets")
    check(all(html.escape(row["url"]) in page
              for row in evidence.STORIES + evidence.QUOTES + [evidence.VERDICT] + evidence.TOOLS),
          "the modern landing page links the source of every claim")
    check(html.escape(evidence.VERDICT["mark"]) in page
          and all(html.escape(t["quote"]) in page and html.escape(t["stamp"]) in page
                  for t in evidence.TOOLS),
          "the modern landing page shows the verdict and every missing tool, quoted")
    check(html.escape(evidence.FAIRNESS) in page, "the modern landing page carries the fairness note")
    check(("This year alone." if time.gmtime().tm_year == evidence.YEAR
           else "In %d alone." % evidence.YEAR) in page,
          "the modern wall says which year it speaks for")
    if 'id="why"' in page and 'id="safety"' in page:
        out_there = page.split('id="why"', 1)[1].split('id="safety"', 1)[0]
        check("Roblox" in out_there and "Roblox" not in page.replace(out_there, ""),
              "the modern page names the other platform in its own chapter only")
    else:
        check(False, "the modern landing page has its #why and #safety chapters")
    check('action="/parent-signup"' in page and 'data-cta-form="final"' in page
          and 'name="utm_source"' in page, "the modern page's last form signs up, campaign kept")
    check('data-haven-style="modern"' in page, "the modern page's islands are the modern island")

    resp = call("GET", "/parent_signup_l", cookies="bh_ui=modern")
    page = resp.body.decode("utf-8")
    check(resp.status == 200 and 'data-ui="modern"' in root(page) and "/static/css/modern/landing.css" in page,
          "a device that chose modern gets the modern landing page at the classic address")
    resp = call("GET", "/parent_signup_l", cookies="bh_ui=classic")
    check('data-ui="classic"' in root(resp.body.decode("utf-8")), "and classic when it chose classic")
    resp = call("GET", "/parent-signup", cookies="bh_ui=modern")
    page = resp.body.decode("utf-8")
    check('data-ui="modern"' in root(page) and 'data-theme="dark"' in root(page)
          and "/static/css/modern/family.css" in page, "sign-up follows the device into modern")
    resp = call("GET", "/parent-signup")
    check('data-ui="classic"' in root(resp.body.decode("utf-8"))
          and 'data-theme="light"' in root(resp.body.decode("utf-8")),
          "sign-up stays classic and light by default")
    resp = call("GET", "/parent_signup_l_mx")
    check(resp.status == 303 and resp.headers["Location"].startswith("/parent-signin"),
          "the modern landing's route does not swallow a parent's page")

    # One browser reads one way: a signed-in player's own choice, which wins
    # on the kids' pages, is stamped onto the device cookie the family pages
    # (and every page once signed out) read.
    from app.models import users
    kid_player = player("Chooser")
    session = "%s=%s" % (config.SESSION_COOKIE, users.start_session(int(kid_player["id"]))["token"])

    def stamped(resp):
        return [c.split(";")[0] for c in resp.cookies if c.startswith("bh_ui=")]

    users.set_ui(int(kid_player["id"]), "modern")
    resp = call("GET", "/help", cookies=session + "; bh_ui=classic")
    restamp = stamped(resp)
    check('data-ui="modern"' in root(resp.body.decode("utf-8")) and restamp == ["bh_ui=modern"],
          "the account's choice re-stamps a stale device cookie")
    resp = call("GET", "/parent-signin", cookies="; ".join([session] + restamp))
    check('data-ui="modern"' in root(resp.body.decode("utf-8")),
          "so the family pages on that browser agree with the kids' pages")
    resp = call("GET", "/help", cookies=session)
    check(stamped(resp) == ["bh_ui=modern"], "a browser with no cookie yet takes the account's choice")
    resp = call("GET", "/help", cookies=session + "; bh_ui=modern")
    check(stamped(resp) == [], "a cookie that already agrees is left alone")
    users.set_ui(int(kid_player["id"]), "classic")
    resp = call("GET", "/help", cookies=session + "; bh_ui=modern")
    check('data-ui="classic"' in root(resp.body.decode("utf-8")) and stamped(resp) == ["bh_ui=classic"],
          "and back to classic the same way")
    users.set_ui(int(kid_player["id"]), "")
    resp = call("GET", "/help", cookies=session + "; bh_ui=modern")
    check('data-ui="modern"' in root(resp.body.decode("utf-8")) and stamped(resp) == [],
          "an account that never chose leaves the device's own choice alone")


def test_community():
    """The landing pages' live numbers (app/family/community.py): counted
    from the site, the bot population in or out by config.FAMILY_COMMUNITY_BOTS,
    a test account never, a zero left out, and drawn on both tellings of the
    landing page."""
    from app import webapp
    from app.http.router import Request
    from app.family import community

    def call(path, cookies=""):
        hdrs = {"host": "localhost", "user-agent": "tests"}
        if cookies:
            hdrs["cookie"] = cookies
        path_only, _, query = path.partition("?")
        return webapp.dispatch(Request("GET", path_only, query, hdrs, b"", "127.0.0.1"))

    from app import config
    with_bots, people = community._snapshot(True), community._snapshot(False)
    real = player("Real")
    db.execute("UPDATE users SET last_seen=? WHERE id=?", (int(time.time()), real["id"]))
    bot = make_bot()
    db.execute("INSERT INTO game_stats(user_id,world_id,kills,deaths,wins,rounds,playtime,score,zkills)"
               " VALUES(?,?,0,0,0,7,0,0,0)", (bot["id"], "last_light"))
    from app.models import users
    users.create_user("test_zzqq%d" % _n[0], "pass1234")   # a test tool's throwaway never counts
    with_bots2, people2 = community._snapshot(True), community._snapshot(False)
    check(with_bots2["noogers"] == with_bots["noogers"] + 2 and with_bots2["rounds"] == with_bots["rounds"] + 7,
          "community: with bots counted, the player and the bot count and so do the bot's rounds"
          " (%d -> %d)" % (with_bots["noogers"], with_bots2["noogers"]))
    check(people2["noogers"] == people["noogers"] + 1 and people2["rounds"] == people["rounds"],
          "community: with BLOCKHAVEN_COMMUNITY_BOTS off, only the player counts (%d -> %d)"
          % (people["noogers"], people2["noogers"]))
    check(with_bots2["bots_counted"] and not people2["bots_counted"],
          "community: the snapshot says which way it was counted")
    saved = config.FAMILY_COMMUNITY_BOTS
    try:
        config.FAMILY_COMMUNITY_BOTS = True
        check(community.counts_bots() and community.snapshot()["bots_counted"],
              "community: the setting picks the count (bots in)")
        config.FAMILY_COMMUNITY_BOTS = False
        check(not community.counts_bots() and not community.snapshot()["bots_counted"],
              "community: the setting picks the count (people only)")
    finally:
        config.FAMILY_COMMUNITY_BOTS = saved
    after = people2
    check(after["online"] >= 1, "community: a player seen just now is online")
    par = parent("Commun")
    kid(par)
    after2 = community._snapshot(False)
    check(after2["families"] == after["families"] + 1 and after2["kids"] == after["kids"] + 1,
          "community: families and kids with a dashboard are counted")
    # the maps meter: every map of every open world, one by one (a world
    # with no separate areas is one map), the worlds beneath
    from app.models import worlds as worlds_model
    open_worlds = worlds_model.all_worlds()
    every = sum(max(1, len(w.get("areas") or [])) for w in open_worlds)
    check(after2["maps"] == every and after2["worlds"] == len(open_worlds) and every > len(open_worlds),
          "community: the maps meter counts every map of every world (%d maps in %d worlds)"
          % (after2["maps"], after2["worlds"]))
    db.execute("DELETE FROM family_alerts WHERE kind IN ('blocked_in','blocked_out')")
    snap = dict(after2, stopped=0, noogers=40, online=2, rounds=25)
    original = community.snapshot
    community.snapshot = lambda: snap
    try:
        tiles = community.for_landing()["tiles"]
        check(all(t["value"] > 0 for t in tiles) and [t["key"] for t in tiles] == ["noogers", "online", "rounds", "maps"],
              "community: four meters -- noogers, online right now, rounds played, maps to explore -- and no zero")
        maps_tile = tiles[-1]
        check(maps_tile["value"] == every and maps_tile["sub"] == "across %d worlds" % len(open_worlds),
              "community: the maps meter reads every map, across how many worlds (%s, %s)"
              % (maps_tile["text"], maps_tile["sub"]))
        snap.update(online=0)
        check([t["key"] for t in community.for_landing()["tiles"]] == ["noogers", "rounds", "maps"],
              "community: a meter at zero is left out")
        snap.update(online=1, noogers=5, families=1)
        check(community.for_landing()["line"] == [],
              "community: the hero's one-liner waits for numbers worth showing")
        snap.update(online=12, noogers=4800, families=640)
        line = community.for_landing()["line"]
        check([p["text"] for p in line] == ["12", "4,800"],
              "community: the one-liner reads online and noogers, with thousands marked")
    finally:
        community.snapshot = original
    for path, cookie, cls, hero in (("/parent_signup_l", "bh_ui=classic", "lp-comm-tile", "lp-hm-tile"),
                                    ("/parent_signup_l_m", "", "ml-comm-tile", "ml-hm-tile")):
        page = call(path, cookie).body.decode("utf-8")
        check('id="community"' in page and cls in page and "data-count-to=" in page,
              "community: %s shows the live numbers" % path)
        # the same meters again under the hero, before the page goes on
        check(hero in page and page.index(hero) < page.index('id="why"')
              and page.count(hero) == page.count(cls),
              "community: %s repeats the meters under the hero" % path)
        check(" class=\"%s" % ("lp-liveline" if cls.startswith("lp") else "ml-liveline") not in page,
              "community: %s drops the hero's one-liner while the meters say it" % path)
        check("<b>%d maps</b> to explore across %d worlds" % (every, len(open_worlds)) in page,
              "community: %s counts every map in the worlds area" % path)
        check(all('world-maps">%d map' % max(1, len(w.get("areas") or [])) in page for w in open_worlds),
              "community: %s gives every world its own map count" % path)


GROUPS = [("shield", test_shield), ("accounts", test_accounts), ("social", test_social),
          ("privacy", test_privacy), ("play", test_play), ("money", test_money),
          ("bots", test_bots), ("game", test_game), ("insights", test_insights),
          ("evidence", test_evidence), ("pages", test_pages), ("reset", test_reset),
          ("modern", test_modern), ("community", test_community)]


def main(argv):
    setup()
    wanted = set(argv[1:]) or {name for name, _ in GROUPS}
    for name, fn in GROUPS:
        if name not in wanted:
            continue
        before = RESULTS["fail"]
        try:
            fn()
        except Exception:
            RESULTS["fail"] += 1
            print("  FAIL  %s crashed:" % name)
            traceback.print_exc()
        print("%-9s %s" % (name, "ok" if RESULTS["fail"] == before else "FAILED"))
    print("\n%d passed, %d failed  (data in %s)" % (RESULTS["pass"], RESULTS["fail"], _tmp))
    return 1 if RESULTS["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
