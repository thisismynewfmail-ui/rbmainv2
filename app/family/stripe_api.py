"""A small Stripe client on the standard library.

Stripe's API is plain HTTPS with form-encoded bodies, so everything the
family memberships need fits in this file: no SDK, no new dependency.

* Every request carries a pinned ``Stripe-Version``, so the shapes the
  billing code reads never change under it when Stripe ships a new version
  (the webhook endpoint ``billing.auto_setup`` creates is pinned to the same
  version, so the events it receives match too).
* Every write that could make something (a customer, a subscription, a
  price) carries an idempotency key, so a retried request -- a double click,
  a dropped connection -- can never make a second one.
* ``verify_signature`` checks a webhook the way Stripe's own libraries do:
  HMAC-SHA256 over ``"<timestamp>.<raw body>"`` with the endpoint's signing
  secret, compared in constant time, and refused when it is more than five
  minutes old (so a captured event cannot be replayed later).

``API_BASE`` can be pointed somewhere else (``BLOCKHAVEN_STRIPE_API_BASE``);
the tests run the whole billing flow against a fake Stripe that way.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import socket
import ssl
import time
from typing import Any, Dict, List, Optional, Tuple
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_BASE = os.environ.get("BLOCKHAVEN_STRIPE_API_BASE", "https://api.stripe.com").rstrip("/")
API_VERSION = "2024-06-20"
TIMEOUT = 20
SIGNATURE_TOLERANCE = 300

DASHBOARD = "https://dashboard.stripe.com"


class StripeError(Exception):
    """Stripe said no, or could not be reached.  ``str()`` is fit to show an
    administrator; it is never shown to a parent as is."""

    def __init__(self, message: str, status: int = 0, code: str = "",
                 param: str = "", kind: str = ""):
        super().__init__(message)
        self.status = status
        self.code = code
        self.param = param
        self.kind = kind


# ------------------------------------------------------------------ keys

def key_mode(key: str) -> str:
    """'test' or 'live' for a secret or restricted key, '' for anything else."""
    key = (key or "").strip()
    for prefix in ("sk_", "rk_"):
        if key.startswith(prefix + "test_"):
            return "test"
        if key.startswith(prefix + "live_"):
            return "live"
    return ""


def mask(value: str) -> str:
    """``sk_test_…4xQ2``: enough to recognise a key, never enough to use it."""
    value = (value or "").strip()
    if not value:
        return ""
    head = value.split("_")
    if len(head) > 2:                       # sk_test_..., rk_live_...
        prefix = "_".join(head[:2]) + "_"
    elif len(head) == 2:                    # whsec_...
        prefix = head[0] + "_"
    else:
        prefix = value[:3]
    return "%s…%s" % (prefix, value[-4:])


def dashboard_url(mode: str, path: str) -> str:
    """A link into the Stripe Dashboard for this mode."""
    path = "/" + path.lstrip("/")
    return DASHBOARD + ("/test" if mode == "test" else "") + path


# -------------------------------------------------------------- encoding

def encode(params: Any, prefix: str = "") -> List[Tuple[str, str]]:
    """Stripe's form encoding: ``a[b][0][c]=v``.  Lists are indexed (as the
    official libraries send them), booleans are ``true``/``false`` and None
    is left out altogether."""
    out: List[Tuple[str, str]] = []
    if isinstance(params, dict):
        for key, value in params.items():
            name = "%s[%s]" % (prefix, key) if prefix else str(key)
            out.extend(encode(value, name))
    elif isinstance(params, (list, tuple)):
        for index, value in enumerate(params):
            out.extend(encode(value, "%s[%d]" % (prefix, index)))
    elif params is None:
        pass
    elif isinstance(params, bool):
        out.append((prefix, "true" if params else "false"))
    else:
        out.append((prefix, str(params)))
    return out


# --------------------------------------------------------------- requests

def _error_from(status: int, raw: bytes) -> StripeError:
    try:
        err = json.loads(raw.decode("utf-8", "replace")).get("error") or {}
    except (ValueError, AttributeError):
        err = {}
    message = str(err.get("message") or "Stripe answered %d." % status)
    return StripeError(message, status, str(err.get("code") or ""),
                       str(err.get("param") or ""), str(err.get("type") or ""))


def request(method: str, path: str, key: str, params: Optional[Dict[str, Any]] = None,
            idempotency_key: str = "", timeout: float = TIMEOUT,
            retries: int = 1) -> Dict[str, Any]:
    if not key:
        raise StripeError("No Stripe secret key is saved for this mode.", 0, "no_key")
    method = method.upper()
    url = API_BASE + path
    pairs = encode(params or {})
    body = None
    if method in ("GET", "DELETE"):
        if pairs:
            url += ("&" if "?" in url else "?") + urlencode(pairs)
    else:
        body = urlencode(pairs).encode("ascii")
    headers = {
        "Authorization": "Bearer %s" % key.strip(),
        "Stripe-Version": API_VERSION,
        "User-Agent": "BlockHavenBilling/1.0 (python-stdlib)",
        "Accept": "application/json",
    }
    if body is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if idempotency_key and method == "POST":
        headers["Idempotency-Key"] = idempotency_key[:255]
    # Only a read, or a write Stripe can de-duplicate, is ever sent twice.
    safe_to_retry = method == "GET" or bool(idempotency_key)
    attempt = 0
    while True:
        try:
            with urlopen(Request(url, data=body, headers=headers, method=method),
                         timeout=timeout) as resp:
                raw = resp.read()
            try:
                return json.loads(raw.decode("utf-8"))
            except ValueError:
                raise StripeError("Stripe sent back something that wasn't JSON.", 0, "bad_json")
        except HTTPError as exc:
            raw = exc.read() if hasattr(exc, "read") else b""
            if safe_to_retry and attempt < retries and exc.code in (409, 429, 500, 502, 503, 504):
                attempt += 1
                time.sleep(0.6 * attempt)
                continue
            raise _error_from(exc.code, raw)
        except (URLError, socket.timeout, ssl.SSLError, ConnectionError, OSError) as exc:
            if safe_to_retry and attempt < retries:
                attempt += 1
                time.sleep(0.6 * attempt)
                continue
            reason = getattr(exc, "reason", None) or exc
            raise StripeError("Couldn't reach Stripe (%s)." % reason, 0, "network")


def get(path: str, key: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return request("GET", path, key, params)


def post(path: str, key: str, params: Optional[Dict[str, Any]] = None,
         idempotency_key: str = "") -> Dict[str, Any]:
    return request("POST", path, key, params, idempotency_key)


def delete(path: str, key: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return request("DELETE", path, key, params)


# -------------------------------------------------------------- webhooks

def sign(payload: bytes, secret: str, timestamp: Optional[int] = None) -> str:
    """A ``Stripe-Signature`` header for ``payload`` -- what Stripe would
    send.  Used by the tests and by the admin's local self-check."""
    t = str(int(time.time() if timestamp is None else timestamp))
    mac = hmac.new(secret.encode("utf-8"), t.encode("ascii") + b"." + payload,
                   hashlib.sha256).hexdigest()
    return "t=%s,v1=%s" % (t, mac)


def verify_signature(payload: bytes, header: str, secret: str,
                     tolerance: int = SIGNATURE_TOLERANCE,
                     now: Optional[float] = None) -> Tuple[bool, str]:
    """(True, '') for a genuine, fresh event; else (False, why)."""
    if not secret:
        return False, "no signing secret saved"
    if not header:
        return False, "no Stripe-Signature header"
    stamp = ""
    candidates = []
    for part in header.split(","):
        name, _, value = part.strip().partition("=")
        if name == "t" and not stamp:
            stamp = value.strip()
        elif name == "v1":
            candidates.append(value.strip())
    if not stamp.isdigit() or not candidates:
        return False, "malformed Stripe-Signature header"
    expected = hmac.new(secret.encode("utf-8"), stamp.encode("ascii") + b"." + payload,
                        hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, c) for c in candidates):
        return False, "signature doesn't match the saved signing secret"
    if tolerance and abs((time.time() if now is None else now) - int(stamp)) > tolerance:
        return False, "event is too old (replayed, or the server clock is off)"
    return True, ""
