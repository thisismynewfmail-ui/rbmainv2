"""Player profiles: 3D preview, stats, wall comments, posts and social actions."""
from __future__ import annotations

from ..http import router as R
from ..http.router import Request
from ..game import registry as game_registry
from ..models import avatars, badges, event_worlds, inventory, pets, pocket_worlds, users, worlds
from ..social import comments, follows, friends, posts
from . import editor_nav
from .base import (api_error, api_ok, flash_redirect, login_required, render,
                   router)


# The friends panel on a profile shows the first eight and folds the rest
# away behind an Expand button; the fold is client side, so the page carries
# however many are fetched here.
PROFILE_FRIENDS = 48
PROFILE_FRIENDS_SHOWN = 8


def _profile_or_404(username: str):
    return users.get_by_username(username)


@router.get("/profile/<username>")
def profile(req: Request, username: str = ""):
    profile_user = _profile_or_404(username)
    if profile_user is None:
        return R.not_found("There is nobody called '%s' here." % username)
    pid = int(profile_user["id"])
    viewer = int(req.user["id"]) if req.user else 0
    viewer_admin = bool(req.user and req.user["is_admin"])
    inv = inventory.list_for_user(pid)
    by_inv = {int(row["inv_id"]): row for row in inv}

    def visible(field: str) -> bool:
        return users.can_view(profile_user, field, viewer, viewer_admin)

    show_inventory = visible("inventory")
    show_server = visible("server")
    show_online = visible("online")
    playing = game_registry.player_world(pid) if show_server else ""
    # the round they are in, for the Now playing box (and its Join)
    now_playing = None
    if playing:
        place = game_registry.player_place(pid)
        place_world = worlds.find(place[0]) if place else None
        if place_world is not None:
            now_playing = {"world": place_world, "instance": int(place[1])}

    # Pinned items are a deliberate exception to the inventory privacy
    # setting: pinning something is the owner saying "show this off", so the
    # three pins stay on the profile even when the rest of the inventory is
    # set to friends-only or private.  Only the *rest* of the collection --
    # the strip, the counts and the /inventory/<name> page -- is gated.
    pinned = [by_inv[i] for i in users.pinned_of(profile_user) if i in by_inv]
    pinned_ids = {int(row["inv_id"]) for row in pinned}
    # everything else goes in the smaller strip under Statistics
    rest = [row for row in inv if int(row["inv_id"]) not in pinned_ids]

    shown_badges = badges.showcase(profile_user)
    friend_status = friends.status_for(viewer, pid) if viewer else "none"
    if viewer and friend_status in ("none", "pending_in"):
        from ..family import guard as family_guard
        if family_guard.waiting_approval(viewer, pid):
            friend_status = "awaiting_parent"
    return render(
        req, "profile.html",
        profile=profile_user,
        badge_cards=shown_badges,
        badge_slots=badges.MAX_SHOWN,
        badge_count=len(badges.earned(pid)),
        badge_total=len(badges.BADGES),
        avatar=avatars.descriptor(pid, profile_user["username"]),
        is_self=viewer == pid,
        # the Edit Pet button only appears once there is a pet to edit
        owns_pet=pets.owns_any(pid) if viewer == pid else False,
        online=users.is_online(profile_user) and show_online,
        show_online=show_online,
        playing=playing,
        now_playing=now_playing,
        friend_status=friend_status,
        following=follows.is_following(viewer, pid) if viewer else False,
        follow_counts=follows.counts(pid),
        # The panel shows PROFILE_FRIENDS_SHOWN and folds the rest away behind
        # an Expand button, so the list is worth fetching deeper than the
        # eight that are on screen.
        friends_list=(friends.list_friends(pid, PROFILE_FRIENDS)
                      if visible("friends_list") else []),
        friends_shown=PROFILE_FRIENDS_SHOWN,
        show_friends=visible("friends_list"),
        friend_count=friends.count_friends(pid),
        mutuals=len(friends.mutual_friends(viewer, pid)) if viewer else 0,
        wall=comments.for_profile(pid, 25),
        wall_count=comments.count_for_profile(pid),
        can_comment=users.can_view(profile_user, "wall", viewer, viewer_admin),
        pinned=pinned,
        pinned_slots=users.MAX_PINNED,
        inventory_strip=rest[:12] if show_inventory else [],
        show_inventory=show_inventory,
        show_stats=visible("stats"),
        inventory_summary=inventory.summary(pid),
        stats=worlds.player_stats(pid),
        favourites=[worlds.find(w) for w in worlds.favourites_of(pid)
                    if worlds.find(w)],
    )


