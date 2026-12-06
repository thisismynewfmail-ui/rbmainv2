"""Family memberships, paid through Stripe.

What a parent sees
    sign up -> pick Monthly or Yearly -> Stripe's own checkout page (a free
    trial first; card details are typed into Stripe, never into this site)
    -> back here to set up their child.  Their membership page shows the
    plan, the next charge and every payment, all filed under one order
    number, and "Manage billing" opens Stripe's customer portal (change
    card, switch plan, download receipts, cancel online).

How it stays in step
    Every order has our own number (NB-2026-00042).  It rides on the
    Checkout Session (``client_reference_id`` and metadata), on the
    subscription (metadata) and on the customer's invoices (a custom field),
    so either side can always find the other.  Stripe's webhooks
    (``POST /api/stripe/webhook``, signature checked) say something changed;
    the handler then reads the object back from Stripe before writing
    anything, so an event that arrives late, twice or out of order can never
    leave a family in the wrong state.

What it never does
    * take or store card details;
    * send Stripe anything about a child -- only the parent's email and the
      order number;
    * lock a child out because of a setup mistake: memberships switched on
      but not fully set up behave exactly as if they were off.

Switched off (the default), nothing in here changes the site at all.

The settings -- keys included -- live in ``data/billing.json`` with
owner-only file permissions: never in the database, never in the
repository.  The admin dashboard's Payments tab edits them
(``app/views/payments_admin.py``).
"""
from __future__ import annotations

import datetime as _dt
import json
import logging
import math
import os
import re
import secrets
import threading
import time
from typing import Any, Dict, List, Optional, Tuple

from .. import config, db
from . import stripe_api as stripe
from .stripe_api import StripeError

log = logging.getLogger(__name__)

MODES = ("test", "live")
PLANS = ("monthly", "annual")
POLICIES = ("new", "all")
# Statuses that keep the games on.  past_due is in on purpose: Stripe is
# still retrying the card, and a child shouldn't lose a round over a card
# that expired on Tuesday.
ACCESS = ("trialing", "active", "past_due")
WEBHOOK_PATH = "/api/stripe/webhook"
WEBHOOK_EVENTS = [
    "checkout.session.completed",
    "checkout.session.async_payment_succeeded",
    "checkout.session.async_payment_failed",
    "checkout.session.expired",
    "customer.subscription.created",
    "customer.subscription.updated",
    "customer.subscription.deleted",
    "customer.subscription.paused",
    "customer.subscription.resumed",
    "customer.subscription.trial_will_end",
    "invoice.paid",
    "invoice.payment_failed",
    "invoice.payment_action_required",
    "invoice.finalized",
    "invoice.voided",
    "invoice.marked_uncollectible",
    "charge.refunded",
    # the admin's "Send a test event": a harmless metadata change on the
    # membership product, which Stripe then reports back here
    "product.updated",
]
LOOKUP_KEYS = {"monthly": "bh_family_monthly", "annual": "bh_family_annual"}
INTERVALS = {"monthly": "month", "annual": "year"}
CURRENCIES = {"usd": "$", "cad": "CA$", "aud": "A$", "nzd": "NZ$", "gbp": "£", "eur": "€"}
TELEMETRY_KEY = "billing.telemetry"

# The defaults are the launch pricing (see README, "Pricing"): a family plan
# priced for parents who are choosing safety on purpose, with the yearly
# plan as the obvious best value and a week to try it with their kids.
DEFAULTS: Dict[str, Any] = {
    "enabled": False,
    "mode": "test",
    "policy": "new",
    "on_since": 0,
    "currency": "usd",
    "monthly_cents": 1699,
    "annual_cents": 14900,
    "trial_days": 7,
    "trial_needs_card": True,
    "promo_codes": True,
    "auto_tax": False,
    "terms_consent": False,
    "public_url": "",
    "order_prefix": "NB",
}
MODE_DEFAULTS: Dict[str, Any] = {
    "secret_key": "",
    "webhook_secret": "",
    "product_id": "",
    "price_monthly": "",
    "price_annual": "",
    # what the two prices really are in Stripe: the pages show these, so a
    # parent is never shown one price and charged another
    "priced": {},
    "webhook_id": "",
    "webhook_url": "",
    "portal_id": "",
    "account": {},
    "checked_at": 0,
    "check_error": "",
    "setup_at": 0,
}

_file_lock = threading.RLock()     # the file and its cache
_edit_lock = threading.RLock()     # read-modify-write of the settings
_tel_lock = threading.Lock()
_cache: Dict[str, Any] = {"key": None, "data": None}


class BillingError(Exception):
    """Something to tell the person who asked, in plain words."""

    def __init__(self, message: str, field: str = ""):
        super().__init__(message)
        self.field = field


# ================================================================ settings

def _path():
    return config.DATA_DIR / "billing.json"


def _merged(raw: Dict[str, Any]) -> Dict[str, Any]:
    out = json.loads(json.dumps(DEFAULTS))
    for key, default in DEFAULTS.items():
        if key not in raw:
            continue
        value = raw[key]
        try:
            if isinstance(default, bool):
                out[key] = bool(value)
            elif isinstance(default, int):
                out[key] = int(value)
            else:
                out[key] = str(value)
        except (TypeError, ValueError):
            pass
    for mode in MODES:
        block = json.loads(json.dumps(MODE_DEFAULTS))
        given = raw.get(mode) if isinstance(raw.get(mode), dict) else {}
        for key, default in MODE_DEFAULTS.items():
            if key in given and isinstance(given[key], type(default)):
                block[key] = given[key]
        out[mode] = block
    if out["mode"] not in MODES:
        out["mode"] = "test"
    if out["policy"] not in POLICIES:
        out["policy"] = "new"
    if out["currency"] not in CURRENCIES:
        out["currency"] = "usd"
    return out


def settings() -> Dict[str, Any]:
    """The saved settings over the defaults: a private copy to read or to
    change and hand to ``save``."""
    path = _path()
    try:
        stamp = (str(path), path.stat().st_mtime_ns)
    except OSError:
        stamp = (str(path), None)
    with _file_lock:
        if _cache["data"] is None or _cache["key"] != stamp:
            raw: Dict[str, Any] = {}
            if stamp[1] is not None:
                try:
                    raw = json.loads(path.read_text("utf-8")) or {}
                except (OSError, ValueError):
                    log.exception("billing settings unreadable; using defaults")
                    raw = {}
            _cache["data"] = _merged(raw if isinstance(raw, dict) else {})
            _cache["key"] = stamp
        return json.loads(json.dumps(_cache["data"]))


def save(data: Dict[str, Any]) -> None:
    """Write the settings atomically, readable by the server's user only."""
    path = _path()
    tmp = path.with_name(path.name + ".tmp")
    text = json.dumps(_merged(data), indent=2, sort_keys=True)
    with _file_lock:
        fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        try:
            os.chmod(str(tmp), 0o600)
        except OSError:
            pass
        os.replace(str(tmp), str(path))
        _cache["data"] = None
    changed()


def changed() -> None:
    """Who may play depends on the settings and the orders: tell the
    children's directory to look again."""
    try:
        from . import children
        children.directory.invalidate()
    except Exception:  # pragma: no cover - never let billing break play
        log.exception("could not refresh the family directory")


def missing(s: Optional[Dict[str, Any]] = None, mode: str = "") -> List[str]:
    """What a mode still needs before parents can be sent to checkout."""
    s = s or settings()
    mode = mode or s["mode"]
    m = s[mode]
    out = []
    if not m["secret_key"]:
        out.append("the %s secret key" % mode)
    if not s["public_url"]:
        out.append("your site's address")
    if not (m["price_monthly"] and m["price_annual"] and m["priced"]):
        out.append("the %s plans (use Set up Stripe)" % mode)
    if not m["webhook_secret"]:
        out.append("the %s webhook signing secret (use Set up Stripe)" % mode)
    return out


def active(s: Optional[Dict[str, Any]] = None) -> bool:
    """Are memberships on and fully set up for the current mode?"""
    s = s or settings()
    return bool(s["enabled"]) and not missing(s)


def mode_key(s: Dict[str, Any], livemode: Any) -> str:
    return s["live" if livemode else "test"]["secret_key"]


# ==================================================================== money

def money(cents: Any, currency: str = "usd") -> str:
    """$16.99, $149 (whole amounts lose the .00), 12.50 XYZ otherwise."""
    cents = int(cents or 0)
    symbol = CURRENCIES.get((currency or "").lower(), "")
    whole, part = divmod(abs(cents), 100)
    text = "{:,}".format(whole) + ("" if part == 0 else ".%02d" % part)
    if cents < 0:
        text = "-" + text
    return symbol + text if symbol else "%s %s" % (text, (currency or "").upper())


