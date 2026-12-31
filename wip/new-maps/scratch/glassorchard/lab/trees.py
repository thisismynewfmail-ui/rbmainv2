import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab
sys.path.insert(0, os.getcwd())
from app.game.maps.relay import glassorchard as g, kit
from app.game.maps.builder import MapBuilder
root = MapBuilder("lab")
a = kit.RelayArea(root, "lab", "lab", 0, 0, 300, 214, g.SKY, g.AMBIENT, g.GROUND)
h = kit.Half(a, 1)
hr = kit.Half(a, -1)
a.box([0, -1, 0], [400, 2, 400], "#6a4a78", studs=True)
a.box([-20, 0.1, 0], [90, 0.3, 40], "#b8486e", studs=True)
a.box([60, 0.1, 0], [60, 0.3, 40], "#4a72c8", studs=True)
a.box([0, 0.2, 26], [200, 0.4, 12], g.PALE, studs=True)
g.bubble_tree(hr, 50, 0, 0.25, 1.0, "ruby", 1)
g.bubble_tree(hr, 28, 6, 0.25, 1.15, "ruby", 2)
g.pane_tree(hr, 10, 0, 0.25, 1.0, "amber", "lime", 1)
g.icicle_tree(h, 12, 4, 0.25, 1.0, "ice", 1)
g.bubble_tree(h, 36, 0, 0.25, 1.0, "cobalt", 3)
g.pane_tree(h, 56, 4, 0.25, 1.05, "aqua", "emerald", 2)
g.icicle_tree(h, 74, -6, 0.25, 1.1, "ice", 2)
a.box([-6, 2.7, 24], [2, 5.4, 1.2], "#c4281c")
a.box([20, 2.7, 24], [2, 5.4, 1.2], "#0d69ac")
print(len(root.parts))
lab.render(root.parts, [[[0, 6, 62], [0, 9, 0], 60], [[-34, 5.4, 26], [-30, 9, 0], 70], [[46, 5.4, 26], [40, 9, 0], 70]],
           ["trees0", "trees1", "trees2"], sys.argv[1], g.SKY, g.AMBIENT)
