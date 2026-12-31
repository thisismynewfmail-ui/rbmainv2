edits = [
# ---- the module's own words
('''**Each place has a twist** (``extra["twist"]``): the manor's thunderstorm
puts the lights out, the express goes through tunnels (dark, and anybody
on the roof is swept off), the hotel holds a masquerade (every guest in the
same mask, no names), and the liner sails into fog banks.
"""''',
'''**Each place has a twist** (``extra["twist"]``): the manor's thunderstorm
puts the lights out, the express goes through tunnels (dark, and anybody
on the roof is swept off), the hotel holds a masquerade (every guest in the
same mask, no names), and the liner sails into fog banks.  The first twelve
are written in here (``_tw_<kind>_<stage>``); a place built since brings its
own as a :class:`~app.game.worlds.whodunit_twists.Twist`, which this holds
as ``self.tw`` and asks wherever a twist can matter.
"""'''),
('''from ..instance import EYE_HEIGHT, JUMP_SPEED, MAX_HEALTH, STOW_SLOT, Player, normalise, ray_aabb
from ..maps.events import whodunit as wd_map
from .arena import NEVER, ArenaWorld
''',
'''from ..bots.detour import Detour
from ..instance import (EYE_HEIGHT, JUMP_SPEED, MAX_HEALTH, STOW_SLOT, GameInstance, Player, normalise,
                        ray_aabb)
from ..maps.events import whodunit as wd_map
from . import area_rules, whodunit_twists
from .arena import NEVER, ArenaWorld

# the twists of the places that bring files of their own
area_rules.load("whodunit")
'''),
# ---- state
('''    respawn_seconds = 6.0
    BOT_CHATTER = ["who is it", "sus", "stick together", "where is everyone", "gg", "not me",
                   "i saw nothing", "trust no one", "where's the detective", "lol"]
''',
'''    respawn_seconds = 6.0
    BOT_CHATTER = ["who is it", "sus", "stick together", "where is everyone", "gg", "not me",
                   "i saw nothing", "trust no one", "where's the detective", "lol"]
    # the twist of a place that brings its own (whodunit_twists.Twist), and
    # who is being taken for whom because of it: {pid: pid}
    tw: Optional[whodunit_twists.Twist] = None
    faces: Dict[int, int] = {}
'''),
('''        self.marks: Dict[str, List[Dict[str, Any]]] = {}
        self.caught_by = ""
        self.step_at: Dict[int, float] = {}

    def round_setup(self) -> None:
''',
'''        self.marks: Dict[str, List[Dict[str, Any]]] = {}
        self.caught_by = ""
        self.step_at: Dict[int, float] = {}
        self.tw = None
        self.faces = {}
        self.face_names: Dict[int, str] = {}
        self.faces_what = "both"
        self.faces_since = 0.0
        # the bots' graph with the switched solids' spots left out, once a
        # place has switched one (app/game/bots/detour.py)
        self.detour: Optional[Detour] = None
        self.solid_nodes: Dict[Tuple[str, str], Tuple[set, set]] = {}
        self.walk_all: Optional[bytearray] = None
        self.walk_now: Optional[bytearray] = None
        self.cut_rooms: Dict[str, set] = {}      # place -> rooms its solids have cut off
        self.twists_seen: Dict[str, int] = {}    # kind -> how many times it has come round
        self.look_for_bodies = 0.0

    def round_setup(self) -> None:
'''),
('''        if self.twist.get("on"):
            # a case that ended with the twist on: undo it (doors, cells)
            self._twist_hook("end", engine.now())
        kind = str(extra.get("twist") or "")
        self.twist = {"kind": kind, "on": False, "until": 0.0, "next": NEVER, "warn": 0.0}
        self.tws = {}                       # the twist's own state
        self._twist_hook("reset")
''',
'''        if self.twist.get("on"):
            # a case that ended with the twist on: undo it (doors, cells)
            self._twist_hook("end", engine.now())
        self.set_faces({})
        self._solids_home()
        kind = str(extra.get("twist") or "")
        self.twist = {"kind": kind, "on": False, "until": 0.0, "next": NEVER, "warn": 0.0}
        self.tws = {}                       # the twist's own state
        self.tw = whodunit_twists.make(self, kind)
        if self.tw is not None:
            self.tw.area, self.tw.extra, self.tw.points = area, extra, self.marks
            self.tw.setup(area, extra, self.marks)
        self._twist_hook("reset")
'''),
('''        for key in ("wd_mind", "wd_stab_at", "wd_throw_at", "wd_clues", "wd_knife_out"):
            player.extra.pop(key, None)
''',
'''        for key in ("wd_mind", "wd_stab_at", "wd_throw_at", "wd_clues", "wd_knife_out", "wd_held",
                    "wd_carried", "act", "act_spent"):
            player.extra.pop(key, None)
'''),
('''        if self.gun is not None:
            player.send({"t": "wdx", "k": "gun", "p": self.gun["p"], "late": 1})
''',
'''        if self.gun is not None:
            player.send({"t": "wdx", "k": "gun", "p": self.gun["p"], "late": 1})
'''),
]