def _whole(cents: int, currency: str) -> str:
    return money(int(cents) // 100 * 100, currency)


def plans(s: Optional[Dict[str, Any]] = None, configured: bool = False) -> Dict[str, Dict[str, Any]]:
    """Both plans, with every number a page shows worked out once, here.

    The public pages use what the prices really are in Stripe for the
    current mode (``priced``); the admin's preview passes ``configured`` to
    see what it has typed.  Every rounding errs against us: the monthly
    equivalent is rounded up to the cent, the saving rounded down to the
    dollar, the "a week" figure is a whole dollar strictly above the truth.
    """
    s = s or settings()
    priced = s[s["mode"]]["priced"] if not configured else {}
    currency = str(priced.get("currency") or s["currency"])
    m = int(priced.get("monthly") or s["monthly_cents"])
    a = int(priced.get("annual") or s["annual_cents"])
    year_of_months = m * 12
    save_cents = max(0, year_of_months - a)
    pct = int(math.floor(100.0 * save_cents / year_of_months)) if year_of_months else 0
    per_month = int(math.ceil(a / 12.0))

    def weekly(cents_a_year: float) -> str:
        return money((int(math.floor(cents_a_year / 52.0 / 100.0)) + 1) * 100, currency)

    return {
        "monthly": {
            "key": "monthly", "name": "Monthly", "cents": m, "price": money(m, currency),
            "per": "month", "interval": "month", "billed": "Billed monthly",
            "weekly": weekly(year_of_months),
        },
        "annual": {
            "key": "annual", "name": "Yearly", "cents": a, "price": money(a, currency),
            "per": "year", "interval": "year", "billed": "Billed once a year",
            "per_month": money(per_month, currency),
            "save": _whole(save_cents, currency), "save_cents": save_cents, "save_pct": pct,
            "weekly": weekly(a),
        },
        "currency": currency,
    }


def pricing(s: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Everything the landing, sign-up and membership pages need to talk
    about the price.  ``on`` is False whenever memberships are off (or not
    fully set up), and the pages then read exactly as they always have."""
    s = s or settings()
    p = plans(s)
    return {
        "on": active(s),
        "test": s["mode"] == "test",
        "trial_days": max(0, int(s["trial_days"])),
        "trial_card": bool(s["trial_needs_card"]),
        "kids": config.FAMILY_MAX_CHILDREN,
        "monthly": p["monthly"],
        "annual": p["annual"],
        "currency": p["currency"],
    }


# =================================================================== orders

def _now() -> int:
    return int(time.time())


def _prefix(s: Dict[str, Any]) -> str:
    value = re.sub(r"[^A-Z0-9]", "", str(s.get("order_prefix") or "").upper())[:6]
    return value or "NB"


def get_order(order_no: str) -> Optional[Dict[str, Any]]:
    return db.row_to_dict(db.query_one("SELECT * FROM family_orders WHERE order_no=?",
                                       (str(order_no or ""),)))


def _order_by(column: str, value: str) -> Optional[Dict[str, Any]]:
    if not value:
        return None
    return db.row_to_dict(db.query_one(
        "SELECT * FROM family_orders WHERE %s=? ORDER BY id DESC LIMIT 1" % column, (value,)))


def _update_order(order_no: str, **fields: Any) -> None:
    if not fields:
        return
    fields["updated_at"] = _now()
    cols = ", ".join("%s=?" % k for k in fields)
    db.execute("UPDATE family_orders SET %s WHERE order_no=?" % cols,
               list(fields.values()) + [order_no])
    changed()


def _new_order(parent_id: Optional[int], plan: str, s: Dict[str, Any], trial: int,
               test_run: bool = False) -> Dict[str, Any]:
    mode = s["mode"]
    p = plans(s)[plan]
    now = _now()
    with db.transaction() as conn:
        cur = conn.execute(
            "INSERT INTO family_orders(order_no, parent_id, livemode, plan, status, amount,"
            " currency, interval, trial_days, price_id, is_test_run, created_at, updated_at)"
            " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("new-" + secrets.token_hex(8), parent_id, 1 if mode == "live" else 0, plan,
             "pending", p["cents"], plans(s)["currency"], INTERVALS[plan], trial,
             s[mode]["price_" + plan], 1 if test_run else 0, now, now))
        order_no = "%s-%d-%05d" % (_prefix(s), time.gmtime(now).tm_year, int(cur.lastrowid))
        conn.execute("UPDATE family_orders SET order_no=? WHERE id=?", (order_no, cur.lastrowid))
    return get_order(order_no)


def payments_for(order_no: str, limit: int = 24) -> List[Dict[str, Any]]:
    return db.rows_to_dicts(db.query(
        "SELECT * FROM family_payments WHERE order_no=? ORDER BY created_at DESC LIMIT ?",
        (order_no, limit)))


def current_order(parent_id: int, live: Optional[bool] = None) -> Optional[Dict[str, Any]]:
    """The family's membership in the current mode: the one giving access if
    there is one, else the latest that got as far as a subscription."""
    if live is None:
        live = settings()["mode"] == "live"
    return db.row_to_dict(db.query_one(
        "SELECT * FROM family_orders WHERE parent_id=? AND livemode=?"
        " AND subscription_id!='' AND status NOT IN ('pending','expired')"
        " ORDER BY (status IN ('trialing','active','past_due')) DESC, id DESC LIMIT 1",
        (int(parent_id), 1 if live else 0)))


def trial_eligible(parent_id: int, live: bool) -> bool:
    """One free trial per family (per mode, so testing doesn't use it up)."""
    return not db.scalar(
        "SELECT COUNT(*) FROM family_orders WHERE parent_id=? AND livemode=?"
        " AND subscription_id!=''", (int(parent_id), 1 if live else 0))


def state_of(order: Optional[Dict[str, Any]]) -> str:
    """none | trial | active | canceling | past_due | incomplete | ended"""
    if not order:
        return "none"
    status = order.get("status")
    if status in ("trialing", "active"):
        if order.get("cancel_at_period_end"):
            return "canceling"
        return "trial" if status == "trialing" else "active"
    if status == "past_due":
        return "past_due"
    if status == "incomplete":
        return "incomplete"
    return "ended"


def status_for(parent: Dict[str, Any], s: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Where a family stands.  ``locked`` is the one that matters to the
    rest of the site: they need a membership and don't have one."""
    s = s or settings()
    on = active(s)
    required = on and (s["policy"] == "all" or bool(parent.get("needs_plan")))
    live = s["mode"] == "live"
    order = current_order(int(parent["id"]), live) if on else None
    state = state_of(order)
    has_access = state in ("trial", "active", "canceling", "past_due")
    return {
        "on": on,
        "required": required,
        "order": order,
        "state": state,
        "has_access": has_access,
        "locked": required and not has_access,
        "trial_days": (max(0, int(s["trial_days"]))
                       if on and trial_eligible(int(parent["id"]), live) else 0),
    }


def mark_new_family(parent_id: int) -> None:
    """A family that signs up while memberships are on needs one."""
    if active():
        db.execute("UPDATE family_parents SET needs_plan=1 WHERE id=?", (int(parent_id),))


def locked_parents() -> frozenset:
    """Every family that needs a membership and has none (for the
    children's directory, which turns it into the game-join check)."""
    s = settings()
    if not active(s):
        return frozenset()
    rows = db.query(
        "SELECT p.id FROM family_parents p WHERE (?=1 OR p.needs_plan=1)"
        " AND NOT EXISTS (SELECT 1 FROM family_orders o WHERE o.parent_id=p.id"
        " AND o.livemode=? AND o.status IN ('trialing','active','past_due'))",
        (1 if s["policy"] == "all" else 0, 1 if s["mode"] == "live" else 0))
    return frozenset(int(r["id"]) for r in rows)


# ================================================================ checkout

def _renewal_line(s: Dict[str, Any], plan: str, trial: int) -> str:
    """The auto-renewal terms, shown by Stripe right above the pay button:
    the price, how often, until when, and how to cancel."""
    p = plans(s)[plan]
    brand = config.FAMILY_BRAND
    every = "a month" if plan == "monthly" else "a year"
    if trial > 0:
        return ("Free for %d days, then %s %s until you cancel. Cancel within %d days and "
                "you won't be charged. Cancel online anytime from your %s family page."
                % (trial, p["price"], every, trial, brand))
    return ("%s %s until you cancel. Cancel online anytime from your %s family page; "
            "you keep everything until the end of the time you've paid for."
            % (p["price"], every, brand))


def _customer_fields(order_no: str) -> Dict[str, Any]:
    return {"invoice_settings": {"custom_fields": [{"name": "Order no.", "value": order_no}]},
            "metadata": {"order_no": order_no}}


def _customer_for(parent: Dict[str, Any], s: Dict[str, Any], order_no: str) -> str:
    """The family's Stripe customer in this mode (made on first checkout).
    Only the parent's email goes to Stripe: no names, nothing about the
    children."""
    key = s[s["mode"]]["secret_key"]
    row = db.query_one(
        "SELECT customer_id FROM family_orders WHERE parent_id=? AND livemode=?"
        " AND customer_id!='' ORDER BY id DESC LIMIT 1",
        (int(parent["id"]), 1 if s["mode"] == "live" else 0))
    if row:
        try:
            stripe.post("/v1/customers/%s" % row["customer_id"], key, _customer_fields(order_no))
            return str(row["customer_id"])
        except StripeError as exc:
            if exc.status != 404:
                raise
    params = _customer_fields(order_no)
    params["email"] = parent.get("email") or None
    created = stripe.post("/v1/customers", key, params, idempotency_key="bh-cus-%s" % order_no)
    return str(created["id"])


def _session_params(s: Dict[str, Any], plan: str, order: Dict[str, Any], trial: int,
                    success: str, cancel: str, customer: str = "") -> Dict[str, Any]:
    order_no = order["order_no"]
    meta = {"order_no": order_no, "plan": plan}
    params: Dict[str, Any] = {
        "mode": "subscription",
        "line_items": [{"price": s[s["mode"]]["price_" + plan], "quantity": 1}],
        "client_reference_id": order_no,
        "metadata": meta,
        "subscription_data": {"metadata": dict(meta)},
        "success_url": success,
        "cancel_url": cancel,
        "allow_promotion_codes": bool(s["promo_codes"]),
        "billing_address_collection": "auto",
        "locale": "auto",
        "custom_text": {"submit": {"message": _renewal_line(s, plan, trial)}},
    }
    if customer:
        params["customer"] = customer
    if trial > 0:
        params["subscription_data"]["trial_period_days"] = trial
        if not s["trial_needs_card"]:
            params["payment_method_collection"] = "if_required"
            params["subscription_data"]["trial_settings"] = {
                "end_behavior": {"missing_payment_method": "cancel"}}
    if s["auto_tax"]:
        params["automatic_tax"] = {"enabled": True}
        if customer:
            params["customer_update"] = {"address": "auto"}
    if s["terms_consent"]:
        params["consent_collection"] = {"terms_of_service": "required"}
    return params


def start_checkout(parent: Dict[str, Any], plan: str) -> Tuple[str, Dict[str, Any]]:
    """Make the order and its Checkout Session; returns (Stripe's URL, order)."""
    s = settings()
    if not active(s):
        raise BillingError("Memberships aren't open right now.")
    if plan not in PLANS:
        raise BillingError("Pick a plan first.", "plan")
    st = status_for(parent, s)
    if st["has_access"]:
        raise BillingError("Your family already has a membership.", "member")
    trial = st["trial_days"]
    order = _new_order(int(parent["id"]), plan, s, trial)
    base = s["public_url"]
    try:
        customer = _customer_for(parent, s, order["order_no"])
        session = stripe.post(
            "/v1/checkout/sessions", s[s["mode"]]["secret_key"],
            _session_params(s, plan, order, trial,
                            base + "/parent-membership/return?session_id={CHECKOUT_SESSION_ID}",
                            base + "/parent-membership?cancelled=1", customer),
            idempotency_key="bh-cs-%s" % order["order_no"])
    except StripeError:
        _update_order(order["order_no"], status="expired")
        raise
    _update_order(order["order_no"], checkout_id=str(session.get("id") or ""),
                  customer_id=customer)
    return str(session.get("url") or ""), get_order(order["order_no"])


def test_checkout(plan: str = "monthly") -> Tuple[str, Dict[str, Any]]:
    """The admin's "Open a test checkout": the real Checkout, in test mode,
    for no family at all.  It lands in Recent orders like any other."""
    s = settings()
    if s["mode"] != "test":
        raise BillingError("Switch to test mode for a test checkout.")
    gaps = missing(s, "test")
    if gaps:
        raise BillingError("Test mode still needs %s." % ", ".join(gaps))
    plan = plan if plan in PLANS else "monthly"
    trial = max(0, int(s["trial_days"]))
    order = _new_order(None, plan, s, trial, test_run=True)
    base = s["public_url"]
    try:
        session = stripe.post(
            "/v1/checkout/sessions", s["test"]["secret_key"],
            _session_params(s, plan, order, trial,
                            base + "/admin-dashboard?payments=done#payments",
                            base + "/admin-dashboard#payments"),
            idempotency_key="bh-cs-%s" % order["order_no"])
    except StripeError:
        _update_order(order["order_no"], status="expired")
        raise
    _update_order(order["order_no"], checkout_id=str(session.get("id") or ""))
    return str(session.get("url") or ""), get_order(order["order_no"])


def finish_return(parent: Dict[str, Any], session_id: str) -> Optional[Dict[str, Any]]:
    """Back from Checkout: read the session from Stripe (never trusting the
    address bar) and bring the order up to date straight away, so the
    family doesn't wait for the webhook.  None if it isn't theirs."""
    order = _order_by("checkout_id", str(session_id or "")[:255])
    if order is None or int(order.get("parent_id") or 0) != int(parent["id"]):
        return None
    s = settings()
    try:
        session = stripe.get("/v1/checkout/sessions/%s" % order["checkout_id"],
                             mode_key(s, order["livemode"]), {"expand": ["subscription"]})
        _apply_session(order, session, s)
    except StripeError:
        log.exception("checkout return sync failed for %s", order["order_no"])
    return get_order(order["order_no"])


def portal_url(parent: Dict[str, Any], return_url: str) -> str:
    """A one-time link into Stripe's customer portal for this family."""
    s = settings()
    order = current_order(int(parent["id"]), s["mode"] == "live")
    if not order or not order.get("customer_id"):
        raise BillingError("There's no membership to manage yet.")
    params: Dict[str, Any] = {"customer": order["customer_id"], "return_url": return_url}
    portal = s[s["mode"]]["portal_id"]
    if portal:
        params["configuration"] = portal
    made = stripe.post("/v1/billing_portal/sessions", mode_key(s, order["livemode"]), params)
    return str(made.get("url") or "")


# ==================================================================== sync

def _id(value: Any) -> str:
    """A Stripe reference is an id, or the object itself when expanded."""
    if isinstance(value, dict):
        return str(value.get("id") or "")
    return str(value or "")


def _plan_of(s: Dict[str, Any], price: Dict[str, Any]) -> str:
    pid = str(price.get("id") or "")
    for mode in MODES:
        for plan in PLANS:
            if pid and pid == s[mode]["price_" + plan]:
                return plan
    interval = ((price.get("recurring") or {}).get("interval") or "")
    return "annual" if interval == "year" else "monthly"


def _apply_session(order: Dict[str, Any], session: Dict[str, Any], s: Dict[str, Any]) -> None:
    status = session.get("status")
    fields: Dict[str, Any] = {"checkout_id": str(session.get("id") or order["checkout_id"])}
    customer = _id(session.get("customer"))
    if customer:
        fields["customer_id"] = customer
    sub = session.get("subscription")
    if _id(sub):
        fields["subscription_id"] = _id(sub)
    if status == "expired" and order["status"] == "pending":
        fields["status"] = "expired"
    _update_order(order["order_no"], **fields)
    if status == "complete" and _id(sub):
        if not isinstance(sub, dict):
            sub = stripe.get("/v1/subscriptions/%s" % _id(sub), mode_key(s, order["livemode"]))
        _apply_subscription(get_order(order["order_no"]), sub, s)


def _period_end(sub: Dict[str, Any]) -> int:
    end = sub.get("current_period_end")
    if not end:
        # newer API versions keep the period on each item
        items = ((sub.get("items") or {}).get("data") or [])
        end = max([int(i.get("current_period_end") or 0) for i in items] or [0])
    return int(end or 0)


def _apply_subscription(order: Optional[Dict[str, Any]], sub: Dict[str, Any],
                        s: Dict[str, Any]) -> None:
    if not order:
        return
    items = ((sub.get("items") or {}).get("data") or [])
    price = (items[0].get("price") if items else None) or {}
    cancel_at = int(sub.get("cancel_at") or 0)
    fields: Dict[str, Any] = {
        "status": str(sub.get("status") or order["status"]),
        "subscription_id": str(sub.get("id") or order["subscription_id"]),
        "customer_id": _id(sub.get("customer")) or order["customer_id"],
        "trial_end": int(sub.get("trial_end") or 0),
        "period_end": cancel_at or _period_end(sub),
        "cancel_at_period_end": 1 if (sub.get("cancel_at_period_end") or cancel_at) else 0,
        "ended_at": int(sub.get("ended_at") or 0),
        "synced_at": _now(),
    }
    if price.get("id"):
        fields.update(price_id=str(price["id"]), plan=_plan_of(s, price),
                      amount=int(price.get("unit_amount") or order["amount"]),
                      currency=str(price.get("currency") or order["currency"]),
                      interval=str((price.get("recurring") or {}).get("interval")
                                   or order["interval"]))
    _update_order(order["order_no"], **fields)


def _order_for_subscription(sub: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    return (_order_by("subscription_id", str(sub.get("id") or ""))
            or get_order(str((sub.get("metadata") or {}).get("order_no") or "")))


def _invoice_subscription(inv: Dict[str, Any]) -> Tuple[str, str]:
    """(subscription id, our order number) from an invoice, in either the
    pinned API version's shape or a newer one's."""
    sub = _id(inv.get("subscription"))
    details = inv.get("subscription_details") or {}
    parent = (inv.get("parent") or {}).get("subscription_details") or {}
    sub = sub or _id(parent.get("subscription"))
    order_no = str(((details.get("metadata") or parent.get("metadata") or {})
                    .get("order_no")) or "")
    return sub, order_no


def _apply_invoice(inv: Dict[str, Any], s: Dict[str, Any], live: bool) -> str:
    sub_id, order_no = _invoice_subscription(inv)
    order = _order_by("subscription_id", sub_id) or get_order(order_no)
    if order is None:
        return "not one of ours"
    lines = ((inv.get("lines") or {}).get("data") or [])
    period = (lines[0].get("period") if lines else None) or {}
    now = _now()
    db.execute(
        "INSERT INTO family_payments(invoice_id, order_no, parent_id, livemode, number, status,"
        " amount_due, amount_paid, currency, period_start, period_end, hosted_url, pdf_url,"
        " created_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        " ON CONFLICT(invoice_id) DO UPDATE SET number=excluded.number, status=excluded.status,"
        " amount_due=excluded.amount_due, amount_paid=excluded.amount_paid,"
        " hosted_url=excluded.hosted_url, pdf_url=excluded.pdf_url,"
        " period_start=excluded.period_start, period_end=excluded.period_end,"
        " updated_at=excluded.updated_at",
        (str(inv["id"]), order["order_no"], order.get("parent_id"), 1 if live else 0,
         str(inv.get("number") or ""), str(inv.get("status") or ""),
         int(inv.get("amount_due") or 0), int(inv.get("amount_paid") or 0),
         str(inv.get("currency") or order["currency"]),
         int(period.get("start") or inv.get("period_start") or 0),
         int(period.get("end") or inv.get("period_end") or 0),
         str(inv.get("hosted_invoice_url") or ""), str(inv.get("invoice_pdf") or ""),
         int(inv.get("created") or now), now))
    if sub_id:
        # a paid or failed invoice moves the subscription: read it back
        try:
            sub = stripe.get("/v1/subscriptions/%s" % sub_id, s["live" if live else "test"]["secret_key"])
            _apply_subscription(get_order(order["order_no"]), sub, s)
        except StripeError as exc:
            if exc.status != 404:
                raise
    return "payment filed under %s" % order["order_no"]


def refresh_order(order: Dict[str, Any], s: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Read one membership back from Stripe (the admin's Sync, and a family
    page that finds its renewal date has passed with no word from Stripe)."""
    s = s or settings()
    key = mode_key(s, order["livemode"])
    if order.get("subscription_id"):
        try:
            sub = stripe.get("/v1/subscriptions/%s" % order["subscription_id"], key)
            _apply_subscription(order, sub, s)
        except StripeError as exc:
            if exc.status != 404:
                raise
            _update_order(order["order_no"], status="canceled", synced_at=_now())
    elif order.get("checkout_id") and order["status"] == "pending":
        session = stripe.get("/v1/checkout/sessions/%s" % order["checkout_id"], key,
                             {"expand": ["subscription"]})
        _apply_session(order, session, s)
    return get_order(order["order_no"])


def refresh_if_stale(order: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """A renewal date that passed more than an hour ago with no webhook
    means one went missing: look, at most every ten minutes per order."""
    if not order or not order.get("period_end"):
        return order
    now = _now()
    if order["status"] not in ACCESS or now < int(order["period_end"]) + 3600:
        return order
    if now - int(order.get("synced_at") or 0) < 600:
        return order
    try:
        return refresh_order(order)
    except StripeError:
        _update_order(order["order_no"], synced_at=now)
        return order


def cancel_family(parent_id: int) -> int:
    """Stop every running subscription of a family that is deleting its
    account, at once: deleting the account must stop the charges too.
    Raises StripeError if Stripe can't be told, so the deletion can wait."""
    s = settings()
    rows = db.rows_to_dicts(db.query(
        "SELECT * FROM family_orders WHERE parent_id=? AND subscription_id!=''"
        " AND status IN ('trialing','active','past_due','incomplete','unpaid','paused')",
        (int(parent_id),)))
    for order in rows:
        key = mode_key(s, order["livemode"])
        if not key:
            continue
        try:
            stripe.delete("/v1/subscriptions/%s" % order["subscription_id"], key)
        except StripeError as exc:
            if exc.status != 404:
                raise
        _update_order(order["order_no"], status="canceled", ended_at=_now())
    return len(rows)


def email_changed(parent: Dict[str, Any]) -> None:
    """Keep the receipts going to the right inbox (best effort)."""
    s = settings()
    for mode in MODES:
        row = db.query_one(
            "SELECT customer_id FROM family_orders WHERE parent_id=? AND livemode=?"
            " AND customer_id!='' ORDER BY id DESC LIMIT 1",
            (int(parent["id"]), 1 if mode == "live" else 0))
        if row and s[mode]["secret_key"] and parent.get("email"):
            try:
                stripe.post("/v1/customers/%s" % row["customer_id"], s[mode]["secret_key"],
                            {"email": parent["email"]})
            except StripeError:
                log.warning("could not update the billing email for parent %s", parent["id"])


# ================================================================ webhooks

def telemetry() -> Dict[str, Any]:
    try:
        data = json.loads(db.get_meta(TELEMETRY_KEY, "{}") or "{}")
    except ValueError:
        data = {}
    return data if isinstance(data, dict) else {}


def _telemetry_update(**fields: Any) -> Dict[str, Any]:
    with _tel_lock:
        data = telemetry()
        data.update(fields)
        db.set_meta(TELEMETRY_KEY, json.dumps(data, separators=(",", ":")))
        return data


def _note_failure(why: str) -> None:
    with _tel_lock:
        data = telemetry()
        data["failures"] = int(data.get("failures") or 0) + 1
        data["fail_at"] = _now()
        data["fail_why"] = why[:160]
        db.set_meta(TELEMETRY_KEY, json.dumps(data, separators=(",", ":")))


def handle_webhook(payload: bytes, signature: str) -> Tuple[int, str]:
    """One delivery from Stripe: (HTTP status, a word for the log)."""
    s = settings()
    if not signature:
        # not Stripe (a crawler, a scanner): no reply worth counting
        return 400, "unsigned"
    mode = ""
    why = "no webhook signing secret saved"
    for candidate in MODES:
        secret = s[candidate]["webhook_secret"]
        if not secret:
            continue
        ok, why = stripe.verify_signature(payload, signature, secret)
        if ok:
            mode = candidate
            break
    if not mode:
        _note_failure(why)
        return 400, "signature check failed"
    try:
        event = json.loads(payload.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return 400, "not JSON"
    event_id = str(event.get("id") or "")
    kind = str(event.get("type") or "")
    if not event_id or ("live" if event.get("livemode") else "test") != mode:
        _note_failure("event's mode doesn't match the secret that signed it")
        return 400, "mode mismatch"
    if db.query_one("SELECT 1 FROM stripe_events WHERE id=?", (event_id,)):
        _telemetry_update(last_at=_now(), last_type=kind, last_mode=mode)
        return 200, "already handled"
    try:
        result = _dispatch(event, mode, s)
    except StripeError as exc:
        # Stripe tries again for days; better than writing a half-truth
        log.warning("webhook %s (%s) not applied yet: %s", event_id, kind, exc)
        return 500, "will retry"
    except Exception:
        log.exception("webhook %s (%s) failed", event_id, kind)
        return 500, "error"
    now = _now()
    db.execute("INSERT OR IGNORE INTO stripe_events(id, type, livemode, received_at, result)"
               " VALUES(?,?,?,?,?)", (event_id, kind, 1 if mode == "live" else 0, now,
                                      str(result)[:200]))
    if secrets.randbelow(50) == 0:
        db.execute("DELETE FROM stripe_events WHERE received_at < ?", (now - 90 * 86400,))
    _telemetry_update(last_at=now, last_type=kind, last_mode=mode)
    return 200, str(result)


def _dispatch(event: Dict[str, Any], mode: str, s: Dict[str, Any]) -> str:
    kind = str(event.get("type") or "")
    obj = ((event.get("data") or {}).get("object") or {})
    key = s[mode]["secret_key"]
    live = mode == "live"
    if not key:
        raise StripeError("no %s secret key to read the event back with" % mode)
    obj_id = str(obj.get("id") or "")
    if kind.startswith("checkout.session."):
        order = (_order_by("checkout_id", obj_id)
                 or get_order(str(obj.get("client_reference_id") or ""))
                 or get_order(str((obj.get("metadata") or {}).get("order_no") or "")))
        if order is None:
            return "not one of ours"
        if kind == "checkout.session.expired":
            if order["status"] == "pending":
                _update_order(order["order_no"], status="expired")
            return "checkout abandoned"
        session = stripe.get("/v1/checkout/sessions/%s" % obj_id, key, {"expand": ["subscription"]})
        _apply_session(order, session, s)
        return "order %s updated" % order["order_no"]
    if kind.startswith("customer.subscription."):
        try:
            sub = stripe.get("/v1/subscriptions/%s" % obj_id, key)
        except StripeError as exc:
            if exc.status != 404:
                raise
            sub = obj
        order = _order_for_subscription(sub)
        if order is None:
            return "not one of ours"
        _apply_subscription(order, sub, s)
        return "order %s is %s" % (order["order_no"], sub.get("status"))
    if kind.startswith("invoice."):
        try:
            inv = stripe.get("/v1/invoices/%s" % obj_id, key)
        except StripeError as exc:
            if exc.status != 404:
                raise
            return "invoice gone"
        return _apply_invoice(inv, s, live)
    if kind == "charge.refunded":
        invoice = _id(obj.get("invoice"))
        if invoice:
            db.execute("UPDATE family_payments SET amount_refunded=?, status=?, updated_at=?"
                       " WHERE invoice_id=?",
                       (int(obj.get("amount_refunded") or 0),
                        "refunded" if obj.get("refunded") else "partly refunded", _now(), invoice))
        return "refund noted"
    if kind == "product.updated":
        nonce = str((obj.get("metadata") or {}).get("bh_ping") or "")
        tel = telemetry()
        if nonce and nonce == tel.get("ping_nonce") and not tel.get("ping_got"):
            got = time.time()
            _telemetry_update(ping_got=int(got), ping_ms=int(max(0.0, got - float(
                tel.get("ping_sent_f") or got)) * 1000))
            return "test event received"
        return "product change noted"
    return "ignored"


# ================================================================== admin

def _safe_url(value: str) -> str:
    value = (value or "").strip().rstrip("/")
    if not value:
        return ""
    if not re.match(r"^https?://[A-Za-z0-9.-]+(:\d{1,5})?$", value):
        raise BillingError("Your site's address should look like https://example.com "
                           "(no path, no trailing slash).", "public_url")
    return value


def _cents(value: Any, field: str, low: int, high: int) -> int:
    text = str(value if value is not None else "").strip().replace(",", "")
    text = text.lstrip("$£€").strip()
    if not re.match(r"^\d+(\.\d{1,2})?$", text):
        raise BillingError("Prices are amounts like 16.99.", field)
    cents = int(round(float(text) * 100))
    if not low <= cents <= high:
        raise BillingError("That price is outside what this page allows (%s to %s)."
                           % (money(low), money(high)), field)
    return cents


def update_settings(data: Dict[str, Any], actor_id: Optional[int] = None) -> Dict[str, Any]:
    """Apply the Payments tab's form.  Keys are only replaced when a new one
    is typed (the page never receives the old ones back), and memberships
    can only be switched on once the chosen mode is ready, so a half-done
    setup can never reach a parent.  Price changes go straight to Stripe for
    every mode that is already set up."""
    with _edit_lock:
        s = settings()
        before = json.loads(json.dumps(s))
        if "mode" in data:
            if data["mode"] not in MODES:
                raise BillingError("Pick test or live.", "mode")
            s["mode"] = data["mode"]
        if "policy" in data:
            if data["policy"] not in POLICIES:
                raise BillingError("Pick who needs a membership.", "policy")
            s["policy"] = data["policy"]
        if "currency" in data:
            if str(data["currency"]).lower() not in CURRENCIES:
                raise BillingError("That currency isn't supported here.", "currency")
            s["currency"] = str(data["currency"]).lower()
        if "monthly_price" in data:
            s["monthly_cents"] = _cents(data["monthly_price"], "monthly_price", 100, 100000)
        if "annual_price" in data:
            s["annual_cents"] = _cents(data["annual_price"], "annual_price", 100, 1000000)
        if "trial_days" in data:
            try:
                days = int(str(data["trial_days"]).strip() or 0)
            except ValueError:
                raise BillingError("Trial days is a whole number.", "trial_days")
            if not 0 <= days <= 60:
                raise BillingError("Keep the free trial between 0 and 60 days.", "trial_days")
            s["trial_days"] = days
        for flag in ("trial_needs_card", "promo_codes", "auto_tax", "terms_consent"):
            if flag in data:
                s[flag] = bool(data[flag])
        if "public_url" in data:
            s["public_url"] = _safe_url(str(data["public_url"]))
        if "order_prefix" in data:
            prefix = re.sub(r"[^A-Z0-9]", "", str(data["order_prefix"]).upper())
            if not 1 <= len(prefix) <= 6:
                raise BillingError("The order prefix is 1-6 letters or digits.", "order_prefix")
            s["order_prefix"] = prefix
        for mode in MODES:
            _apply_keys(s, mode, data)
        for item in data.get("clear") or []:
            mode, _, field = str(item).partition(".")
            if mode in MODES and field in ("secret_key", "webhook_secret"):
                s[mode][field] = ""
                if field == "secret_key":
                    s[mode]["account"] = {}
                    s[mode]["check_error"] = ""
        if s["mode"] == "live" and s["public_url"].startswith("http://"):
            raise BillingError("Live payments need your site on https://.", "public_url")
        prices_moved = (s["monthly_cents"], s["annual_cents"], s["currency"]) != (
            before["monthly_cents"], before["annual_cents"], before["currency"])
        notes: List[str] = []
        if prices_moved:
            for mode in MODES:
                if s[mode]["secret_key"] and s[mode]["product_id"]:
                    try:
                        notes.extend(_sync_prices(s, mode))
                    except StripeError as exc:
                        raise BillingError("Stripe didn't take the new %s prices: %s"
                                           % (mode, exc), "monthly_price")
        if "enabled" in data:
            want = bool(data["enabled"])
            if want:
                gaps = missing(s)
                if gaps:
                    raise BillingError("Before memberships can go on, %s mode needs %s."
                                       % (s["mode"], ", ".join(gaps)), "enabled")
                if not s["on_since"]:
                    s["on_since"] = _now()
            s["enabled"] = want
        elif s["enabled"]:
            # While memberships are on, a change mustn't quietly switch them
            # off (a half-set-up mode behaves as off): moving to a mode that
            # isn't ready, or clearing a key in use, is refused instead.
            gaps = missing(s)
            if gaps and (s["mode"] != before["mode"] or not missing(before)):
                raise BillingError("Memberships are on, so %s mode can't be left without %s. "
                                   "Finish setting it up, or turn memberships off first."
                                   % (s["mode"], ", ".join(gaps)),
                                   "mode" if s["mode"] != before["mode"] else "enabled")
        save(s)
    db.audit(actor_id, "admin.payments", s["mode"], {
        "enabled": s["enabled"], "mode": s["mode"], "policy": s["policy"],
        "monthly": s["monthly_cents"], "annual": s["annual_cents"], "trial": s["trial_days"],
        "keys_changed": sorted(k for k in (data.get("keys") or {}) if (data.get("keys") or {})[k]),
    })
    return {"notes": notes}


def _apply_keys(s: Dict[str, Any], mode: str, data: Dict[str, Any]) -> None:
    keys = data.get("keys") or {}
    m = s[mode]
    secret = str(keys.get("%s_secret_key" % mode) or "").strip()
    if secret:
        if secret.startswith("pk_"):
            raise BillingError("That's the publishable key. Paste the secret key (it starts "
                               "with sk_%s_)." % mode, "%s_secret_key" % mode)
        if stripe.key_mode(secret) != mode:
            other = stripe.key_mode(secret)
            raise BillingError(("That's a %s key: paste it in the %s box." % (other, other))
                               if other else "That doesn't look like a Stripe secret key "
                               "(sk_%s_...)." % mode, "%s_secret_key" % mode)
        if secret != m["secret_key"]:
            m["secret_key"] = secret
            m["account"] = {}
            m["check_error"] = ""
    hook = str(keys.get("%s_webhook_secret" % mode) or "").strip()
    if hook:
        if not hook.startswith("whsec_"):
            raise BillingError("A webhook signing secret starts with whsec_.",
                               "%s_webhook_secret" % mode)
        m["webhook_secret"] = hook
    portal = str(keys.get("%s_portal_id" % mode) or "").strip()
    if portal:
        if not portal.startswith("bpc_"):
            raise BillingError("A portal configuration id starts with bpc_.",
                               "%s_portal_id" % mode)
        m["portal_id"] = portal
    for plan in PLANS:
        price = str(keys.get("%s_price_%s" % (mode, plan)) or "").strip()
        if not price:
            continue
        if not price.startswith("price_"):
            raise BillingError("A price id starts with price_.", "%s_price_%s" % (mode, plan))
        if not m["secret_key"]:
            raise BillingError("Save the %s secret key before pasting price ids." % mode,
                               "%s_price_%s" % (mode, plan))
        try:
            obj = stripe.get("/v1/prices/%s" % price, m["secret_key"])
        except StripeError as exc:
            raise BillingError("Stripe doesn't know that %s price: %s" % (plan, exc),
                               "%s_price_%s" % (mode, plan))
        interval = (obj.get("recurring") or {}).get("interval")
        if interval != INTERVALS[plan] or not obj.get("active", True):
            raise BillingError("The %s price must be an active, recurring price billed every %s."
                               % (plan, INTERVALS[plan]), "%s_price_%s" % (mode, plan))
        m["price_" + plan] = price
        m["product_id"] = _id(obj.get("product")) or m["product_id"]
        priced = dict(m["priced"] or {})
        priced[plan] = int(obj.get("unit_amount") or 0)
        priced["currency"] = str(obj.get("currency") or s["currency"])
        m["priced"] = priced


def _sync_prices(s: Dict[str, Any], mode: str) -> List[str]:
    """Make sure both prices in Stripe are what the settings say.  Stripe
    prices can't be edited, so a new amount is a new price: it takes over
    the lookup key and the old one is archived.  Families already paying the
    old price keep it until they change plan -- the usual, fair way."""
    m = s[mode]
    key = m["secret_key"]
    notes = []
    priced = dict(m["priced"] or {})
    for plan in PLANS:
        want = int(s["monthly_cents"] if plan == "monthly" else s["annual_cents"])
        interval = INTERVALS[plan]
        current = None
        if m["price_" + plan]:
            try:
                current = stripe.get("/v1/prices/%s" % m["price_" + plan], key)
            except StripeError as exc:
                if exc.status != 404:
                    raise

        def fits(price: Optional[Dict[str, Any]]) -> bool:
            return bool(price) and bool(price.get("active", True)) \
                and int(price.get("unit_amount") or -1) == want \
                and str(price.get("currency")) == s["currency"] \
                and (price.get("recurring") or {}).get("interval") == interval \
                and _id(price.get("product")) == m["product_id"]

        if not fits(current):
            found = stripe.get("/v1/prices", key, {"lookup_keys": [LOOKUP_KEYS[plan]], "limit": 1})
            candidate = (found.get("data") or [None])[0]
            if fits(candidate):
                current = candidate
                notes.append("%s %s plan: using %s" % (mode, plan, current["id"]))
            else:
                old = current or candidate
                current = stripe.post("/v1/prices", key, {
                    "product": m["product_id"], "unit_amount": want, "currency": s["currency"],
                    "recurring": {"interval": interval},
                    "lookup_key": LOOKUP_KEYS[plan], "transfer_lookup_key": True,
                    "nickname": "Family %s" % ("monthly" if plan == "monthly" else "yearly"),
                    "tax_behavior": "exclusive",
                    "metadata": {"bh_plan": plan},
                }, idempotency_key="bh-price-%s-%s-%s" % (mode, plan, secrets.token_hex(6)))
                notes.append("%s %s plan: created %s at %s" % (mode, plan, current["id"],
                                                               money(want, s["currency"])))
                if old and old.get("id") != current.get("id") and old.get("active", True):
                    try:
                        stripe.post("/v1/prices/%s" % old["id"], key, {"active": False})
                    except StripeError:
                        pass
        m["price_" + plan] = str(current["id"])
        priced[plan] = int(current.get("unit_amount") or want)
        priced["currency"] = str(current.get("currency") or s["currency"])
    m["priced"] = priced
    _refresh_portal_prices(s, mode)
    return notes


def _portal_params(s: Dict[str, Any], mode: str) -> Dict[str, Any]:
    m = s[mode]
    brand = config.FAMILY_BRAND
    return {
        "business_profile": {"headline": "%s Family membership" % brand},
        "default_return_url": s["public_url"] + "/parent-membership",
        "features": {
            "customer_update": {"enabled": True, "allowed_updates": ["email", "address"]},
            "invoice_history": {"enabled": True},
            "payment_method_update": {"enabled": True},
            "subscription_cancel": {
                "enabled": True, "mode": "at_period_end",
                "cancellation_reason": {"enabled": True, "options": [
                    "too_expensive", "unused", "missing_features", "switched_service",
                    "too_complex", "other"]},
            },
            "subscription_update": {
                "enabled": True, "default_allowed_updates": ["price"],
                "proration_behavior": "create_prorations",
                "products": [{"product": m["product_id"],
                              "prices": [m["price_monthly"], m["price_annual"]]}],
            },
        },
        "metadata": {"bh": "1"},
    }


def _refresh_portal_prices(s: Dict[str, Any], mode: str) -> None:
    m = s[mode]
    if m["portal_id"] and m["price_monthly"] and m["price_annual"]:
        try:
            stripe.post("/v1/billing_portal/configurations/%s" % m["portal_id"],
                        m["secret_key"], _portal_params(s, mode))
        except StripeError:
            log.warning("portal configuration %s not updated", m["portal_id"])


def auto_setup(mode: str, actor_id: Optional[int] = None) -> Dict[str, Any]:
    """Set up Stripe for one mode in one go: the membership product, both
    prices, the webhook (whose signing secret Stripe only ever shows when it
    is made -- so it is saved straight away), and the customer portal.  Safe
    to run again: anything already right is kept, anything missing is made,
    and whatever was done is saved even if a later step fails."""
    if mode not in MODES:
        raise BillingError("Pick test or live.")
    with _edit_lock:
        s = settings()
        m = s[mode]
        key = m["secret_key"]
        if not key:
            raise BillingError("Save the %s secret key first." % mode)
        if not s["public_url"]:
            raise BillingError("Save your site's address first (step 2).")
        if mode == "live" and not s["public_url"].startswith("https://"):
            raise BillingError("Live payments need your site on https://.")
        steps: List[str] = []
        try:
            _setup_product(s, mode, steps)
            steps.extend(_sync_prices(s, mode) or ["%s plans already right" % mode])
            _setup_webhook(s, mode, steps)
            _setup_portal(s, mode, steps)
            m["setup_at"] = _now()
        finally:
            save(s)
    db.audit(actor_id, "admin.payments.setup", mode, steps)
    return {"steps": steps}


def _setup_product(s: Dict[str, Any], mode: str, steps: List[str]) -> None:
    m = s[mode]
    key = m["secret_key"]
    brand = config.FAMILY_BRAND
    params = {
        "name": "%s Family Membership" % brand,
        "description": ("Every world and every safety tool for up to %d kids. No ads, and "
                        "nothing for kids to buy." % config.FAMILY_MAX_CHILDREN),
        "metadata": {"bh": "family_membership"},
    }
    product = None
    if m["product_id"]:
        try:
            product = stripe.get("/v1/products/%s" % m["product_id"], key)
        except StripeError as exc:
            if exc.status != 404:
                raise
    if not product or product.get("deleted"):
        found = stripe.get("/v1/prices", key, {"lookup_keys": list(LOOKUP_KEYS.values()),
                                               "expand": ["data.product"], "limit": 10})
        for price in found.get("data") or []:
            candidate = price.get("product")
            if isinstance(candidate, dict) and not candidate.get("deleted"):
                product = candidate
                break
    if product and not product.get("deleted"):
        product = stripe.post("/v1/products/%s" % product["id"], key, dict(params, active=True))
        steps.append("%s product ready (%s)" % (mode, product["id"]))
    else:
        product = stripe.post("/v1/products", key, params,
                              idempotency_key="bh-product-%s-%s" % (mode, secrets.token_hex(6)))
        steps.append("%s product created (%s)" % (mode, product["id"]))
        m["price_monthly"] = m["price_annual"] = ""
    m["product_id"] = str(product["id"])


def _setup_webhook(s: Dict[str, Any], mode: str, steps: List[str]) -> None:
    m = s[mode]
    key = m["secret_key"]
    url = s["public_url"] + WEBHOOK_PATH
    endpoint = None
    if m["webhook_id"]:
        try:
            endpoint = stripe.get("/v1/webhook_endpoints/%s" % m["webhook_id"], key)
        except StripeError as exc:
            if exc.status != 404:
                raise
    if endpoint and endpoint.get("url") == url and m["webhook_secret"]:
        stripe.post("/v1/webhook_endpoints/%s" % endpoint["id"], key,
                    {"enabled_events": WEBHOOK_EVENTS, "disabled": False})
        steps.append("%s webhook ready (%s)" % (mode, endpoint["id"]))
        m["webhook_url"] = url
        return
    # Stripe only reveals a signing secret when an endpoint is made, so an
    # endpoint for this address whose secret we don't hold is replaced.
    stale = []
    if endpoint:
        stale.append(endpoint["id"])
    listing = stripe.get("/v1/webhook_endpoints", key, {"limit": 100})
    for other in listing.get("data") or []:
        if other.get("url") == url and other.get("id") not in stale:
            stale.append(other["id"])
    for endpoint_id in stale:
        try:
            stripe.delete("/v1/webhook_endpoints/%s" % endpoint_id, key)
            steps.append("%s old webhook removed (%s)" % (mode, endpoint_id))
        except StripeError as exc:
            if exc.status != 404:
                raise
    made = stripe.post("/v1/webhook_endpoints", key, {
        "url": url, "enabled_events": WEBHOOK_EVENTS, "api_version": stripe.API_VERSION,
        "description": "%s family memberships (made by the admin dashboard)" % config.FAMILY_BRAND,
        "metadata": {"bh": "1"},
    }, idempotency_key="bh-hook-%s-%s" % (mode, secrets.token_hex(6)))
    m["webhook_id"] = str(made["id"])
    m["webhook_secret"] = str(made.get("secret") or "")
    m["webhook_url"] = url
    steps.append("%s webhook created for %s (%s)" % (mode, url, made["id"]))


def _setup_portal(s: Dict[str, Any], mode: str, steps: List[str]) -> None:
    m = s[mode]
    key = m["secret_key"]
    params = _portal_params(s, mode)
    if m["portal_id"]:
        try:
            stripe.post("/v1/billing_portal/configurations/%s" % m["portal_id"], key, params)
            steps.append("%s customer portal ready (%s)" % (mode, m["portal_id"]))
            return
        except StripeError as exc:
            if exc.status != 404:
                raise
    made = stripe.post("/v1/billing_portal/configurations", key, params,
                       idempotency_key="bh-portal-%s-%s" % (mode, secrets.token_hex(6)))
    m["portal_id"] = str(made["id"])
    steps.append("%s customer portal created (%s)" % (mode, made["id"]))


def check(mode: str) -> Dict[str, Any]:
    """Check connection: does the key work, whose account is it, can it take
    payments yet, and is everything this site made still there?"""
    if mode not in MODES:
        raise BillingError("Pick test or live.")
    with _edit_lock:
        s = settings()
        m = s[mode]
        key = m["secret_key"]
        if not key:
            raise BillingError("Save the %s secret key first." % mode)
        found: Dict[str, Any] = {}
        try:
            acct = stripe.get("/v1/account", key)
            name = ((acct.get("settings") or {}).get("dashboard") or {}).get("display_name") \
                or (acct.get("business_profile") or {}).get("name") or ""
            m["account"] = {
                "id": str(acct.get("id") or ""), "name": str(name or ""),
                "country": str(acct.get("country") or ""),
                "currency": str(acct.get("default_currency") or ""),
                "charges_enabled": bool(acct.get("charges_enabled")),
                "details_submitted": bool(acct.get("details_submitted")),
            }
            m["check_error"] = ""
        except StripeError as exc:
            if exc.status == 403:
                # a restricted key that can't read the account: check it can
                # at least see prices, which is all checkout needs to read
                stripe.get("/v1/prices", key, {"limit": 1})
                m["account"] = {"restricted": True}
                m["check_error"] = ""
            else:
                m["account"] = {}
                m["check_error"] = str(exc)
        m["checked_at"] = _now()
        if not m["check_error"]:
            for label, path, value in (
                    ("product", "/v1/products/%s", m["product_id"]),
                    ("monthly price", "/v1/prices/%s", m["price_monthly"]),
                    ("yearly price", "/v1/prices/%s", m["price_annual"]),
                    ("webhook", "/v1/webhook_endpoints/%s", m["webhook_id"]),
                    ("customer portal", "/v1/billing_portal/configurations/%s", m["portal_id"])):
                if not value:
                    continue
                try:
                    obj = stripe.get(path % value, key)
                    found[label] = "ok" if obj.get("active", True) and not obj.get("deleted") \
                        and obj.get("status", "enabled") == "enabled" else "inactive"
                except StripeError as exc:
                    found[label] = "missing" if exc.status == 404 else "error"
        save(s)
    return {"account": m["account"], "error": m["check_error"], "objects": found}


def ping(mode: str) -> Dict[str, Any]:
    """Send a test event: change a harmless field on the membership product
    and wait for Stripe to tell this site about it.  Proves the whole road
    -- Stripe, the internet, the site's address, the signing secret."""
    s = settings()
    m = s[mode] if mode in MODES else None
    if not m or not (m["secret_key"] and m["product_id"]):
        raise BillingError("Run Set up Stripe for %s mode first." % mode)
    if not m["webhook_secret"]:
        raise BillingError("There's no webhook signing secret for %s mode yet." % mode)
    nonce = secrets.token_hex(6)
    now = time.time()
    _telemetry_update(ping_nonce=nonce, ping_sent=int(now), ping_sent_f=now, ping_got=0,
                      ping_ms=0, ping_mode=mode)
    stripe.post("/v1/products/%s" % m["product_id"], m["secret_key"],
                {"metadata": {"bh_ping": nonce}})
    return {"sent": int(now)}


def sync_all(limit: int = 60) -> Dict[str, Any]:
    """The admin's Sync: read the open memberships back from Stripe."""
    s = settings()
    rows = db.rows_to_dicts(db.query(
        "SELECT * FROM family_orders WHERE status IN"
        " ('pending','trialing','active','past_due','incomplete','unpaid','paused')"
        " ORDER BY id DESC LIMIT ?", (int(limit),)))
    done, failed = 0, []
    for order in rows:
        if not mode_key(s, order["livemode"]):
            continue
        try:
            refresh_order(order, s)
            done += 1
        except StripeError as exc:
            failed.append("%s: %s" % (order["order_no"], exc))
    return {"synced": done, "failed": failed[:5]}


def _counts(live: bool) -> Dict[str, Any]:
    rows = db.query("SELECT status, plan, amount, cancel_at_period_end FROM family_orders"
                    " WHERE livemode=? AND status IN ('trialing','active','past_due')",
                    (1 if live else 0,))
    out = {"trialing": 0, "active": 0, "past_due": 0, "canceling": 0, "mrr": 0}
    for row in rows:
        out[row["status"]] += 1
        if row["cancel_at_period_end"]:
            out["canceling"] += 1
        if row["status"] in ("active", "past_due"):
            out["mrr"] += int(row["amount"]) if row["plan"] == "monthly" \
                else int(round(int(row["amount"]) / 12.0))
    return out


def recent_orders(limit: int = 30) -> List[Dict[str, Any]]:
    rows = db.rows_to_dicts(db.query(
        "SELECT o.*, p.username AS parent_username,"
        " (SELECT COUNT(*) FROM family_payments f WHERE f.order_no=o.order_no) AS payments,"
        " (SELECT COALESCE(SUM(f.amount_paid - f.amount_refunded),0) FROM family_payments f"
        "   WHERE f.order_no=o.order_no) AS collected"
        " FROM family_orders o LEFT JOIN family_parents p ON p.id=o.parent_id"
        " WHERE o.status!='expired' OR o.created_at > ?"
        " ORDER BY o.id DESC LIMIT ?", (_now() - 86400, int(limit))))
    out = []
    for row in rows:
        mode = "live" if row["livemode"] else "test"
        out.append({
            "order_no": row["order_no"], "mode": mode, "plan": row["plan"],
            "status": row["status"], "state": state_of(row),
            "family": row["parent_username"] or ("admin test" if row["is_test_run"] else "(deleted)"),
            "amount": money(row["amount"], row["currency"]),
            "trial_end": row["trial_end"], "period_end": row["period_end"],
            "cancel_at_period_end": bool(row["cancel_at_period_end"]),
            "payments": row["payments"], "collected": money(row["collected"], row["currency"]),
            "created_at": row["created_at"],
            "stripe": stripe.dashboard_url(mode, "/subscriptions/%s" % row["subscription_id"])
            if row["subscription_id"] else (
                stripe.dashboard_url(mode, "/checkout/sessions/%s" % row["checkout_id"])
                if row["checkout_id"] else ""),
        })
    return out


def admin_view(suggested_url: str = "") -> Dict[str, Any]:
    """Everything the Payments tab draws.  Never a key: only masked hints."""
    s = settings()
    modes = {}
    configured = plans(s, configured=True)
    for mode in MODES:
        m = s[mode]
        priced = m["priced"] or {}
        modes[mode] = {
            "key": stripe.mask(m["secret_key"]), "key_set": bool(m["secret_key"]),
            "webhook_secret": stripe.mask(m["webhook_secret"]),
            "webhook_secret_set": bool(m["webhook_secret"]),
            "product_id": m["product_id"], "price_monthly": m["price_monthly"],
            "price_annual": m["price_annual"], "portal_id": m["portal_id"],
            "webhook_id": m["webhook_id"], "webhook_url": m["webhook_url"],
            "webhook_url_current": bool(s["public_url"]) and
            m["webhook_url"] == s["public_url"] + WEBHOOK_PATH,
            "priced": {"monthly": money(priced.get("monthly") or 0, priced.get("currency") or s["currency"]),
                       "annual": money(priced.get("annual") or 0, priced.get("currency") or s["currency"])}
            if priced else {},
            "prices_current": bool(priced) and priced.get("monthly") == s["monthly_cents"]
            and priced.get("annual") == s["annual_cents"]
            and priced.get("currency") == s["currency"],
            "account": m["account"], "checked_at": m["checked_at"],
            "check_error": m["check_error"], "setup_at": m["setup_at"],
            "missing": missing(s, mode), "ready": not missing(s, mode),
            "dashboard": stripe.dashboard_url(mode, "/"),
            "keys_page": stripe.dashboard_url(mode, "/apikeys"),
            "webhooks_page": stripe.dashboard_url(mode, "/webhooks"),
        }
    tel = telemetry()
    tel.pop("ping_nonce", None)
    tel.pop("ping_sent_f", None)
    public = {k: s[k] for k in DEFAULTS}
    public["monthly_price"] = "%d.%02d" % divmod(s["monthly_cents"], 100)
    public["annual_price"] = "%d.%02d" % divmod(s["annual_cents"], 100)
    counts = _counts(s["mode"] == "live")
    return {
        "settings": public,
        "active": active(s),
        "live_now": active(s) and s["mode"] == "live",
        "plans": configured,
        "modes": modes,
        "telemetry": tel,
        "counts": counts,
        "mrr": money(counts["mrr"], s["currency"]),
        "orders": recent_orders(),
        "webhook_path": WEBHOOK_PATH,
        "webhook_events": WEBHOOK_EVENTS,
        "api_version": stripe.API_VERSION,
        "suggested_url": suggested_url,
        "currencies": sorted(CURRENCIES),
        "symbols": dict(CURRENCIES),
        "recommended": {"monthly_price": "%d.%02d" % divmod(DEFAULTS["monthly_cents"], 100),
                        "annual_price": "%d.%02d" % divmod(DEFAULTS["annual_cents"], 100),
                        "trial_days": DEFAULTS["trial_days"], "currency": DEFAULTS["currency"],
                        "trial_needs_card": DEFAULTS["trial_needs_card"],
                        "promo_codes": DEFAULTS["promo_codes"]},
        "max_kids": config.FAMILY_MAX_CHILDREN,
        "brand": config.FAMILY_BRAND,
        "families": int(db.scalar("SELECT COUNT(*) FROM family_parents")),
        # families whose kids' games are paused right now for want of a plan
        "waiting": len(locked_parents()),
    }


# =============================================================== display

def fmt_day(ts: Any, parent: Optional[Dict[str, Any]] = None) -> str:
    """Dec 13, 2026 -- in the family's own time zone."""
    try:
        ts = int(ts)
    except (TypeError, ValueError):
        return ""
    if ts <= 0:
        return ""
    tz = _dt.timezone.utc
    if parent:
        try:
            from . import accounts
            tz = accounts.tzinfo_for(parent.get("timezone", ""), parent.get("tz_offset", 0))
        except Exception:
            tz = _dt.timezone.utc
    day = _dt.datetime.fromtimestamp(ts, tz)
    return "%s %d, %d" % (day.strftime("%b"), day.day, day.year)


def banner(parent: Dict[str, Any], st: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, str]]:
    """The one-line nudge across the top of a parent's pages, or None.
    Only for something they need to know or do: never an upsell."""
    st = st or status_for(parent)
    if not st or not st["on"]:
        return None
    order = st["order"] or {}
    state = st["state"]
    now = _now()
    if st["locked"]:
        if state == "ended":
            return {"kind": "warn", "cta": "Rejoin",
                    "text": "Your membership has ended, so games are paused for your kids."}
        if state == "incomplete":
            return {"kind": "warn", "cta": "Finish paying",
                    "text": "Your payment needs one more step before your membership starts."}
        return {"kind": "info", "cta": "See plans",
                "text": ("Start your %d-day free trial to set up your child's account."
                         % st["trial_days"]) if st["trial_days"]
                else "Choose a plan to set up your child's account."}
    if state == "past_due":
        return {"kind": "warn", "cta": "Update card",
                "text": "Your last payment didn't go through. Update your card to keep "
                        "the games on."}
    if state == "trial" and 0 < int(order.get("trial_end") or 0) - now < 3 * 86400:
        return {"kind": "info", "cta": "Manage",
                "text": "Your free trial ends on %s, and your %s plan starts then."
                        % (fmt_day(order["trial_end"], parent),
                           "yearly" if order.get("plan") == "annual" else "monthly")}
    if state == "canceling" and 0 < int(order.get("period_end") or 0) - now < 7 * 86400:
        return {"kind": "info", "cta": "Keep it",
                "text": "Your membership ends on %s." % fmt_day(order["period_end"], parent)}
    return None


def membership_view(parent: Dict[str, Any]) -> Dict[str, Any]:
    """What the membership page shows, worked out once."""
    s = settings()
    st = status_for(parent, s)
    order = refresh_if_stale(st["order"]) if st["order"] else None
    if order is not st["order"]:
        st = status_for(parent, s)
        order = st["order"]
    payments = payments_for(order["order_no"]) if order else []
    shown = []
    for row in payments:
        label = "Free trial started" if int(row["amount_due"]) == 0 else (
            "Paid" if row["status"] == "paid" else
            "Refunded" if row["status"] == "refunded" else
            "Partly refunded" if row["status"] == "partly refunded" else
            "Payment failed" if row["status"] == "open" else row["status"].title())
        shown.append({"when": fmt_day(row["created_at"], parent), "label": label,
                      "amount": money(row["amount_paid"] or row["amount_due"], row["currency"]),
                      "number": row["number"], "url": row["hosted_url"],
                      "ok": row["status"] in ("paid",)})
    plan = None
    if order:
        p = plans(s)
        plan = dict(p.get(order["plan"]) or p["monthly"])
        plan["charged"] = money(order["amount"], order["currency"])
    return {
        "status": st, "order": order, "plan": plan, "payments": shown,
        "pricing": pricing(s),
        "trial_end": fmt_day(order["trial_end"], parent) if order else "",
        "period_end": fmt_day(order["period_end"], parent) if order else "",
        "ended": fmt_day(order["ended_at"] or order["period_end"], parent) if order else "",
    }
