"""Email to parents.  Today that is one message: the link that sets a new
password when a parent has forgotten theirs (``/parent-reset``).

The project runs on the standard library alone, so this is ``smtplib``, set
up from the environment:

    BLOCKHAVEN_SMTP_HOST      the mail server.  Unset: no email leaves this
                              machine (see the outbox, below)
    BLOCKHAVEN_SMTP_PORT      587 by default (465 for TLS from the start)
    BLOCKHAVEN_SMTP_SECURITY  starttls (the default), ssl, or none
    BLOCKHAVEN_SMTP_USER      the mail server's sign-in, when it wants one
    BLOCKHAVEN_SMTP_PASSWORD
    BLOCKHAVEN_MAIL_FROM      the From line; by default the brand, from
                              no-reply@ the site's own domain
    BLOCKHAVEN_PUBLIC_URL     the site's address for the links in an email,
                              like https://example.com.  By default the one
                              saved in the admin's Payments tab, or
                              https:// + BLOCKHAVEN_DOMAIN

A link in an email is never built from the Host header of the request that
asked for it: anybody can set that header, and a reset link that pointed at
a stranger's server would hand them the account.

Until both a mail server and the site's address are known, every message is
written to data/outbox/ instead -- one .eml file each, noted on the server
console -- which is what a development machine wants.  The pages then say
plainly that the link went to the server rather than to an inbox, instead of
promising an email that will never come (``ready``).
"""
from __future__ import annotations

import logging
import os
import re
import secrets
import smtplib
import ssl
import threading
import time
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid
from pathlib import Path
from typing import List, Optional

from .. import config

log = logging.getLogger(__name__)

URL_RE = re.compile(r"^https?://[A-Za-z0-9.-]+(:\d{1,5})?$")

# Messages still being handed to the mail server (``flush`` waits on them).
_pending: List[threading.Thread] = []
_pending_lock = threading.Lock()


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def public_url() -> str:
    """The site's own address for links in an email, or "" if unknown."""
    url = _env("BLOCKHAVEN_PUBLIC_URL")
    if not url:
        try:
            from . import billing
            url = str(billing.settings().get("public_url") or "")
        except Exception:
            url = ""
    if not url and config.DOMAIN:
        url = "https://" + config.DOMAIN
    url = url.strip().rstrip("/")
    return url if URL_RE.match(url) else ""


def ready() -> bool:
    """Will a message really be emailed?  It needs a mail server to hand it
    to and the site's address to link back to."""
    return bool(_env("BLOCKHAVEN_SMTP_HOST") and public_url())


def _domain() -> str:
    host = re.sub(r"^https?://", "", public_url()).split(":")[0]
    return host or config.DOMAIN or "localhost"


def sender() -> str:
    return _env("BLOCKHAVEN_MAIL_FROM") or formataddr(
        ("%s for families" % config.FAMILY_BRAND, "no-reply@%s" % _domain()))


def outbox() -> Path:
    return Path(config.DATA_DIR) / "outbox"


def compose(to: str, subject: str, text: str) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = sender()
    msg["To"] = to
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=_domain())
    # an automatic message: no out-of-office replies to it, please
    msg["Auto-Submitted"] = "auto-generated"
    msg.set_content(text)
    return msg


def send(to: str, subject: str, text: str, about: str = "") -> bool:
    """Send one plain-text message.

    True when it is on its way to the mail server -- in the background, so a
    slow mail server neither holds up the page nor tells anybody watching the
    clock whether the address belonged to an account; False when it went to
    the outbox instead.  ``about`` names it on the console and in the log
    (never the address itself)."""
    msg = compose(to, subject, text)
    if not ready():
        _keep(msg, about, "this server has no mail server set up")
        return False
    worker = threading.Thread(target=_deliver, args=(msg, about),
                              name="family-mail", daemon=True)
    with _pending_lock:
        _pending[:] = [t for t in _pending if t.is_alive()]
        _pending.append(worker)
    worker.start()
    return True


def _deliver(msg: EmailMessage, about: str) -> None:
    host = _env("BLOCKHAVEN_SMTP_HOST")
    try:
        port = int(_env("BLOCKHAVEN_SMTP_PORT", "0") or 0)
    except ValueError:
        port = 0
    security = _env("BLOCKHAVEN_SMTP_SECURITY").lower() or ("ssl" if port == 465 else "starttls")
    port = port or (465 if security == "ssl" else 587)
    try:
        if security == "ssl":
            server = smtplib.SMTP_SSL(host, port, timeout=20,
                                      context=ssl.create_default_context())
        else:
            server = smtplib.SMTP(host, port, timeout=20)
        with server:
            if security == "starttls":
                server.starttls(context=ssl.create_default_context())
            user = _env("BLOCKHAVEN_SMTP_USER")
            if user:
                server.login(user, os.environ.get("BLOCKHAVEN_SMTP_PASSWORD", ""))
            server.send_message(msg)
        log.info("emailed: %s", about or msg["Subject"])
    except Exception as exc:
        # kept, so whoever runs the site can still pass the message on
        log.warning("email failed (%s): %s", about or msg["Subject"], exc)
        _keep(msg, about, "the mail server refused it")


def _keep(msg: EmailMessage, about: str, why: str) -> Optional[Path]:
    """Write a message to the outbox (it holds a live link: owner-only)."""
    folder = outbox()
    name = "%s-%s.eml" % (time.strftime("%Y%m%d-%H%M%S"), secrets.token_hex(3))
    try:
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        path.write_bytes(bytes(msg))
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
    except OSError as exc:
        log.warning("could not keep an email in %s: %s", folder, exc)
        return None
    line = "%s: in data/outbox/%s (%s)" % (about or msg["Subject"], name, why)
    log.warning("email not sent -- %s", line)
    from .. import console
    console.note(line)
    return path


def flush(timeout: float = 15.0) -> None:
    """Wait for the messages still on their way to the mail server."""
    with _pending_lock:
        waiting = list(_pending)
    for worker in waiting:
        worker.join(timeout)
