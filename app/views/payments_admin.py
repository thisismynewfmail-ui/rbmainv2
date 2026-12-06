"""The admin dashboard's Payments tab: family memberships through Stripe.

Everything the tab does goes through app/family/billing.py.  The page never
receives a key back: it gets masked hints (sk_test_...4xQ2), and a key is
only replaced when a new one is typed.  Every change is written to the
audit log (without the keys).
"""
from __future__ import annotations

from typing import Any, Dict

from .. import config
from ..family import billing
from ..family.billing import BillingError
from ..family.stripe_api import StripeError
from ..http.router import Request
from .base import admin_required, api_error, api_ok, router


def _suggested_url(req: Request) -> str:
    """This dashboard's own address: right for the site in almost every
    setup, and only ever offered, never saved without the admin's say."""
    if config.DOMAIN:
        return "https://%s" % config.DOMAIN
    host = (req.host or "").strip()
    if not host:
        return ""
    proto = (req.headers.get("x-forwarded-proto") or "").split(",")[0].strip()
    scheme = proto if proto in ("http", "https") else ("https" if config.TLS_ACTIVE else "http")
    return "%s://%s" % (scheme, host)


def _view(req: Request, **extra: Any):
    payload: Dict[str, Any] = billing.admin_view(_suggested_url(req))
    payload.update(extra)
    return api_ok(**payload)


def _fail(req: Request, exc: Exception):
    """A refusal, with the tab's state alongside it so every light on the
    page stays true (a failed check still records what failed)."""
    if isinstance(exc, BillingError):
        return _view(req, failed=True, error=str(exc), field=exc.field)
    return _view(req, failed=True, error="Stripe said: %s" % exc, field="")


@router.get("/api/admin/payments")
@admin_required
def payments_status(req: Request):
    return _view(req)


@router.post("/api/admin/payments/settings")
@admin_required
def payments_settings(req: Request):
    data = req.data()
    if not isinstance(data, dict):
        return api_error("Bad request.")
    try:
        result = billing.update_settings(data, int(req.user["id"]))
    except (BillingError, StripeError) as exc:
        return _fail(req, exc)
    return _view(req, notes=result.get("notes") or [], saved=True)


@router.post("/api/admin/payments/setup")
@admin_required
def payments_setup(req: Request):
    try:
        result = billing.auto_setup(str(req.data().get("mode", "")), int(req.user["id"]))
    except (BillingError, StripeError) as exc:
        return _fail(req, exc)
    return _view(req, steps=result["steps"])


@router.post("/api/admin/payments/check")
@admin_required
def payments_check(req: Request):
    try:
        result = billing.check(str(req.data().get("mode", "")))
    except (BillingError, StripeError) as exc:
        return _fail(req, exc)
    return _view(req, checked=result)


@router.post("/api/admin/payments/ping")
@admin_required
def payments_ping(req: Request):
    try:
        result = billing.ping(str(req.data().get("mode", "")))
    except (BillingError, StripeError) as exc:
        return _fail(req, exc)
    return _view(req, ping=result)


@router.post("/api/admin/payments/test-checkout")
@admin_required
def payments_test_checkout(req: Request):
    try:
        url, order = billing.test_checkout(str(req.data().get("plan", "monthly")))
    except (BillingError, StripeError) as exc:
        return _fail(req, exc)
    return _view(req, checkout_url=url, order_no=order["order_no"])


@router.post("/api/admin/payments/sync")
@admin_required
def payments_sync(req: Request):
    try:
        result = billing.sync_all()
    except (BillingError, StripeError) as exc:
        return _fail(req, exc)
    return _view(req, synced=result)
