"""A bench for the plug-in: bots, one person with a pretend browser on the end of a slow line."""
import math, os, random, sys
sys.path.insert(0, os.getcwd())
os.environ["BLOCKHAVEN_ONLY_AREAS"] = "golem"
sys.argv = [sys.argv[0]]
import tools.bottests as bottests
import tools.eventtests as et
bottests.isolate()
import app.game.instance as engine
from app.game.bots.runner import BotRunner

class Browser:
    """What a person's client does with the messages that matter here, ``lag`` seconds behind each way."""
    def __init__(self, clock, lag=0.12):
        self.clock, self.lag, self.inbox, self.outbox, self.log = clock, lag, [], [], []
        self.pos = [0.0, 0.0, 0.0]; self.me = {}; self.walk = None; self.last_frame = 0; self.jumps = []
    def send_json(self, m):
        self.log.append((self.clock.t, m)); self.inbox.append((self.clock.t + self.lag, m))
    def close(self): pass
    def run(self, inst, player, dt):
        for at, m in [x for x in self.inbox if x[0] <= self.clock.t]:
            if m["t"] in ("correct", "spawn"): self.jumps.append((self.clock.t, m["t"], list(m["p"]))); self.pos = list(m["p"])
            elif m["t"] == "ame": self.me = m
        self.inbox = [x for x in self.inbox if x[0] > self.clock.t]
        if self.walk and not self.me.get("held") and not self.me.get("out"):
            d = [self.walk[0] - self.pos[0], self.walk[2] - self.pos[2]]; n = math.hypot(*d) or 1
            step = min(n, 22.0 * self.me.get("pace", 1.0) * dt)
            self.pos = [self.pos[0] + d[0] / n * step, self.pos[1], self.pos[2] + d[1] / n * step]
        self.outbox.append((self.clock.t + self.lag, {"t": "in", "p": list(self.pos), "v": [0, 0, 0], "y": 0.0, "pi": 0.0, "a": "idle", "g": 1}))
        for at, m in [x for x in self.outbox if x[0] <= self.clock.t]: inst.handle(player, m)
        self.outbox = [x for x in self.outbox if x[0] > self.clock.t]

def bench(bots=8, seed=5):
    clock = et.Clock(); et._patch(clock)
    host = bottests.FakeHost("whodunit"); host.bot_cfg["near_radius"] = 5000
    inst = host.cls(host, host.world, 7, host.map)
    rng = random.Random(seed)
    inst.bots = BotRunner(inst)
    specs = [bottests._spec(500 + i, rng, "ffa") for i in range(bots)]
    inst.bots.wake({"mode": inst.mode, "round": 1, "between": True}, specs)
    web = Browser(clock)
    person = inst.add_player(1, "Fox", {"hotbar": []}, web)
    def tick(n=1):
        for _ in range(n):
            clock.t += engine.TICK_DT
            person.last_message = clock.t
            web.run(inst, person, engine.TICK_DT)
            inst.tick()
    return inst, person, web, tick, clock
