"""Game host process.

One host process per world.  It owns every running instance of that world,
runs the simulation, and speaks websocket to players whose connections the
main web server reverse proxies in.  Splitting the hosts into their own
processes keeps the simulation off the web server's GIL, so a busy match never
slows the website down.

Run directly::

    python3 -m app.game.host --world capture_the_flag --port 8991 --web-port 8972
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import socket
import socketserver
import sys
import threading
import time
import traceback
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

if __package__ in (None, ""):  # allow "python3 app/game/host.py"
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))))

from app import config, security
from app.game import protocol
from app.game.instance import GameInstance, TICK_DT
from app.game.maps import cache as map_cache
from app.models import worlds as world_registry

WORLD_CLASSES = {}


def load_world_class(world_id: str):
    if world_id in WORLD_CLASSES:
        return WORLD_CLASSES[world_id]
    if world_id == "capture_the_flag":
        from app.game.worlds.capture_the_flag import CaptureTheFlag as cls
    elif world_id == "fortress_team_2":
        from app.game.worlds.fortress_team2 import FortressTeam2 as cls
    elif world_id == "blackout_relay":
        from app.game.worlds.blackout_relay import BlackoutRelay as cls
    elif world_id == "burger_tycoon":
        from app.game.worlds.burger_tycoon import BurgerTycoon as cls
    elif world_id == "last_light":
        from app.game.worlds.last_light import LastLight as cls
    else:
        # an event world names its own module; the class is the module's
        # WORLD_CLASS (app/game/worlds/arena.py)
        world = world_registry.get_any(world_id)
        path = (world or {}).get("cls")
        if not path:
            raise SystemExit("unknown world %r" % world_id)
        import importlib
        cls = getattr(importlib.import_module(path), "WORLD_CLASS")
    WORLD_CLASSES[world_id] = cls
    return cls


# How often every connection is pinged at the websocket level (see keepalive).
KEEPALIVE_SECONDS = 10.0


def expand_avatar(avatar: Dict[str, Any]) -> Dict[str, Any]:
    """The join ticket carries the avatar by reference (item ids, the badge's
    id and level) because it rides in the socket URL; the models are rebuilt
    here from the same catalogue the web server uses (avatars.expand)."""
    try:
        from app.models import avatars as avatar_models
        return avatar_models.expand(avatar)
    except Exception:
        if config.DEBUG:
            traceback.print_exc()
        return avatar


class GameHost:
    def __init__(self, world_id: str, port: int, web_port: int):
        self.world_id = world_id
        self.world = world_registry.get(world_id)
        if self.world is None:
            raise SystemExit("no such world: %s" % world_id)
        self.port = port
        self.web_port = web_port
        self.cls = load_world_class(world_id)
        self.map = map_cache.load(world_id, self.cls.build_map)
        self.instances: List[GameInstance] = []
        self.lock = threading.RLock()
        self.next_instance_id = 1
        self.started = time.time()
        self.tick_ms = 0.0
        self.reports: List[Dict[str, Any]] = []
        self.report_lock = threading.Lock()
        # badge stats counted since the last heartbeat, (uid, stat, mode) -> n
        self.badge_tally: Dict[Any, int] = {}
        self.running = True
        self.connections = 0
        # --- bots ------------------------------------------------------
        # The settings the web server's Bots Zone pushes down (heartbeat
        # replies carry them), the walkable graph of this map (built on a
        # background thread the first time a bot needs it), sleeping rounds
        # waiting to be handed back, and bots that left on their own.
        self.bot_cfg: Dict[str, Any] = {}
        self.bot_cfg_version = -1
        self.sleepers: List[Dict[str, Any]] = []
        self.bots_left: List[Dict[str, Any]] = []
        self.chat_reports: List[Dict[str, Any]] = []
        self._beat = threading.Event()
        self._last_early_beat = 0.0
        self.nav = None
        try:
            from app.game.bots import nav as nav_module
            colliders = nav_module.walkable_colliders(
                self.map, GameInstance._build_colliders(self.map))
            self.nav = nav_module.for_map(self.world_id, self.map, colliders)
        except Exception:
            if config.DEBUG:
                traceback.print_exc()
        self.ensure_instance()

    # ------------------------------------------------------------ instances
    def ensure_instance(self, inst_id: Optional[int] = None, area: str = "") -> GameInstance:
        """Open a round.  ``area`` is the map it opens on, when a join asked
        for one (the map the join shuffle landed on); otherwise the world
        picks, as it always has."""
        with self.lock:
            if inst_id is None or self.find_instance(inst_id) is not None:
                inst_id = self.next_instance_id
                while self.find_instance(inst_id) is not None:
                    inst_id += 1
            self._first_area = area or ""
            try:
                instance = self.cls(self, self.world, inst_id, self.map)
            finally:
                self._first_area = ""
            self.next_instance_id = max(self.next_instance_id, inst_id + 1)
            self.instances.append(instance)
            return instance

    def first_area(self) -> str:
        """The map the round being opened right now should start on, if a
        join asked for one ("" to let the world pick)."""
        return getattr(self, "_first_area", "") or ""

    def find_instance(self, inst_id: int) -> Optional[GameInstance]:
        for instance in self.instances:
            if instance.instance_id == inst_id:
                return instance
        return None

    def pick_instance(self, prefer: Optional[int] = None, pin: bool = False,
                      area: str = "") -> GameInstance:
        """The round a joining player goes into: the one they asked for if it
        has room (or bots to make room), else the first with room, else a new
        one.  ``pin`` -- an admin joining a particular round from the
        dashboard -- seats them in it even when it is full of people."""
        with self.lock:
            if prefer:
                instance = self.find_instance(prefer)
                if instance is not None:
                    if not instance.is_full():
                        return instance
                    # full, but some of it is bots: one of them heads off
                    if instance.bots is not None and instance.bots.brains:
                        brain = next(iter(instance.bots.brains.values()))
                        self.bots_left.append({"uid": brain.uid,
                                               "inst": instance.instance_id})
                        instance.bots.remove(brain.uid, say_bye=False)
                        return instance
                    if pin:
                        return instance
                else:
                    # the web server chose this number for a fresh round (and,
                    # from the join shuffle, the map to open it on)
                    return self.ensure_instance(prefer, area=area)
            for instance in self.instances:
                if not instance.is_full():
                    return instance
        return self.ensure_instance()

    def cull_instances(self) -> None:
        with self.lock:
            if len(self.instances) <= 1:
                return
            keep: List[GameInstance] = []
            for instance in self.instances:
                if instance.is_empty() and len(keep) + 1 < len(self.instances):
                    continue
                keep.append(instance)
            if not keep:
                keep = self.instances[:1]
            if len(keep) != len(self.instances):
                self.instances = keep or self.instances[:1]

    def drop_user(self, user_id: int, reason: str = "", kind: str = "") -> int:
        """Pull one account out of every instance this host is running."""
        if user_id <= 0:
            return 0
        with self.lock:
            instances = list(self.instances)
        dropped = 0
        for instance in instances:
            try:
                dropped += instance.drop_user(user_id, reason, kind=kind)
            except Exception:
                if config.DEBUG:
                    traceback.print_exc()
        return dropped

    # ---------------------------------------------------------------- ticks
    def tick_loop(self) -> None:
        next_tick = time.monotonic()
        cull_at = time.monotonic() + 30.0
        sleep_check = time.monotonic() + 1.0
        ping_at = time.monotonic() + KEEPALIVE_SECONDS
        while self.running:
            started = time.monotonic()
            with self.lock:
                instances = list(self.instances)
            for instance in instances:
                try:
                    instance.tick()
                except Exception:
                    traceback.print_exc()
            self.tick_ms = (time.monotonic() - started) * 1000.0
            if time.monotonic() > sleep_check:
                sleep_check = time.monotonic() + 1.0
                self.check_sleepers()
            if time.monotonic() > cull_at:
                cull_at = time.monotonic() + 30.0
                self.cull_instances()
            if time.monotonic() > ping_at:
                ping_at = time.monotonic() + KEEPALIVE_SECONDS
                self.keepalive(instances)
            next_tick += TICK_DT
            delay = next_tick - time.monotonic()
            if delay < -0.25:
                next_tick = time.monotonic()
                delay = 0
            if delay > 0:
                time.sleep(delay)

    def keepalive(self, instances: List[GameInstance]) -> None:
        """A websocket ping to every connection.  The browser answers it
        itself -- no page script involved -- so a player whose tab is in the
        background (where the page's own 2.5-second ping is throttled down to
        once a minute) still shows as connected, and is not dropped for being
        silent while they look at something else.  The send is queued, so
        this costs the tick nothing."""
        for instance in instances:
            for player in list(instance.players.values()):
                ws = player.ws
                if ws is not None and not getattr(ws, "closed", True):
                    try:
                        ws.ping()
                    except Exception:
                        pass

    # -------------------------------------------------------------- reports
    def report_visit(self, instance: GameInstance, player) -> None:
        self.queue_report({"kind": "visit", "world": self.world_id,
                           "user_id": player.user_id,
                           "seconds": int(time.monotonic() - player.joined_at)})

    def report_player(self, instance: GameInstance, player,
                      final: bool = False) -> None:
        # Kills on the record are players only: an infected cut down in Last
        # Light is booked as a zkill.  The session counters (pk, zk, pd)
        # start at nought for everybody, a bot woken mid-round included, and
        # survive the round resets that clear the scoreboard.
        kills, zkills, deaths, score = player.pk, player.zk, player.pd, player.score
        if player.brain is not None:
            # a woken bot arrived with a score line the director has already
            # booked: only what it did in this live stretch is new
            score = player.brain.stats_delta()[2]
        if player.flags.get("off_record"):
            # the Admin Tools came out this session (app/game/admin_tools.py):
            # the time spent counts, the kills and the score don't
            kills = zkills = deaths = score = 0
        self.queue_report({
            "kind": "stats", "world": self.world_id,
            "user_id": player.user_id, "kills": kills, "zkills": zkills,
            "deaths": deaths, "score": score,
            "playtime": int(player.playtime), "final": bool(final),
        })

    def report_round(self, instance: GameInstance, player, won: bool) -> None:
        if getattr(player, "flags", {}).get("off_record"):
            return              # the Admin Tools came out this session
        self.queue_report({"kind": "round", "world": self.world_id,
                           "user_id": player.user_id, "won": bool(won)})

    def report_badge(self, player, stat: str, amount: int = 1,
                     mode: str = "add") -> None:
        """Count towards a badge (app/models/badges.py).

        Tallied here and sent with the next heartbeat as one report per
        player, so forty kills in a wave are one row update on the web
        server rather than forty.  ``mode`` is ``add`` for a running count
        and ``max`` for a best-ever (the highest wave cleared)."""
        uid = int(getattr(player, "user_id", 0) or 0)
        if uid <= 0 or not stat or amount <= 0:
            return
        if getattr(player, "flags", {}).get("off_record"):
            return              # the Admin Tools came out this session
        key = (uid, stat, mode)
        with self.report_lock:
            if mode == "max":
                self.badge_tally[key] = max(self.badge_tally.get(key, 0), int(amount))
            else:
                self.badge_tally[key] = self.badge_tally.get(key, 0) + int(amount)

    def _drain_badges(self) -> List[Dict[str, Any]]:
        """The tally as reports; called with ``report_lock`` held."""
        tally, self.badge_tally = self.badge_tally, {}
        grouped: Dict[int, List[List[Any]]] = {}
        for (uid, stat, mode), amount in tally.items():
            grouped.setdefault(uid, []).append([stat, amount, mode])
        return [{"kind": "badges", "world": self.world_id, "user_id": uid,
                 "stats": stats} for uid, stats in grouped.items()]

    def announce_badges(self, events: List[Dict[str, Any]]) -> None:
        """Level-ups the web server worked out from our reports: a toast for
        the player who earned it and a line in the chat for everyone else."""
        with self.lock:
            instances = list(self.instances)
        for event in events or []:
            try:
                uid = int(event.get("uid", 0) or 0)
            except (TypeError, ValueError):
                continue
            for instance in instances:
                with instance.lock:
                    for player in list(instance.players.values()):
                        if player.user_id != uid:
                            continue
                        message = {"t": "badge"}
                        for key in ("id", "name", "level", "tier", "tier_label",
                                    "color", "glow", "rank", "emblem", "family",
                                    "first", "value", "title"):
                            message[key] = event.get(key)
                        player.send(message)
                        verb = "earned" if event.get("first") else "levelled up"
                        instance.system_message(
                            "%s %s the %s badge -- %s %s!" % (
                                player.username, verb, event.get("name", ""),
                                event.get("tier_label", ""), event.get("rank", "")))

    def queue_report(self, payload: Dict[str, Any]) -> None:
        with self.report_lock:
            self.reports.append(payload)
            del self.reports[:-400]

    def heartbeat_loop(self) -> None:
        while self.running:
            self._beat.wait(2.5)
            self._beat.clear()
            try:
                self.send_heartbeat()
            except Exception:
                if config.DEBUG:
                    traceback.print_exc()

    def wake_heartbeat(self) -> None:
        """Send the next heartbeat now (a person spoke to a bot, say), but
        never more than a few times a second."""
        moment = time.monotonic()
        if moment - self._last_early_beat > 0.4:
            self._last_early_beat = moment
            self._beat.set()

    def send_heartbeat(self) -> None:
        with self.lock:
            instances = [i.describe() for i in self.instances]
            chat = []
            for instance in self.instances:
                if instance.bots is not None:
                    with instance.lock:
                        report = instance.bots.chat_report()
                    if report:
                        chat.append(report)
        with self.report_lock:
            reports = self.reports + self._drain_badges()
            self.reports = []
            sleepers, self.sleepers = self.sleepers, []
            left, self.bots_left = self.bots_left, []
        payload = {
            "world": self.world_id,
            "players": sum(i["count"] for i in instances),
            "instances": instances,
            "uptime": round(time.time() - self.started, 1),
            "tick_ms": round(self.tick_ms, 2),
            "pid": os.getpid(),
            "reports": reports,
            "dormant": sleepers,
            "left": left,
            "chat": chat,
            "cfg_v": self.bot_cfg_version,
            "nav": {"ready": bool(self.nav and self.nav.ready),
                    "nodes": self.nav.size if self.nav and self.nav.ready else 0,
                    "ms": round(self.nav.build_ms, 1) if self.nav else 0},
        }
        body = json.dumps(payload).encode()
        signature = security.service_signature(body)
        try:
            conn = http.client.HTTPConnection("127.0.0.1", self.web_port,
                                              timeout=6)
            conn.request("POST", "/internal/heartbeat", body, {
                "Content-Type": "application/json",
                "X-Service-Signature": signature,
            })
            response = conn.getresponse()
            answer = response.read()
            conn.close()
        except Exception:
            with self.report_lock:
                # keep the reports so the next beat can retry them
                self.reports = reports + self.reports
                self.sleepers = sleepers + self.sleepers
                self.bots_left = left + self.bots_left
            return
        try:
            reply = json.loads(answer.decode("utf-8") or "{}")
        except ValueError:
            return
        self.apply_reply(reply)

    # ------------------------------------------------------------------ bots
    def apply_reply(self, reply: Dict[str, Any]) -> None:
        """What the web server sent back with a heartbeat: settings, the
        instance numbers it has reserved, and bots arriving and leaving."""
        if isinstance(reply.get("cfg"), dict):
            self.bot_cfg = reply["cfg"]
            self.bot_cfg_version = int(reply["cfg"].get("v", -1))
        if reply.get("badges"):
            self.announce_badges(reply["badges"])
        if isinstance(reply.get("family"), dict):
            self.apply_family(reply["family"])
        reserve = int(reply.get("reserve", 0) or 0)
        if reserve:
            with self.lock:
                self.next_instance_id = max(self.next_instance_id, reserve)
        for op in reply.get("ops", []) or []:
            try:
                self.apply_op(op)
            except Exception:
                if config.DEBUG:
                    traceback.print_exc()

    def apply_family(self, family: Dict[str, Any]) -> None:
        """A child's play-time rules, from the web server: kicks for a used-up
        limit, quiet hours, a paused account or a world switched off, and the
        five- and one-minute warnings before a limit."""
        for kick in family.get("kick") or []:
            try:
                self.drop_user(int(kick.get("uid", 0) or 0),
                               str(kick.get("reason", ""))[:200], kind="family")
            except (TypeError, ValueError):
                continue
        notices = family.get("notice") or []
        if not notices:
            return
        with self.lock:
            instances = list(self.instances)
        for notice in notices:
            try:
                uid = int(notice.get("uid", 0) or 0)
            except (TypeError, ValueError):
                continue
            text = str(notice.get("text", ""))[:200]
            for instance in instances:
                for player in list(instance.players.values()):
                    if player.user_id == uid and player.brain is None:
                        player.send({"t": "chat", "kind": "system", "from": "",
                                     "id": 0, "m": "\u23f0 " + text,
                                     "at": time.time()})

    def apply_op(self, op: Dict[str, Any]) -> None:
        kind = op.get("op")
        with self.lock:
            instance = self.find_instance(int(op.get("inst", 0) or 0))
        if kind == "join":
            spec = op.get("bot") or {}
            if instance is None or instance.is_full():
                self.bots_left.append({"uid": int(spec.get("uid", 0)),
                                       "inst": int(op.get("inst", 0) or 0)})
                return
            with instance.lock:
                if instance.bots is None:
                    from app.game.bots.runner import BotRunner
                    instance.bots = BotRunner(instance)
                instance.bots.add(spec, quiet=False)
        elif kind == "leave":
            uid = int(op.get("uid", 0) or 0)
            targets = [instance] if instance is not None else list(self.instances)
            for target in targets:
                if target is not None and target.bots is not None:
                    with target.lock:
                        if target.bots.remove(uid, op.get("reason", "")):
                            break
        elif kind == "rearm":
            # a bot changed up its hotbar (the Bots Zone's "Hotbar changes"),
            # from what it owns: it swaps when it isn't fighting
            if instance is not None and instance.bots is not None:
                with instance.lock:
                    instance.bots.rearm(int(op.get("uid", 0) or 0), op.get("hotbar") or [])
        elif kind == "chat":
            if instance is not None and instance.bots is not None:
                with instance.lock:
                    instance.bots.say_for(int(op.get("uid", 0) or 0),
                                          str(op.get("text", ""))[:150],
                                          float(op.get("delay", 1.0) or 1.0),
                                          bool(op.get("team")))

    def check_sleepers(self) -> None:
        """Put rounds with bots and nobody real in them to sleep.

        After the grace period the round's state is handed to the web
        server's director, which carries on with it in closed form; the
        instance is dropped here and stops costing anything at all.
        """
        grace = float(self.bot_cfg.get("worlds_sleep_grace_seconds", 30) or 30)
        moment = time.monotonic()
        with self.lock:
            instances = list(self.instances)
        for instance in instances:
            runner = instance.bots
            if runner is None or not runner.brains:
                instance.sleep_at = 0.0
                continue
            humans = sum(1 for p in instance.players.values() if p.brain is None)
            if humans:
                instance.sleep_at = 0.0
                continue
            if not instance.sleep_at:
                instance.sleep_at = moment + grace
                continue
            if moment < instance.sleep_at:
                continue
            with instance.lock:
                snapshot = runner.sleep_snapshot()
                for brain in list(runner.brains.values()):
                    brain.p.playtime = time.monotonic() - brain.p.joined_at
                    self.report_player(instance, brain.p, final=True)
                instance.players.clear()
                runner.brains.clear()
            with self.lock:
                if instance in self.instances:
                    self.instances.remove(instance)
                if not self.instances:
                    self.ensure_instance()
            with self.report_lock:
                self.sleepers.append(snapshot)
            self.wake_heartbeat()

    def hydrate(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Wake a sleeping round, mid-flight, with its bots in it."""
        inst_id = int(message.get("inst", 0) or 0)
        if inst_id <= 0:
            return {"ok": False, "error": "no instance number"}
        if isinstance(message.get("config"), dict):
            self.bot_cfg = message["config"]
            self.bot_cfg_version = int(message["config"].get("v", -1))
        with self.lock:
            existing = self.find_instance(inst_id)
            if existing is not None and existing.players:
                return {"ok": False, "error": "instance %d is already running" % inst_id}
            if existing is not None:
                self.instances.remove(existing)
            instance = self.cls(self, self.world, inst_id, self.map)
            self.next_instance_id = max(self.next_instance_id, inst_id + 1)
            self.instances.append(instance)
        if self.nav is not None and not self.nav.ready:
            self.nav.build_async()
        from app.game.bots.runner import BotRunner
        with instance.lock:
            instance.bots = BotRunner(instance)
            instance.bots.wake(message.get("state") or {}, message.get("bots") or [])
        return {"ok": True, "inst": inst_id, "bots": len(instance.bots.brains)}

    # ---------------------------------------------------------- connections
    def handle_socket(self, sock: socket.socket, address) -> None:
        rfile = sock.makefile("rb", 65536)
        try:
            method, target, headers = protocol.read_http_request(rfile)
        except Exception:
            sock.close()
            return
        if headers.get("upgrade", "").lower() != "websocket":
            # Not an upgrade: the only other thing this port answers is the
            # signed control channel the web server uses to pull a player out
            # of a world the instant they start another session elsewhere.
            if method == "POST" and urlparse(target).path == "/control":
                self.handle_control(sock, rfile, headers)
                return
            try:
                sock.sendall(b"HTTP/1.1 400 Bad Request\r\n"
                             b"Content-Length: 0\r\n\r\n")
            finally:
                sock.close()
            return
        query = parse_qs(urlparse(target).query)
        ticket_raw = (query.get("ticket") or [""])[0]
        ticket = security.unsign(ticket_raw)
        if not ticket or ticket.get("world") != self.world_id:
            try:
                sock.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
            finally:
                sock.close()
            return
        try:
            sock.sendall(protocol.handshake_response(headers))
        except Exception:
            sock.close()
            return
        sock.settimeout(None)
        ws = protocol.WebSocket(sock, rfile)
        prefer = None
        try:
            prefer = int((query.get("instance") or ["0"])[0]) or None
        except ValueError:
            prefer = None
        # One live session per account.  The web server already asks every
        # host to drop this player before it hands out the ticket, but a
        # second window pointed at *this* world would otherwise race that
        # call, so the same rule is enforced again right here where the two
        # connections meet.
        uid = int(ticket.get("uid", 0))
        if uid > 0:
            self.drop_user(uid, "You opened this game in another window.")
        instance = self.pick_instance(prefer, pin=bool(ticket.get("pin")) and bool(ticket.get("admin")),
                                      area=str(ticket.get("area") or ""))
        player = instance.add_player(
            int(ticket.get("uid", 0)), str(ticket.get("name", "Player")),
            expand_avatar(ticket.get("avatar") or {}), ws,
            bool(ticket.get("admin")),
            # a child account's chat setting (app/family), signed with the rest
            family=ticket.get("fam") if isinstance(ticket.get("fam"), dict) else None,
            # the Admin Tools (app/game/admin_tools.py), signed with the rest
            tools=bool(ticket.get("tools")))
        self.connections += 1
        try:
            while True:
                raw = ws.recv()
                if raw is None:
                    break
                if not raw:
                    continue
                try:
                    message = json.loads(raw)
                except (ValueError, TypeError):
                    continue
                if not isinstance(message, dict):
                    continue
                try:
                    instance.handle(player, message)
                except Exception:
                    if config.DEBUG:
                        traceback.print_exc()
        except Exception:
            if config.DEBUG:
                traceback.print_exc()
        finally:
            self.connections -= 1
            instance.remove_player(player.pid)
            ws.close()

    def handle_control(self, sock: socket.socket, rfile, headers) -> None:
        """Signed localhost control channel (currently: drop a player).

        Authenticated with the same HMAC the heartbeat uses, so nothing that
        cannot already read the server secret can move players around.
        """
        status, payload = "403 Forbidden", {"ok": False}
        try:
            length = int(headers.get("content-length", "0") or 0)
        except ValueError:
            length = 0
        body = b""
        remaining = min(max(0, length), 4 * 1024 * 1024)
        while remaining > 0:
            chunk = rfile.read(remaining)
            if not chunk:
                break
            body += chunk
            remaining -= len(chunk)
        if security.check_service_signature(
                body, headers.get("x-service-signature", "")):
            try:
                message = json.loads(body.decode("utf-8"))
            except Exception:
                message = {}
            action = str(message.get("action", ""))
            if action == "drop":
                dropped = self.drop_user(int(message.get("user_id", 0) or 0),
                                         str(message.get("reason", "")))
                status, payload = "200 OK", {"ok": True, "dropped": dropped}
            elif action == "hydrate":
                try:
                    payload = self.hydrate(message)
                except Exception as exc:
                    traceback.print_exc()
                    payload = {"ok": False, "error": str(exc)}
                status = "200 OK"
            elif action == "bot_chat":
                with self.lock:
                    instance = self.find_instance(int(message.get("inst", 0) or 0))
                done = False
                if instance is not None and instance.bots is not None:
                    with instance.lock:
                        done = instance.bots.say_for(int(message.get("uid", 0) or 0),
                                                     str(message.get("text", ""))[:150],
                                                     float(message.get("delay", 1.0) or 1.0),
                                                     bool(message.get("team")))
                status, payload = "200 OK", {"ok": done}
            else:
                status, payload = "400 Bad Request", {"ok": False}
        try:
            blob = json.dumps(payload).encode()
            sock.sendall(("HTTP/1.1 %s\r\nContent-Type: application/json\r\n"
                          "Content-Length: %d\r\nConnection: close\r\n\r\n"
                          % (status, len(blob))).encode() + blob)
        except Exception:
            pass
        finally:
            try:
                sock.close()
            except OSError:
                pass

    def serve(self) -> None:
        host = self

        class Handler(socketserver.BaseRequestHandler):
            def handle(self_inner):
                try:
                    self_inner.request.settimeout(20)
                    host.handle_socket(self_inner.request,
                                       self_inner.client_address)
                except Exception:
                    if config.DEBUG:
                        traceback.print_exc()

        class Server(socketserver.ThreadingTCPServer):
            daemon_threads = True
            allow_reuse_address = True
            request_queue_size = 64

            def handle_error(self, request, client_address):
                if config.DEBUG:
                    traceback.print_exc()

        server = Server((config.INTERNAL_BIND, self.port), Handler)
        threading.Thread(target=self.tick_loop, daemon=True,
                         name="tick-%s" % self.world_id).start()
        threading.Thread(target=self.heartbeat_loop, daemon=True,
                         name="beat-%s" % self.world_id).start()
        print("[game:%s] host ready on %s:%d (pid %d)"
              % (self.world_id, config.INTERNAL_BIND, self.port, os.getpid()),
              flush=True)
        try:
            server.serve_forever(poll_interval=0.4)
        except KeyboardInterrupt:
            pass
        finally:
            self.running = False
            server.shutdown()


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="BLOCKHAVEN game host")
    parser.add_argument("--world", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--web-port", type=int, default=config.HTTP_PORT)
    args = parser.parse_args(argv)
    host = GameHost(args.world, args.port, args.web_port)
    host.serve()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
