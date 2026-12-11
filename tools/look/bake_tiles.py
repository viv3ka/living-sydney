"""Bake a few ground tiles with the working tree's bake, for looking at a change without a full bake (about 40 s to load the
city, then seconds a tile). Writes them, encoded as the client reads them, into OUT/g/.

  .geo/venv/bin/python tools/look/bake_tiles.py OUT TX0 TX1 TY0 TY1      tiles TX0..TX1 east, TY0..TY1 north (1 km each)

Copy OUT/g/*.gz over web/public/<city>/city/g/ (the live pin untarred there) and render with tools/look/shoot.mjs. CITY picks
the city, as for the bake; its inputs must be in .geo/<city> (clone a worktree's with cp -cR)."""
import sys, os, glob
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out, tx0, tx1, ty0, ty1 = sys.argv[1], *map(int, sys.argv[2:6])
sys.argv = ['bake.py', os.path.join(root, '.geo', os.environ.get('CITY', 'sydney')), out]
sys.path.insert(0, os.path.join(root, 'tools', 'bake'))
import bake, codec   # loads the city and stops before the tile loop
for f in glob.glob(out + '/g/*'): os.remove(f)
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1): print('tile', tx, ty, bake.ground_tile(tx, ty), flush=True)
for f in glob.glob(out + '/g/*.gz'): codec.convert(f)
