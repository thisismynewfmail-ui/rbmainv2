"""The header and side menu shared by Edit Profile and Edit Avatar.

To a player the two editors are one place: the same title strip across the
top, and down the left the same menu with every section of both pages in it.
The sections of the page you are on switch in place; the other page's are
ordinary links.  This is the little bit of data that menu shows -- how full
the badge showcase, the pinned items and the hotbar are -- worked out the
same way the pages themselves work it out, so a count never promises
something the section doesn't hold.
"""
from __future__ import annotations

from typing import Any, Dict

from .. import config
from ..http.router import Request
from ..models import avatars, badges, catalog, inventory, users


def _owned_usable(user_id: int, inv_id: int) -> bool:
    row = inventory.get_row(user_id, inv_id) if inv_id else None
    item = catalog.get(row["item_id"]) if row else None
    return bool(item and item["slot"] == "usable")


def counts(user_id: int) -> Dict[str, int]:
    fresh = users.get_by_id(user_id)
    pins = [p for p in users.pinned_of(fresh) if inventory.get_row(user_id, p)]
    hotbar = [i for i in avatars.raw_avatar(user_id)["hotbar"] if _owned_usable(user_id, i)]
    return {
        "badges": len(badges.shown_of(fresh)), "badge_slots": badges.MAX_SHOWN,
        "pins": len(pins), "pin_slots": users.MAX_PINNED,
        "hotbar": len(hotbar), "hotbar_size": catalog.HOTBAR_SIZE,
    }


def context(req: Request, page: str) -> Dict[str, Any]:
    """``page`` is "profile" or "avatar": which half of the menu is live."""
    uid = int(req.user["id"])
    # the site's own domain when it has one, else the address this page was
    # reached at
    host = config.DOMAIN or (req.host or "").strip()
    return {
        "ed_page": page,
        "ed_counts": counts(uid),
        # shown as text only (the link itself is relative), like the address
        # line under a profile name in the example everyone knows
        "ed_profile_url": "%s/profile/%s" % (host, req.user["username"]),
    }
