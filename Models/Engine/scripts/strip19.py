# strip19 (Marcelo 2026-12-04), on strip18: fan_housing had a hair-thin strip (0.02 mm thick, 41 mm long at
# z -10.8, y 98.8) along the exhaust side between its end walls. turbo.py cuts the exhaust-side strip of the
# bottom half away from a fixed z -10.8; with the 10T fan gear the fan, and the housing round it, went 0.26 mm
# lower, so the cut stopped just short of the strip's bottom. Here the cut follows the fan: from 1.72 mm below
# its axis (where the old cut sat when the fan was at z -9.08), up to the split.
# Prints any piece of fan_housing thinner than 0.4 mm left in that strip, and saves a copy.
# Usage: blender -b work/strip18.blend -P scripts/strip19.py -- work/strip19.blend
import sys, bpy, bmesh, numpy as np
from mathutils import Matrix

MM = 0.001
H_X = (939.5, 982.0)                   # housing cavity (x), as turbo.py
STRIP_Y = (97.5, 108.0)                # the exhaust-side strip (y), as turbo.py STRIP_CUT
BELOW_AXIS = 1.72                      # mm below the fan's axis the cut starts
OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects


def cuboid(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM))
                        @ Matrix.Diagonal(((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM, 1)))
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); return o


fan = ob['cross_flow_fan']
V = np.array([fan.matrix_world @ v.co for v in fan.data.vertices]) / MM
fan_z = (V[:, 2].min() + V[:, 2].max()) / 2
h = ob['fan_housing']
c = cuboid(H_X[0], H_X[1], *STRIP_Y, fan_z - BELOW_AXIS, fan_z + 0.1)
m = h.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
bpy.context.view_layer.objects.active = h; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
print('S19 fan axis z %.2f; strip cut from z %.2f' % (fan_z, fan_z - BELOW_AXIS))

W = np.array([h.matrix_world @ v.co for v in h.data.vertices]) / MM
band = W[(W[:, 0] > H_X[0] + 3) & (W[:, 0] < H_X[1] - 3) & (W[:, 1] > STRIP_Y[0]) & (W[:, 2] > fan_z - BELOW_AXIS - 0.4)]
print('S19 fan_housing verts left in the strip band:', len(band), '' if not len(band) else 'z %.2f-%.2f' % (band[:, 2].min(), band[:, 2].max()))
bm = bmesh.new(); bm.from_mesh(h.data); print('S19 fan_housing open edges:', sum(1 for e in bm.edges if not e.is_manifold)); bm.free()

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S19 saved', OUT)