@router.get("/profile")
@login_required
def my_profile(req: Request):
    return R.redirect("/profile/%s" % req.user["username"])


# Deliberately not /profile/edit: routes match in registration order and
# /profile/<username> is registered first, so it would swallow it.
@router.route("/profile-editor", ("GET", "POST"))
@login_required
def edit_profile(req: Request):
    """The profile editor: description, privacy and the three pinned items."""
    uid = int(req.user["id"])
    if req.method == "POST":
        form = req.data()
        users.update_profile(uid, str(form.get("blurb", "")),
                             str(form.get("location", "")))
        users.set_privacy(uid, {field: str(form.get("privacy_%s" % field, ""))
                                for field, _ in users.PRIVACY_LABELS})
        pins = form.get("pinned")
        if not isinstance(pins, list):
            pins = [form.get("pin_%d" % index, 0)
                    for index in range(users.MAX_PINNED)]
        users.set_pinned(uid, pins)
        shown = form.get("badges")
        if not isinstance(shown, list):
            shown = [form.get("badge_%d" % index, "")
                     for index in range(badges.MAX_SHOWN)]
        if any(shown) or "badge_0" in form or isinstance(form.get("badges"), list):
            badges.set_shown(uid, shown)
        if req.wants_json:
            # what was actually kept -- a child's About Me can come back with
            # contact details masked, and privacy can be held to a parent's
            # rules -- so the editor can show the truth without a reload
            saved = users.get_by_id(uid)
            return api_ok(pinned=users.pinned_of(saved),
                          badges=badges.shown_of(saved),
                          blurb=saved["blurb"] or "",
                          location=saved["location"] or "",
                          privacy=users.privacy_of(saved))
        return flash_redirect("/profile/%s" % req.user["username"],
                              "Profile updated.")
    fresh = users.get_by_id(uid)
    # Only what has been earned: a badge you have not unlocked is not shown
    # at all (it used to sit in the inventory greyed out, with its progress)
    earned_cards = [b for b in badges.collection(uid) if b["earned"]]
    games = [("blackout_relay", "Blackout Relay"), ("last_light", "Last Light")] + \
        [(world_id, badges.GAMES.get(world_id, world_id))
         for world_id in event_worlds.ids() + ["pocket"] + pocket_worlds.ids()] + \
        [("market", "Crates"), ("event", "Events")]
    return render(req, "profile_edit.html", page_title="Edit Profile",
                  privacy=users.privacy_of(fresh),
                  privacy_labels=users.PRIVACY_LABELS,
                  privacy_groups=_privacy_groups(),
                  privacy_floor=_privacy_floor(uid),
                  privacy_rank=PRIVACY_RANK,
                  visibilities=users.VISIBILITIES,
                  visibility_labels=VISIBILITY_LABELS,
                  pinned=users.pinned_of(fresh),
                  pin_slots=users.MAX_PINNED,
                  owned=inventory.list_for_user(uid),
                  badge_collection=earned_cards,
                  badges_shown=badges.shown_of(fresh),
                  badge_slots=badges.MAX_SHOWN,
                  badge_count=len(earned_cards),
                  badge_total=len(badges.BADGES),
                  badge_games=[g for g in games
                               if any(b["game"] == g[0] for b in earned_cards)],
                  worn_badge=badges.worn_of(uid),
                  **editor_nav.context(req, "profile"))


VISIBILITY_LABELS = {"public": "Everyone", "friends": "Friends only", "private": "Only me"}
PRIVACY_RANK = {"public": 0, "friends": 1, "private": 2}
# The privacy settings in two groups: what is on the profile itself, and
# what gives away that you are playing right now.
_PRIVACY_GROUPS = (("Your profile", ("friends_list", "inventory", "stats", "wall")),
                   ("When you're playing", ("server", "online")))


def _privacy_groups():
    labels = dict(users.PRIVACY_LABELS)
    groups = [{"title": title, "fields": [(f, labels[f]) for f in fields if f in labels]}
              for title, fields in _PRIVACY_GROUPS]
    placed = {f for _, fields in _PRIVACY_GROUPS for f in fields}
    # a setting added later still shows up, at the end of the last group
    groups[-1]["fields"] += [(f, label) for f, label in users.PRIVACY_LABELS if f not in placed]
    return groups


