# strip26 (Marcelo 2026-12-10), on strip25: the motor (20 mm tall, in from the back) didn't go in: the tunnel floor's
# underside was 1 mm lower behind the motor (way in 18.8 mm). Only motor_box changes:
# 1. One flat underside from the motor wall (x 937) to the back end (x 985.8), z -19.3, 20.2 mm over the box's bottom;
#    only the boss round gear 4's pin still hangs below it.
# 2. The bump behind the motor is 3 times higher (0.36 -> 1.08).
# Usage: blender -b work/strip25.blend -P scripts/strip26.py -- work/strip26.blend
import sys, os, bpy, bmesh, numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checkstl

MM = 0.001
OUT = sys.argv[sys.argv.index('--') + 1]
TOP, FLOOR = -19.3, -39.5
mb = bpy.data.objects['motor_box']


def obj(bm):
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); return o


def cuboid(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM))
                        @ Matrix.Diagonal(((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM, 1)))
    return obj(bm)


def boolean(target, tool, op):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = tool; m.solver = 'EXACT'; m.use_self = True
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(tool)


# 1. the flat underside
cut = cuboid(937.0, 987.0, 83.0, 104.0, -20.6, TOP)
boolean(cut, cuboid(930.0, 941.33, 91.2, 95.6, -22.0, -19.0), 'DIFFERENCE')      # gear 4's pin boss stays
boolean(mb, cut, 'DIFFERENCE')

# 2. the bump: steep in front (against the motor), a ramp behind for the motor to ride over
HIGH = 3 * 0.36
prof = [(964.25, FLOOR - 0.3), (964.25, FLOOR + HIGH), (964.75, FLOOR + HIGH), (965.95, FLOOR), (965.95, FLOOR - 0.3)]
bm = bmesh.new()
a, b = ([bm.verts.new((x * MM, y * MM, z * MM)) for x, z in prof] for y in (88.0, 98.8))
bm.faces.new(a); bm.faces.new(b[::-1])
for i in range(5): bm.faces.new((a[i], b[i], b[(i + 1) % 5], a[(i + 1) % 5]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
boolean(mb, obj(bm), 'UNION')

# boolean boxes have no material: their faces go to the part's own colour
empty = {i for i, s in enumerate(mb.material_slots) if s.material is None}
keep = min(set(range(len(mb.material_slots))) - empty)
for p in mb.data.polygons:
    if p.material_index in empty: p.material_index = keep
bpy.context.view_layer.objects.active = mb
for i in sorted(empty, reverse=True):
    mb.active_material_index = i; bpy.ops.object.material_slot_remove()

me = mb.data; me.calc_loop_triangles()
T = np.array([[tuple(mb.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
bm = bmesh.new(); bm.from_mesh(me); opn = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
print('S26 motor_box: thinner than %.1f mm: %.1f mm2, open edges %d' % (checkstl.THIN, checkstl.thin_area(T), opn))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S26 saved', OUT)
