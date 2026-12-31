import os, sys, math
sys.path.insert(0, '.')
os.environ['BLOCKHAVEN_ONLY_AREAS'] = 'ghosttrain'
import app.game.maps.events.rail_rivals.ghosttrain as g
from app.game.maps.events.rail_rivals import rails
print('TOTAL', g.TOTAL)
for f, s in g.SHELTERS:
    print('shelter', f, [round(v,1) for v in rails.at(g.LANE_A, f*g.TOTAL)])
for lane, spots in g.LEVER_SPOTS.items():
    for f, s in spots:
        print('lever', lane, f, [round(v,1) for v in rails.beside(g.LANE_OF[lane], f*g.TOTAL, s*6.5)])
from app.game.maps.events.rail_rivals.common import depot_spot
for lane, f, side, name, st, roof in g.DEPOTS:
    print('depot', name, [round(v,1) for v in depot_spot(g.LANE_OF[lane], f, side)])
