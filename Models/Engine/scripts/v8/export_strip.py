# Export every printed part of a strip file as its own STL, centred (scripts/v5/stlout.py), into a folder per
# print colour (Marcelo 2026-12-04). Printed = every mesh with faces outside the 'Not printed ...' collections.
# Colours: the new parts as Marcelo set them in strip18; the engine's own parts as the v6-v8 plates.
# Also prints, for each part, its size and how many open (non-manifold) edges it has.
# Usage: blender -b work/strip18.blend -P scripts/v8/export_strip.py -- output/strip18
import sys, os, bpy, bmesh, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v5'))
from stlout import export

COLOUR = {
    'black': ('motor_box', 'gear_plate', 'fan_housing', 'fan_housing_lid', 'rocker_cover', 'intake_manifold',
              'exhaust_manifold'),
    'red': ('cross_flow_fan', 'sump', 'fan', 'air_filter', 'oil_cap'),
    'grey': ('block', 'cylinder_head', 'flywheel', 'crank_pulley', 'alternator_pulley'),
}
OUT = sys.argv[sys.argv.index('--') + 1]
colour_of = {n: c for c, ns in COLOUR.items() for n in ns}
done = []
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.data.polygons or any(c.name.startswith('Not printed') for c in o.users_collection):
        continue
    name = o.name.split('.')[0]                       # exhaust_manifold.001 -> exhaust_manifold
    c = colour_of.get(name)
    if c is None: print('EXPORT no colour for %s, skipped' % o.name); continue
    os.makedirs(os.path.join(OUT, c), exist_ok=True)
    o.hide_set(False)
    export([o], os.path.join(OUT, c, name + '.stl'))
    bm = bmesh.new(); bm.from_mesh(o.data); open_ = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    V = np.array([o.matrix_world @ v.co for v in o.data.vertices]) * 1000
    done.append((c, name, *np.ptp(V, 0), open_))
for c, n, x, y, z, e in sorted(done):
    print('EXPORT %-5s %-18s %5.1f x %5.1f x %5.1f mm  open edges %d' % (c, n, x, y, z, e))
