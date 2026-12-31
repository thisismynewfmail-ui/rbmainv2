"""One sha1 per Sky Sprint course over everything its build produces."""
import hashlib, json, os, sys
sys.path.insert(0, os.getcwd())
from app.game.maps.events import sky_sprint
data = sky_sprint.build()
parts = data["parts"]
for area in data["markers"]["areas"]:
    lo, hi = area["parts"]
    record = {k: v for k, v in area.items() if k != "parts"}
    text = json.dumps([parts[lo:hi], record], sort_keys=True, default=str)
    print(area["id"], hashlib.sha1(text.encode()).hexdigest(), hi - lo)
