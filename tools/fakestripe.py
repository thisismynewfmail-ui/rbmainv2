#!/usr/bin/env python3
"""A small stand-in for Stripe's API, for tests and screenshots.

    python3 tools/fakestripe.py --port 12111      # run it on its own

Speaks just enough of Stripe's REST API -- form-encoded requests, JSON
answers, Stripe's error shape, idempotency keys -- for
app/family/billing.py: the account, products, prices with lookup keys,
webhook endpoints (each with its own ``whsec_`` secret), customer-portal
configurations and sessions, customers, Checkout Sessions, subscriptions
and invoices.  Test and live are separate worlds, picked by the key, as in
Stripe.  Events are signed with each endpoint's secret exactly as Stripe
signs them and posted to every endpoint that asked for that type.

It also serves a pretend checkout page (``/c/pay/<session>``) with a Pay
button, so a browser can walk the whole road, and has helpers that move a
subscription along: end the trial, fail a renewal, cancel.

Point the app at it with ``BLOCKHAVEN_STRIPE_API_BASE=http://127.0.0.1:PORT``
(or set ``app.family.stripe_api.API_BASE`` in process).
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import parse_qsl, urlsplit
from urllib.request import Request, urlopen

DAY = 86400


class Problem(Exception):
    def __init__(self, status: int, message: str, code: str = "", param: str = "",
                 kind: str = "invalid_request_error"):
        super().__init__(message)
        self.status, self.code, self.param, self.kind = status, code, param, kind


def _nest(pairs: List[Tuple[str, str]]) -> Dict[str, Any]:
    """``a[b][0][c]=v`` back into ``{"a": {"b": [{"c": "v"}]}}``."""
    root: Dict[str, Any] = {}
    for key, value in pairs:
        parts = re.findall(r"[^\[\]]+", key)
        node = root
        for i, part in enumerate(parts):
            last = i == len(parts) - 1
            if last:
                node[part] = value
            else:
                node = node.setdefault(part, {})

    def lists(node: Any) -> Any:
        if isinstance(node, dict):
            node = {k: lists(v) for k, v in node.items()}
            if node and all(k.isdigit() for k in node):
                return [node[k] for k in sorted(node, key=int)]
        return node
    return lists(root)


def _truthy(value: Any) -> bool:
    return str(value).lower() in ("true", "1", "yes")


class FakeStripe:
    """The state, and the API on top of it."""

    def __init__(self, deliver: bool = True, delay: float = 0.05):
        self.lock = threading.RLock()
        self.deliver = deliver          # post events to the endpoints
        self.delay = delay              # ...this long after answering
        self.base = ""                  # http://127.0.0.1:port, once serving
        self.worlds = {"test": self._blank(), "live": self._blank()}
        self.live_charges_enabled = False
        self.fail_next: List[Tuple[str, str, int]] = []   # (method, path prefix, status)
        self.calls: List[Tuple[str, str, str]] = []  # (method, path, mode)
        self.delivered: List[Dict[str, Any]] = []    # every delivery attempt
        self.inflight = 0                            # deliveries on their way
        self.idem: Dict[Tuple[str, str], Tuple[int, Dict[str, Any]]] = {}
        self.server: Optional[ThreadingHTTPServer] = None

    @staticmethod
    def _blank() -> Dict[str, Dict[str, Any]]:
        return {k: {} for k in ("products", "prices", "endpoints", "portals", "customers",
                                "sessions", "subscriptions", "invoices", "events")}

    # ---------------------------------------------------------------- ids
    def _id(self, prefix: str, mode: str) -> str:
        return "%s_%s%s" % (prefix, "T" if mode == "test" else "L", secrets.token_hex(7))

    # ------------------------------------------------------------- serving
    def start(self, port: int = 0) -> str:
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):  # quiet
                pass

            def _answer(self, status: int, payload: Any, ctype: str = "application/json",
                        headers: Optional[Dict[str, str]] = None) -> None:
                body = payload if isinstance(payload, bytes) else (
                    json.dumps(payload).encode() if ctype == "application/json" else
                    str(payload).encode())
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                for k, v in (headers or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)

            def _handle(self, method: str) -> None:
                parts = urlsplit(self.path)
                length = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(length) if length else b""
                if parts.path.startswith("/c/") or parts.path.startswith("/p/"):
                    status, page, headers = fake.page(method, self.path, raw)
                    self._answer(status, page, "text/html; charset=utf-8", headers)
                    return
                pairs = parse_qsl(parts.query, keep_blank_values=True)
                if raw:
                    pairs += parse_qsl(raw.decode("utf-8"), keep_blank_values=True)
                status, payload = fake.api(method, parts.path, _nest(pairs),
                                           self.headers.get("Authorization", ""),
                                           self.headers.get("Idempotency-Key", ""))
                self._answer(status, payload)

            def do_GET(self):
                self._handle("GET")

            def do_POST(self):
                self._handle("POST")

            def do_DELETE(self):
                self._handle("DELETE")

        self.server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = "http://127.0.0.1:%d" % self.server.server_address[1]
        return self.base

    def fail(self, method: str, prefix: str, status: int = 500, times: int = 1) -> None:
        """The next ``times`` requests like this get ``status``."""
        with self.lock:
            self.fail_next.extend([(method.upper(), prefix, status)] * times)

    def stop(self) -> None:
        if self.server:
            self.server.shutdown()
            self.server.server_close()

    # ----------------------------------------------------------------- api
    def api(self, method: str, path: str, params: Dict[str, Any], auth: str,
            idem: str) -> Tuple[int, Dict[str, Any]]:
        try:
            key = auth[len("Bearer "):].strip() if auth.startswith("Bearer ") else ""
            mode = self._mode_of(key)
            with self.lock:
                self.calls.append((method, path, mode))
                for i, (verb, prefix, status) in enumerate(self.fail_next):
                    if path.startswith(prefix) and verb in ("*", method):
                        del self.fail_next[i]
                        raise Problem(status, "The fake was told to fail this one.",
                                      kind="api_error")
                if idem and method == "POST" and (key, idem) in self.idem:
                    return self.idem[(key, idem)]
                result = (200, self._route(method, path, params, mode, key))
                if idem and method == "POST":
                    self.idem[(key, idem)] = result
                return result
        except Problem as exc:
            return exc.status, {"error": {"type": exc.kind, "message": str(exc),
                                          "code": exc.code, "param": exc.param}}

    def _mode_of(self, key: str) -> str:
        if not key:
            raise Problem(401, "You did not provide an API key.", kind="authentication_error")
        match = re.match(r"^(sk|rk)_(test|live)_[A-Za-z0-9]+$", key)
        if not match or "bad" in key:
            raise Problem(401, "Invalid API Key provided: %s" % (key[:8] + "*" * 8 + key[-4:]),
                          "api_key_invalid", kind="authentication_error")
        return match.group(2)

    def _route(self, method: str, path: str, p: Dict[str, Any], mode: str, key: str) -> Dict[str, Any]:
        w = self.worlds[mode]
        seg = path.strip("/").split("/")[1:]          # drop "v1"
        head = "/".join(seg[:2]) if seg[:1] == ["billing_portal"] or seg[:1] == ["checkout"] else seg[0] if seg else ""
        rest = seg[2:] if head.count("/") else seg[1:]
        oid = rest[0] if rest else ""
        if head == "account" and method == "GET":
            if key.startswith("rk_"):
                raise Problem(403, "This key doesn't have permission to read the account.",
                              kind="invalid_request_error", code="secret_key_required")
            return {"id": "acct_fake%s" % mode, "object": "account", "country": "US",
                    "default_currency": "usd", "details_submitted": True,
                    "charges_enabled": mode == "test" or self.live_charges_enabled,
                    "settings": {"dashboard": {"display_name": "Fake Family Co (%s)" % mode}},
                    "business_profile": {"name": "Fake Family Co"}}
        if head == "products":
            return self._products(method, oid, p, mode, w)
        if head == "prices":
            return self._prices(method, oid, p, mode, w)
        if head == "webhook_endpoints":
            return self._endpoints(method, oid, p, mode, w)
        if head == "billing_portal/configurations":
            return self._portals(method, oid, p, mode, w)
        if head == "billing_portal/sessions" and method == "POST":
            if p.get("customer") not in w["customers"]:
                raise Problem(404, "No such customer: '%s'" % p.get("customer"), "resource_missing", "customer")
            if p.get("configuration") and p["configuration"] not in w["portals"]:
                raise Problem(404, "No such configuration", "resource_missing", "configuration")
            sid = self._id("bps", mode)
            return {"id": sid, "object": "billing_portal.session", "customer": p["customer"],
                    "return_url": p.get("return_url"), "url": "%s/p/session/%s?back=%s" % (
                        self.base, sid, p.get("return_url", ""))}
        if head == "customers":
            return self._customers(method, oid, p, mode, w)
        if head == "checkout/sessions":
            return self._sessions(method, oid, p, mode, w)
        if head == "subscriptions":
            return self._subscriptions(method, oid, p, mode, w)
        if head == "invoices":
            if method == "GET" and oid:
                return self._get(w, "invoices", oid, "invoice")
        raise Problem(404, "Unrecognized request URL (%s: %s)." % (method, path))

    @staticmethod
    def _get(w: Dict[str, Any], table: str, oid: str, label: str) -> Dict[str, Any]:
        obj = w[table].get(oid)
        if obj is None:
            raise Problem(404, "No such %s: '%s'" % (label, oid), "resource_missing", "id")
        return obj

    @staticmethod
    def _merge_meta(obj: Dict[str, Any], p: Dict[str, Any]) -> None:
        if isinstance(p.get("metadata"), dict):
            meta = dict(obj.get("metadata") or {})
            for k, v in p["metadata"].items():
                if v == "":
                    meta.pop(k, None)
                else:
                    meta[k] = v
            obj["metadata"] = meta

    def _products(self, method, oid, p, mode, w):
        if method == "GET" and oid:
            return self._get(w, "products", oid, "product")
        if method == "POST" and not oid:
            obj = {"id": self._id("prod", mode), "object": "product", "active": True,
                   "name": p.get("name", ""), "description": p.get("description", ""),
                   "metadata": {}, "livemode": mode == "live", "created": int(time.time())}
            self._merge_meta(obj, p)
            w["products"][obj["id"]] = obj
            return obj
        if method == "POST" and oid:
            obj = self._get(w, "products", oid, "product")
            for field in ("name", "description"):
                if field in p:
                    obj[field] = p[field]
            if "active" in p:
                obj["active"] = _truthy(p["active"])
            self._merge_meta(obj, p)
            self.emit(mode, "product.updated", obj)
            return obj
        raise Problem(404, "Unrecognized request URL.")

    def _prices(self, method, oid, p, mode, w):
        def shown(price):
            out = dict(price)
            if "data.product" in (p.get("expand") or []):
                out["product"] = w["products"].get(price["product"], {"id": price["product"],
                                                                      "deleted": True})
            return out
        if method == "GET" and not oid:
            rows = list(w["prices"].values())
            if p.get("lookup_keys"):
                rows = [r for r in rows if r.get("lookup_key") in p["lookup_keys"]]
            rows = [r for r in rows if r.get("active", True)] if p.get("lookup_keys") else rows
            limit = int(p.get("limit") or 10)
            return {"object": "list", "data": [shown(r) for r in rows[:limit]], "has_more": len(rows) > limit}
        if method == "GET" and oid:
            return self._get(w, "prices", oid, "price")
        if method == "POST" and not oid:
            if p.get("product") not in w["products"]:
                raise Problem(404, "No such product: '%s'" % p.get("product"), "resource_missing", "product")
            look = p.get("lookup_key")
            if look:
                for other in w["prices"].values():
                    if other.get("lookup_key") == look:
                        if not _truthy(p.get("transfer_lookup_key")):
                            raise Problem(400, "A price with lookup key %s already exists." % look,
                                          "lookup_key_exists", "lookup_key")
                        other["lookup_key"] = None
            obj = {"id": self._id("price", mode), "object": "price", "active": True,
                   "product": p["product"], "unit_amount": int(p.get("unit_amount") or 0),
                   "currency": p.get("currency", "usd"), "lookup_key": look,
                   "recurring": {"interval": (p.get("recurring") or {}).get("interval", "month"),
                                 "interval_count": 1},
                   "nickname": p.get("nickname"), "tax_behavior": p.get("tax_behavior"),
                   "type": "recurring", "metadata": {}, "livemode": mode == "live"}
            self._merge_meta(obj, p)
            w["prices"][obj["id"]] = obj
            return obj
        if method == "POST" and oid:
            obj = self._get(w, "prices", oid, "price")
            if "active" in p:
                obj["active"] = _truthy(p["active"])
            self._merge_meta(obj, p)
            return obj
        raise Problem(404, "Unrecognized request URL.")

    def _endpoints(self, method, oid, p, mode, w):
        if method == "GET" and not oid:
            return {"object": "list", "data": list(w["endpoints"].values())[:int(p.get("limit") or 10)],
                    "has_more": False}
        if method == "GET" and oid:
            obj = dict(self._get(w, "endpoints", oid, "webhook endpoint"))
            obj.pop("secret", None)        # only shown when it's made
            return obj
        if method == "POST" and not oid:
            obj = {"id": self._id("we", mode), "object": "webhook_endpoint", "url": p.get("url", ""),
                   "enabled_events": p.get("enabled_events") or [], "status": "enabled",
                   "api_version": p.get("api_version"), "description": p.get("description"),
                   "secret": "whsec_%s" % secrets.token_hex(16), "livemode": mode == "live",
                   "metadata": {}}
            self._merge_meta(obj, p)
            w["endpoints"][obj["id"]] = obj
            return obj
        if method == "POST" and oid:
            obj = self._get(w, "endpoints", oid, "webhook endpoint")
            if "enabled_events" in p:
                obj["enabled_events"] = p["enabled_events"]
            if "disabled" in p:
                obj["status"] = "disabled" if _truthy(p["disabled"]) else "enabled"
            out = dict(obj)
            out.pop("secret", None)
            return out
        if method == "DELETE" and oid:
            self._get(w, "endpoints", oid, "webhook endpoint")
            del w["endpoints"][oid]
            return {"id": oid, "object": "webhook_endpoint", "deleted": True}
        raise Problem(404, "Unrecognized request URL.")

    def _portals(self, method, oid, p, mode, w):
        if method == "GET" and oid:
            return self._get(w, "portals", oid, "configuration")
        if method == "POST":
            features = p.get("features") or {}
            update = features.get("subscription_update") or {}
            for product in update.get("products") or []:
                for price in product.get("prices") or []:
                    if price not in w["prices"]:
                        raise Problem(400, "No such price: '%s'" % price, "resource_missing",
                                      "features[subscription_update][products]")
            obj = w["portals"].get(oid) if oid else None
            if oid and obj is None:
                raise Problem(404, "No such configuration: '%s'" % oid, "resource_missing", "id")
            obj = obj or {"id": self._id("bpc", mode), "object": "billing_portal.configuration",
                          "active": True, "livemode": mode == "live"}
            obj.update({"features": features, "business_profile": p.get("business_profile"),
                        "default_return_url": p.get("default_return_url")})
            w["portals"][obj["id"]] = obj
            return obj
        raise Problem(404, "Unrecognized request URL.")

    def _customers(self, method, oid, p, mode, w):
        if method == "GET" and oid:
            return self._get(w, "customers", oid, "customer")
        if method == "POST":
            obj = w["customers"].get(oid) if oid else None
            if oid and obj is None:
                raise Problem(404, "No such customer: '%s'" % oid, "resource_missing", "id")
            obj = obj or {"id": self._id("cus", mode), "object": "customer", "metadata": {},
                          "livemode": mode == "live", "email": None}
            if "email" in p:
                obj["email"] = p["email"]
            if "invoice_settings" in p:
                obj["invoice_settings"] = p["invoice_settings"]
            self._merge_meta(obj, p)
            w["customers"][obj["id"]] = obj
            return obj
        raise Problem(404, "Unrecognized request URL.")

    def _sessions(self, method, oid, p, mode, w):
        if method == "POST" and not oid:
            items = p.get("line_items") or []
            price = (items[0] if items else {}).get("price")
            if price not in w["prices"] or not w["prices"][price].get("active", True):
                raise Problem(400, "No such price: '%s'" % price, "resource_missing", "line_items[0][price]")
            if p.get("customer") and p["customer"] not in w["customers"]:
                raise Problem(400, "No such customer: '%s'" % p["customer"], "resource_missing", "customer")
            sid = "cs_%s_%s" % (mode, secrets.token_hex(12))
            obj = {"id": sid, "object": "checkout.session", "mode": "subscription", "status": "open",
                   "payment_status": "unpaid", "url": "%s/c/pay/%s" % (self.base, sid),
                   "client_reference_id": p.get("client_reference_id"), "customer": p.get("customer"),
                   "metadata": p.get("metadata") or {}, "subscription": None,
                   "success_url": p.get("success_url"), "cancel_url": p.get("cancel_url"),
                   "livemode": mode == "live", "_params": p}
            w["sessions"][sid] = obj
            return self._public(obj)
        if method == "GET" and oid:
            obj = self._public(self._get(w, "sessions", oid, "checkout session"))
            if "subscription" in (p.get("expand") or []) and obj.get("subscription"):
                obj["subscription"] = w["subscriptions"].get(obj["subscription"])
            return obj
        raise Problem(404, "Unrecognized request URL.")

    @staticmethod
    def _public(obj: Dict[str, Any]) -> Dict[str, Any]:
        return {k: v for k, v in obj.items() if not k.startswith("_")}

    def _subscriptions(self, method, oid, p, mode, w):
        if method == "GET" and oid:
            return self._get(w, "subscriptions", oid, "subscription")
        if method == "DELETE" and oid:
            sub = self._get(w, "subscriptions", oid, "subscription")
            now = int(time.time())
            sub.update(status="canceled", canceled_at=now, ended_at=now)
            self.emit(mode, "customer.subscription.deleted", sub)
            return sub
        raise Problem(404, "Unrecognized request URL.")

    # --------------------------------------------------- moving things on
    def complete(self, session_id: str, card: bool = True) -> Dict[str, Any]:
        """What paying on the checkout page does: a customer, a
        subscription (trialing if there's a trial), its first invoice, and
        the events, in Stripe's order."""
        with self.lock:
            mode, w = self._world_of("sessions", session_id)
            cs = w["sessions"][session_id]
            p = cs["_params"]
            if cs["status"] != "open":
                return cs
            if not cs.get("customer"):
                cus = {"id": self._id("cus", mode), "object": "customer", "email": "payer@example.com",
                       "metadata": {}, "livemode": mode == "live"}
                w["customers"][cus["id"]] = cus
                cs["customer"] = cus["id"]
            price = w["prices"][p["line_items"][0]["price"]]
            now = int(time.time())
            data = p.get("subscription_data") or {}
            trial = int(data.get("trial_period_days") or 0)
            period = 365 * DAY if price["recurring"]["interval"] == "year" else 30 * DAY
            end = now + (trial * DAY if trial else period)
            sub = {"id": self._id("sub", mode), "object": "subscription", "customer": cs["customer"],
                   "status": "trialing" if trial else "active", "metadata": data.get("metadata") or {},
                   "items": {"object": "list", "data": [{"id": self._id("si", mode), "price": price,
                                                           "current_period_start": now,
                                                           "current_period_end": end}]},
                   "current_period_start": now, "current_period_end": end,
                   "trial_start": now if trial else None, "trial_end": end if trial else None,
                   "cancel_at_period_end": False, "cancel_at": None, "canceled_at": None,
                   "ended_at": None, "livemode": mode == "live", "_card": card}
            w["subscriptions"][sub["id"]] = sub
            cs.update(status="complete", subscription=sub["id"],
                      payment_status="no_payment_required" if trial else "paid")
            inv = self._invoice(mode, sub, 0 if trial else price["unit_amount"], now, end)
            self.emit(mode, "checkout.session.completed", self._public(cs))
            self.emit(mode, "customer.subscription.created", sub)
            self.emit(mode, "invoice.paid", inv)
            return self._public(cs)

    def _invoice(self, mode: str, sub: Dict[str, Any], amount: int, start: int, end: int,
                 paid: bool = True) -> Dict[str, Any]:
        w = self.worlds[mode]
        n = len(w["invoices"]) + 1
        inv = {"id": self._id("in", mode), "object": "invoice", "subscription": sub["id"],
               "customer": sub["customer"], "status": "paid" if paid else "open",
               "number": "FAKE-%04d" % n, "amount_due": amount, "amount_paid": amount if paid else 0,
               "currency": sub["items"]["data"][0]["price"]["currency"], "created": int(time.time()),
               "period_start": start, "period_end": end,
               "hosted_invoice_url": "%s/p/invoice/%d" % (self.base, n),
               "invoice_pdf": "%s/p/invoice/%d.pdf" % (self.base, n),
               "subscription_details": {"metadata": sub.get("metadata") or {}},
               "lines": {"object": "list", "data": [{"period": {"start": start, "end": end}}]},
               "livemode": mode == "live"}
        w["invoices"][inv["id"]] = inv
        return inv

    def _world_of(self, table: str, oid: str) -> Tuple[str, Dict[str, Any]]:
        for mode, w in self.worlds.items():
            if oid in w[table]:
                return mode, w
        raise KeyError(oid)

    def renew(self, sub_id: str, pay: bool = True) -> Dict[str, Any]:
        """The trial ends, or a period rolls over: charge the card."""
        with self.lock:
            mode, w = self._world_of("subscriptions", sub_id)
            sub = w["subscriptions"][sub_id]
            price = sub["items"]["data"][0]["price"]
            now = int(time.time())
            period = 365 * DAY if price["recurring"]["interval"] == "year" else 30 * DAY
            ok = pay and sub.get("_card", True)
            if ok:
                sub.update(status="active", current_period_start=now, current_period_end=now + period)
                sub["items"]["data"][0].update(current_period_start=now, current_period_end=now + period)
            else:
                sub["status"] = "past_due"
            inv = self._invoice(mode, sub, price["unit_amount"], now, now + period, paid=ok)
            self.emit(mode, "customer.subscription.updated", sub)
            self.emit(mode, "invoice.paid" if ok else "invoice.payment_failed", inv)
            return sub

    def cancel_at_end(self, sub_id: str, on: bool = True) -> Dict[str, Any]:
        with self.lock:
            mode, w = self._world_of("subscriptions", sub_id)
            sub = w["subscriptions"][sub_id]
            sub["cancel_at_period_end"] = on
            self.emit(mode, "customer.subscription.updated", sub)
            return sub

    def end(self, sub_id: str) -> Dict[str, Any]:
        with self.lock:
            mode, w = self._world_of("subscriptions", sub_id)
            sub = w["subscriptions"][sub_id]
            now = int(time.time())
            sub.update(status="canceled", ended_at=now, canceled_at=now)
            self.emit(mode, "customer.subscription.deleted", sub)
            return sub

    def expire(self, session_id: str) -> None:
        with self.lock:
            mode, w = self._world_of("sessions", session_id)
            cs = w["sessions"][session_id]
            cs["status"] = "expired"
            self.emit(mode, "checkout.session.expired", self._public(cs))

    # -------------------------------------------------------------- events
    def emit(self, mode: str, kind: str, obj: Dict[str, Any]) -> Dict[str, Any]:
        event = {"id": self._id("evt", mode), "object": "event", "type": kind,
                 "api_version": "2024-06-20", "created": int(time.time()),
                 "livemode": mode == "live",
                 "data": {"object": self._public(json.loads(json.dumps(obj)))}}
        self.worlds[mode]["events"][event["id"]] = event
        targets = [e for e in self.worlds[mode]["endpoints"].values()
                   if e.get("status") == "enabled" and (kind in e["enabled_events"] or "*" in e["enabled_events"])]
        if self.deliver and targets:
            with self.lock:
                self.inflight += 1
            threading.Thread(target=self._post_all, args=(event, targets), daemon=True).start()
        return event

    def _post_all(self, event: Dict[str, Any], targets: List[Dict[str, Any]]) -> None:
        try:
            time.sleep(self.delay)
            for endpoint in targets:
                self.send(event, endpoint["url"], endpoint["secret"])
        finally:
            with self.lock:
                self.inflight -= 1

    def settle(self, timeout: float = 10.0) -> bool:
        """Wait until every event sent so far has been delivered."""
        end = time.time() + timeout
        while time.time() < end:
            with self.lock:
                if self.inflight <= 0:
                    return True
            time.sleep(0.02)
        return False

    def send(self, event: Dict[str, Any], url: str, secret: str) -> int:
        payload = json.dumps(event).encode()
        t = str(int(time.time()))
        sig = hmac.new(secret.encode(), t.encode() + b"." + payload, hashlib.sha256).hexdigest()
        req = Request(url, data=payload, method="POST", headers={
            "Content-Type": "application/json", "Stripe-Signature": "t=%s,v1=%s" % (t, sig),
            "User-Agent": "Stripe/1.0 (+https://stripe.com/docs/webhooks)"})
        try:
            with urlopen(req, timeout=10) as resp:
                status = resp.status
        except Exception as exc:  # an HTTPError carries the status
            status = getattr(exc, "code", 0) or 0
        self.delivered.append({"type": event["type"], "url": url, "status": status})
        return status

    # --------------------------------------------------------------- pages
    def page(self, method: str, path: str, raw: bytes) -> Tuple[int, str, Dict[str, str]]:
        """The pretend checkout and portal pages."""
        path, _, query = path.partition("?")
        parts = path.strip("/").split("/")
        if parts[:2] == ["c", "pay"] and len(parts) >= 3:
            sid = parts[2]
            try:
                mode, w = self._world_of("sessions", sid)
            except KeyError:
                return 404, "<h1>No such checkout</h1>", {}
            cs = w["sessions"][sid]
            if method == "POST":
                self.complete(sid)
                back = str(cs["success_url"] or "/").replace("{CHECKOUT_SESSION_ID}", sid)
                return 303, "", {"Location": back}
            p = cs["_params"]
            price = w["prices"][p["line_items"][0]["price"]]
            trial = (p.get("subscription_data") or {}).get("trial_period_days")
            note = ((p.get("custom_text") or {}).get("submit") or {}).get("message", "")
            amount = "%s %.2f / %s" % (price["currency"].upper(), price["unit_amount"] / 100.0,
                                       price["recurring"]["interval"])
            html = (
                "<!doctype html><meta charset=utf-8><title>Fake Stripe Checkout</title>"
                "<body style='font:15px system-ui;max-width:440px;margin:40px auto;padding:0 16px'>"
                "<p style='color:#635bff;font-weight:700'>FAKE STRIPE &middot; %s mode</p>"
                "<h1 style='font-size:22px'>%s</h1>%s"
                "<p style='font-size:12px;color:#555'>%s</p>"
                "<form method=post><input readonly value='4242 4242 4242 4242' style='width:100%%;padding:8px'>"
                "<button id=pay style='margin-top:12px;width:100%%;padding:12px;background:#635bff;color:#fff;"
                "border:0;border-radius:6px;font-weight:700'>%s</button></form>"
                "<p><a href='%s'>Back</a></p>"
                % (mode, amount, "<p><b>%s-day free trial</b></p>" % trial if trial else "",
                   note.replace("<", "&lt;"), "Start trial" if trial else "Subscribe",
                   (cs["cancel_url"] or "/").replace("'", "%27")))
            return 200, html, {}
        if parts[:2] == ["p", "session"]:
            back = query.split("back=", 1)[1] if "back=" in query else "/"
            return 200, ("<!doctype html><title>Fake portal</title><h1>Fake customer portal</h1>"
                         "<a id=back href='%s'>Return</a>" % back.replace("'", "%27")), {}
        if parts[:2] == ["p", "invoice"]:
            return 200, "<!doctype html><title>Invoice</title><h1>Fake invoice</h1>", {}
        return 404, "<h1>Not here</h1>", {}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--port", type=int, default=12111)
    args = parser.parse_args()
    fake = FakeStripe()
    print("fake Stripe at %s (Ctrl+C to stop)" % fake.start(args.port))
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        fake.stop()


if __name__ == "__main__":
    main()
