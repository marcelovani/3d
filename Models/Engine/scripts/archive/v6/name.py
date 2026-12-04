# v6: give the pieces of Marcelo's strip10 their part names and print colours (colours.py), and save as a
# new file. Numbers are the ones in images/v6-source-pieces.png. Collections are left as they are.
# Usage: blender -b work/strip10.blend -P scripts/archive/v6/name.py -- work/strip11.blend
import sys, os
OUT = sys.argv[sys.argv.index('--') + 1]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import bpy, colours

NAME = {
    'mesh83': 'oil_cap',               # 1
    'mesh22.007': 'air_filter',        # 2
    'mesh40': 'rocker_cover',          # 3
    'mesh70.007': 'intake_manifold',   # 4, with the carburettor
    'mesh16': 'cylinder_head',         # 5
    'mesh0': 'exhaust_manifold',       # 6
    'mesh17': 'fan',                   # 7
    'mesh120': 'alternator_pulley',    # 8
    'mesh120.001': 'block',            # 9
    'mesh25': 'crank_pulley',          # 10
    'mesh115': 'flywheel',             # 11
    'mesh18': 'sump',                  # 12
}
for old, new in NAME.items():
    o = bpy.data.objects[old]; o.name = new; o.data.name = new
    assert o.name == new, 'name taken: %s -> %s' % (new, o.name)
colours.apply([bpy.data.objects[n] for n in NAME.values()], collections=False)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT)
for n in NAME.values(): print('NAMED %-18s %s' % (n, colours.colour_of(n)), flush=True)
