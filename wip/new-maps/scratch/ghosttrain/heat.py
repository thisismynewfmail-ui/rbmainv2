# prints the land's heights on a coarse grid
import os, sys
sys.path.insert(0, '.')
os.environ['BLOCKHAVEN_ONLY_AREAS'] = 'ghosttrain'
import app.game.maps.events.rail_rivals.ghosttrain as g
g.KEEP.clear(); g.BASES.clear(); g.RIGS.clear(); g.PADS.clear()
land = g._land()
step = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0
print('      ' + ' '.join('%4d' % x for x in range(-390, 400, int(step))))
z = -246.0
while z <= 250:
    row = []
    x = -390.0
    while x < 400:
        i = int((x - land.x0) // land.cell); j = int((z - land.z0) // land.cell)
        row.append('  ..' if land.hole[j][i] else '%4d' % round(land.top(i, j)))
        x += step
    print('%5d ' % z + ' '.join(row))
    z += step / 2
