# strip22 (Marcelo 2026-12-05), on strip21: after the second test print (v10).
# 1. The motor didn't fit: the box top was 1 mm thicker, now 0.5 (z -19.8..-18.3) over the motor
#    (x 941.3-967, the motor space; x 935.5-941 is the solid back plate and is left alone).
# 2. The front panel cracked along its lines: 1 mm thicker, x 926.7-929.0 (2.3 mm), forward, so the gear side
#    keeps its room for the hubs. Every hole through it is cut again (pins, pillars, the U, the lid screw).
# 3. The panel and its top are one piece, 17 wide: the riser and the L over the lid are now y 84.9-101.9 (0.2 off
#    the fan housing's and lid's front lip at x 928.6), and two ribs (4 x 4 mm, 1.5 wide, at the sides, clear of gear 6) brace the inside of the L.
# The lid printing open side up is plates.py's PLATE_DOWN, not here.
# Prints thin walls and open edges of the designed parts, clashes, and saves a copy.
# Usage: blender -b work/strip21.blend -P scripts/strip22.py -- work/strip22.blend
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

# ---------- motor box: top 0.5 mm thicker than strip20, not 1 ----------
boolean(mb, cuboid(941.3, 967.0, 85.7, 101.1, -20.3, -19.8), 'DIFFERENCE')   # not into the back plate: a hidden slot

# ---------- front panel ----------
boolean(gp, cuboid(F0, GP[0] + 0.05, W0, W1, -55.5, -17.2), 'UNION')          # 1 mm thicker, forward
boolean(gp, cuboid(F0, GP[1], W0, W1, -21.4, 0.6), 'UNION')                   # riser, full width
boolean(gp, cuboid(F0, 941.0, W0, W1, -1.42, 0.6), 'UNION')                   # L over the lid, full width
for y0, y1 in ((W0, W0 + 1.5), (W1 - 1.5, W1)):                                # ribs inside the L
    boolean(gp, rib(GP[1] - 0.05, GP[1] + 4.0, -1.37, -5.4, y0, y1), 'UNION')
boolean(gp, cuboid(F0 - 0.2, GP[1] + 0.2, ROD_Y - 1.0, ROD_Y + 1.0, -56.0, ROD_Z), 'DIFFERENCE')   # the U
boolean(gp, cyl_x(F0 - 0.2, GP[1] + 0.2, (ROD_Y, ROD_Z), 2.0), 'DIFFERENCE')
for yz in PILLARS:
    boolean(gp, cyl_x(F0 - 0.5, GP[1] + 0.5, yz, 2.2), 'DIFFERENCE')
for z in (A_Z, PIN_Z):                                                         # pin holes: blind from 926.3
    boolean(gp, cyl_x(926.3, GP[1] + 0.05, (Y0, z), 2.0), 'DIFFERENCE')
boolean(gp, cyl_z(-1.6, 0.8, LID_SCREW, 2.2), 'DIFFERENCE')                    # third screw
boolean(gp, cyl_x(928.7, GP[1] + 0.1, FAN_YZ, 7.2), 'DIFFERENCE')              # room for gear 6's face, again
boolean(gp, cyl_x(927.85, GP[1] + 0.1, FAN_YZ, 1.7), 'DIFFERENCE')             # fan shaft's pot, again
boolean(gp, cuboid(928.4, GP[1] + 0.1, 83.0, 104.0, -16.05, -7.8), 'DIFFERENCE')   # 0.2 off the housing's and lid's front lip
bpy.context.view_layer.update()

# ---------- checks ----------
for o in (mb, gp, fh, lid):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    T = np.array([[tuple(o.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
    bm = bmesh.new(); bm.from_mesh(o.data); opn = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print('S22 %s: thinner than %.1f mm: %.1f mm2, open edges %d' % (o.name, checkstl.THIN, checkstl.thin_area(T), opn))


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
            print('S22 clash: %s cuts into %s' % (a.name, b.name))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S22 saved', OUT)
