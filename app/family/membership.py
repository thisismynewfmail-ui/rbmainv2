"""The membership pages, and Stripe's webhook (the logic is in billing.py).

    /parent_<name>/membership        the family's membership: the plans, or
                                     the plan they're on and every payment
    /parent-membership               where Stripe sends people back to
    /parent-membership/checkout      POST: start a Checkout Session -> Stripe
    /parent-membership/return        back from Stripe: sync, then onward
    /parent-membership/portal        POST: Stripe's customer portal
    /api/family/membership           the membership page's "still confirming?"
    /api/stripe/webhook              Stripe's webhooks (signature checked)

Stripe is only ever given the neutral /parent-membership addresses, never
/parent_<name>/...: a family's username has no business in a payment
processor's logs.  None of this exists for anybody while memberships are
switched off: the pages send a parent straight back to their dashboard.
"""
from __future__ import annotations

import logging
from typing import Any, Dict
from urllib.parse import quote

from .. import config, db
from ..http import router as R
from ..http.router import Request
from ..views.base import api_error, api_ok, router
from . import billing, children
from . import views as fviews
from .billing import BillingError
from .stripe_api import StripeError

log = logging.getLogger(__name__)

TROUBLE = ("We couldn't reach our payment provider just now, and nothing was charged. "
           "Please try again in a minute.")


def _back(fam: Dict[str, Any], message: str = "", kind: str = "bad") -> R.Response:
    target = fviews._home_of(fam["parent"]) + "/membership"
    if message:
        target += "?msg=%s&kind=%s" % (quote(message), kind)
    return R.redirect(target)


@router.get("/parent_<name>/membership")
@fviews.parent_required
def membership(req: Request, fam: Dict[str, Any], name: str = ""):
    redirect = fviews._owner_or_redirect(req, fam, name)
    if redirect:
        return redirect
    parent = fam["parent"]
    if not billing.active():
        return R.redirect(fviews._home_of(parent))
    view = billing.membership_view(parent)
    st = view["status"]
    welcome = req.query.get("welcome") == "1"
    started = req.query.get("started", "")
    started = started if started in ("trial", "paid", "pending") else ""
    kids = children.count_for(int(parent["id"]))
    order = view["order"]
    event = None
    if started and order and st["has_access"]:
        # the ad campaign's conversion, sent once, from the parent's own page
        trial = st["state"] == "trial" or (order.get("trial_end") or 0) > 0
        event = {"name": "StartTrial" if trial else "Subscribe",
                 "params": {"value": round(int(order["amount"]) / 100.0, 2),
                            "currency": str(order["currency"]).upper(),
                            "content_name": "family_%s" % order["plan"]}}
    return fviews.render(
        req, "membership.html", fam,
        page_title="Your membership",
        page_class="fam-app fam-membership",
        extra_css=["/static/css/family/onboard.css", "/static/css/family/dashboard.css",
                   "/static/css/family/membership.css"],
        m=view, st=st, order=order, welcome=welcome, started=started,
        cancelled=req.query.get("cancelled") == "1",
        need_for_setup=req.query.get("next") == "setup",
        kids_count=kids,
        pixel=config.FAMILY_FB_PIXEL if (welcome or event) else "",
        # the modern look's tab row wears each child's 3D face, which needs
        # the site's engine (the classic page shows no faces and skips it)
        engine=fviews._ui(req) == "modern",
        scripts=["/static/js/family/membership.js"],
        boot={"csrf": fam["csrf"], "home": fviews._home_of(parent),
              "confirming": bool(started) and not st["has_access"],
              "event": event,
              "plans": {k: {"value": round(view["pricing"][k]["cents"] / 100.0, 2),
                            "currency": view["pricing"]["currency"].upper()}
                        for k in billing.PLANS}})


@router.get("/parent-membership")
def membership_neutral(req: Request):
    fam = fviews.current(req)
    if fam is None:
        return R.redirect("/parent-signin?next=%s" % quote("/parent-membership"))
    query = "?cancelled=1" if req.query.get("cancelled") == "1" else ""
    return R.redirect(fviews._home_of(fam["parent"]) + "/membership" + query)


@router.post("/parent-membership/checkout")
@fviews.parent_required
def checkout(req: Request, fam: Dict[str, Any]):
    parent = fam["parent"]
    if not db.rate_limit("family.checkout:%d" % int(parent["id"]), 20, 3600):
        return _back(fam, "That's a lot of tries -- give it a few minutes.")
    try:
        url, _order = billing.start_checkout(parent, str(req.data().get("plan", "")))
    except BillingError as exc:
        if exc.field == "member":
            return _back(fam)
        return _back(fam, str(exc))
    except StripeError as exc:
        log.warning("checkout for parent %s failed: %s", parent["id"], exc)
        return _back(fam, TROUBLE)
    if not url.startswith("https://") and not url.startswith("http://"):
        return _back(fam, TROUBLE)
    return R.redirect(url)


@router.get("/parent-membership/return")
def checkout_return(req: Request):
    session_id = req.query.get("session_id", "")[:255]
    fam = fviews.current(req)
    if fam is None:
        return R.redirect("/parent-signin?next=%s" % quote(
            "/parent-membership/return?session_id=%s" % session_id))
    order = billing.finish_return(fam["parent"], session_id)
    home = fviews._home_of(fam["parent"])
    if order is None:
        return R.redirect(home + "/membership")
    state = billing.state_of(order)
    started = "trial" if state == "trial" else "paid" if state in ("active", "canceling") \
        else "pending"
    return R.redirect("%s/membership?started=%s" % (home, started))


@router.post("/parent-membership/portal")
@fviews.parent_required
def portal(req: Request, fam: Dict[str, Any]):
    try:
        url = billing.portal_url(fam["parent"],
                                 billing.settings()["public_url"] + "/parent-membership")
    except BillingError as exc:
        return _back(fam, str(exc))
    except StripeError as exc:
        log.warning("portal for parent %s failed: %s", fam["parent"]["id"], exc)
        return _back(fam, TROUBLE)
    return R.redirect(url)


@router.get("/api/family/membership")
def api_membership(req: Request):
    fam = fviews.current(req)
    if fam is None:
        return api_error("Sign in to your family account first.", 401)
    st = billing.status_for(fam["parent"])
    return api_ok(state=st["state"], has_access=st["has_access"], on=st["on"])


@router.post(billing.WEBHOOK_PATH)
def stripe_webhook(req: Request):
    status, result = billing.handle_webhook(req.body, req.headers.get("stripe-signature", ""))
    return R.json_response({"received": status == 200, "result": result}, status)