def _privacy_floor(user_id: int):
    """The least private each setting may be: "public" for everyone except a
    child, whose parent's rules can hold a setting to friends or to nobody
    (the same rule the save applies, asked the other way round)."""
    from ..family import guard as family_guard
    return family_guard.clamp_privacy(user_id, {f: "public" for f in users.PRIVACY_FIELDS})


@router.post("/api/social/friend")
@login_required
def friend_action(req: Request):
    data = req.data()
    target = users.get_by_username(str(data.get("username", "")))
    if target is None:
        return api_error("No such player.")
    action = str(data.get("action", ""))
    uid, tid = int(req.user["id"]), int(target["id"])
    try:
        if action == "request":
            state = friends.request(uid, tid)
        elif action == "accept":
            # "awaiting_parent" when a child's new friend needs a grown-up's OK
            state = friends.accept(uid, tid) or "friends"
        elif action == "decline":
            friends.decline(uid, tid)
            state = "none"
        elif action == "remove":
            friends.remove(uid, tid)
            state = "none"
        else:
            return api_error("Unknown action.")
    except friends.FriendError as exc:
        return api_error(str(exc))
    return api_ok(state=state, count=friends.count_friends(uid))


@router.post("/api/social/follow")
@login_required
def follow_action(req: Request):
    data = req.data()
    target = users.get_by_username(str(data.get("username", "")))
    if target is None:
        return api_error("No such player.")
    try:
        following = follows.toggle(int(req.user["id"]), int(target["id"]))
    except follows.FollowError as exc:
        return api_error(str(exc))
    return api_ok(following=following, counts=follows.counts(int(target["id"])))


@router.post("/api/social/post")
@login_required
def create_post(req: Request):
    # The timeline (the home page's feed and the Posts panel on profiles)
    # was retired, and with it posting to it: nothing would ever show a new
    # post.  Profile comments and messages are where people talk now.
    return api_error("Status posts have been retired. Leave a profile comment "
                     "or send a message instead.", 410)


@router.post("/api/social/post/delete")
@login_required
def delete_post(req: Request):
    try:
        posts.delete(int(req.data().get("id", 0)), int(req.user["id"]),
                     bool(req.user["is_admin"]))
    except posts.PostError as exc:
        return api_error(str(exc))
    return api_ok()


@router.post("/api/social/post/like")
@login_required
def like_post(req: Request):
    try:
        result = posts.toggle_like(int(req.data().get("id", 0)),
                                   int(req.user["id"]))
    except posts.PostError as exc:
        return api_error(str(exc))
    return api_ok(**result)


@router.post("/api/social/post/comment")
@login_required
def comment_post(req: Request):
    data = req.data()
    try:
        comments.add_to_post(int(data.get("id", 0)), int(req.user["id"]),
                             str(data.get("body", "")))
    except comments.CommentError as exc:
        return api_error(str(exc))
    return api_ok(comments=comments.for_post(int(data.get("id", 0))))


@router.get("/api/social/post/comments")
def list_post_comments(req: Request):
    try:
        post_id = int(req.query.get("id", 0))
    except ValueError:
        return api_error("Bad id.")
    return api_ok(comments=comments.for_post(post_id))


@router.post("/api/profile/comment")
@login_required
def profile_comment(req: Request):
    data = req.data()
    target = users.get_by_username(str(data.get("username", "")))
    if target is None:
        return api_error("No such profile.")
    if not users.can_view(target, "wall", int(req.user["id"]),
                          bool(req.user["is_admin"])):
        return api_error("%s has closed their profile comments."
                         % target["username"], 403)
    try:
        comments.add_to_profile(int(target["id"]), int(req.user["id"]),
                                str(data.get("body", "")))
    except comments.CommentError as exc:
        return api_error(str(exc))
    return api_ok(wall=comments.for_profile(int(target["id"]), 25))


@router.post("/api/profile/comment/delete")
@login_required
def profile_comment_delete(req: Request):
    try:
        comments.delete_profile_comment(int(req.data().get("id", 0)),
                                        int(req.user["id"]),
                                        bool(req.user["is_admin"]))
    except comments.CommentError as exc:
        return api_error(str(exc))
    return api_ok()


@router.get("/api/avatar/<username>")
def avatar_json(req: Request, username: str = ""):
    target = users.get_by_username(username)
    if target is None:
        return api_error("No such player.", 404)
    return api_ok(avatar=avatars.descriptor(int(target["id"]),
                                            target["username"]))
