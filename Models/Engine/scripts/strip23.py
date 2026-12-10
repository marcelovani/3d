# strip23 (Marcelo 2026-12-05), on strip22: the air tunnel and front panel test plate.
# 1. The fan housing's e-cig coil holder is gone: its two cradles (x 953-955, 963-965) are cut down to the floor.
# 2. The lid's two rails that stuck out 6.4 mm in front of it (x 928.6-935, y 83.5-85.0 and 101.8-103.2) are cut off.
# Prints thin walls and open edges of the designed parts, clashes, and saves a copy.
# Usage: blender -b work/strip22.blend -P scripts/strip23.py -- work/strip23.blend
import sys, os, math, bpy, bmesh, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checkstl

MM = 0.001
OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects
Y0, A_Z, PIN_Z, MOT_Z, ROD_Z = 93.4, -19.4, -40.9, -29.4, -52.4   # gear 4's pin, middle pin, motor, crank rod
ROD_Y = 93.42                               # the crank rod's centre (y 92.42-94.42)
FAN_YZ = (90.4, -9.34)                      # fan shaft
W0, W1 = 84.9, 101.9                        # 17 mm wide
GP = (927.7, 929.0)                         # gear plate, front and back
PILLARS = ((87.2, MOT_Z), (99.6, MOT_Z))
MODULE = 0.5
LID_SCREW = (937.35, Y0)


def mesh_obj(bm):
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); return o


def cuboid(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM))
                        @ Matrix.Diagonal(((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM, 1)))
    return mesh_obj(bm)


def cyl_bm(x0, x1, yz, d, bm=None):
    bm = bm or bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(x1 - x0) * MM,
                          matrix=Matrix.Translation(((x0 + x1) / 2 * MM, yz[0] * MM, yz[1] * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return bm


def cyl_x(x0, x1, yz, d): return mesh_obj(cyl_bm(x0, x1, yz, d))


def cyl_z(z0, z1, xy, d):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(z1 - z0) * MM,
                          matrix=Matrix.Translation((xy[0] * MM, xy[1] * MM, (z0 + z1) / 2 * MM)))
    return mesh_obj(bm)


def boolean(target, tool, op):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = tool; m.solver = 'EXACT'
    m.use_self = target.name in ('motor_box', 'gear_plate')   # touching faces left open edges without it (fan_housing gets 3 with it)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(tool)


def set_mesh(o, bm):
    """Replace o's mesh with bm (built in world coordinates), keeping the object, its name and its place."""
    bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update()


def rib(x0, x1, z1, z0, y0, y1):
    """A triangle in x-z (right angle at (x0, z1), legs to x1 and down to z0), y0..y1 wide."""
    bm = bmesh.new()
    v = [bm.verts.new((x * MM, y * MM, z * MM)) for y in (y0, y1) for x, z in ((x0, z1), (x1, z1), (x0, z0))]
    bm.faces.new(v[:3]); bm.faces.new(v[3:])
    for a, b in ((0, 1), (1, 2), (2, 0)): bm.faces.new((v[a], v[b], v[b + 3], v[a + 3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mesh_obj(bm)


mb, fh, gp, lid = ob['motor_box'], ob['fan_housing'], ob['gear_plate'], ob['fan_housing_lid']
F0 = 926.7                                                                     # the panel's new front

fh, lid = ob['fan_housing'], ob['fan_housing_lid']

# ---------- fan housing: no coil holder ----------
for x0, x1 in ((953.0, 955.0), (963.0, 965.0)):
    boolean(fh, cuboid(x0 - 0.1, x1 + 0.1, 96.8, 101.0, -17.2, -14.0), 'DIFFERENCE')

# ---------- lid: no rails in front ----------
boolean(lid, cuboid(928.4, 935.0, 82.5, 104.5, -9.5, -7.9), 'DIFFERENCE')

# ---------- checks ----------
for o in (mb, gp, fh, lid):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    T = np.array([[tuple(o.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
    bm = bmesh.new(); bm.from_mesh(o.data); opn = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print('S23 %s: thinner than %.1f mm: %.1f mm2, open edges %d' % (o.name, checkstl.THIN, checkstl.thin_area(T), opn))


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


ok = {('motor_box', 'gear_plate'), ('motor_box', 'fan_housing'), ('fan_housing', 'motor_box'),
      ('motor_box', '130 DC motor'),   # the top now 0.9 into the model motor: the real one is 1 mm lower (Marcelo)
      ('motor_box', 'block'), ('motor_box', 'cylinder_head'),   # the scans: shape.py CLEAR_BOXES makes the room
      ('motor_box', 'fan_idler_pin_2_mm'), ('motor_box', 'middle_pin_2_mm'), ('fan_housing', 'fan_shaft_1.5_mm'),
      ('fan_housing', 'fan_housing_lid'), ('fan_housing', 'feed_tube'),
      ('gear_plate', 'motor_box'), ('gear_plate', 'fan_idler_pin_2_mm'), ('gear_plate', 'middle_pin_2_mm'),
      ('gear_plate', 'crank_rod_2_mm'),   # the U touches the rod, as asked
      ('gear_plate', 'block'), ('gear_plate', 'cylinder_head'),
      ('fan_housing_lid', 'fan_housing'), ('fan_housing_lid', 'fan_shaft_1.5_mm'), ('fan_housing_lid', 'feed_tube')}
for a in (mb, gp, fh, lid):
    ta = tree(a)
    for b in ob:
        if b.type == 'MESH' and b is not a and b.data.polygons and (a.name, b.name) not in ok and ta.overlap(tree(b)):
            print('S23 clash: %s cuts into %s' % (a.name, b.name))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S23 saved', OUT)
