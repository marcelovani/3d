# strip25 (Marcelo 2026-12-10), on strip24: the tunnel's floor printed too thin and broke, so the air tunnel and the
# motor box become one piece, motor_box (fan_housing goes):
# 1. The dovetail latch and the raise's pocket are filled in, and the two parts joined; the two screw
#    holes behind the motor, for holding them together, are filled too.
# 2. The tunnel floor and the outsides of the end walls are as wide as the box (17 mm, was 15.7), x 935-981.
# 3. The floor is shaved 0.6 under the coil (top z -17.2 to -17.8), tunnel side only: 1.5 left over the motor.
# 4. Marcelo's list (2026-12-10): the top panel runs on to the V end's back face (x 985.8); the two wings in
#    front of the V end go; the wall the motor touches is 2 mm (was 6.3), with a 6.3 mm ring left round the motor's
#    boss, so the motor stays where it is, and a boss left round gear 4's pin.
# 5. The four legs are joined in pairs into two bars, one under the wall in front and one behind (2026-12-10).
# 6. The two old screw cups on the tunnel floor are shaved off (2026-12-10).
# The piece goes in from above: shape.py CLEAR_BOXES widens the head's opening to 17.4 and BACK_BOXES thickens it.
# Usage: blender -b work/strip24.blend -P scripts/strip25.py -- work/strip25.blend
import sys, os, math, bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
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


def boolean(target, tool, op, self_=False):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = tool; m.solver = 'EXACT'
    m.use_self = self_ or target.name in ('motor_box', 'gear_plate')   # touching faces left open edges without it (fan_housing gets 3 with it)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(tool)


mb, fh, lid, fan, gp = ob['motor_box'], ob['fan_housing'], ob['fan_housing_lid'], ob['cross_flow_fan'], ob['gear_plate']
BACK_X = 985.8                              # the V end's back face
RING = 10.6                                 # outside of the motor's ring (its hole is 6.6)
COIL = (949.0, 969.0)                       # the coil (x 951.5-966.5) and 2.5 mm each side
boolean(mb, cuboid(935.1, 939.4, 89.6, 97.2, -18.35, -15.95), 'UNION')       # the latch's slot and the raise's pocket
boolean(mb, cuboid(935.1, 981.0, W0, W1, -18.4, -17.2), 'UNION')
for y in (89.0, 97.8): boolean(mb, cuboid(972.1, 975.0, y - 1, y + 1, -20.25, -15.9), 'UNION')    # the old screw holes, not needed now
for x0, x1 in ((935.1, 941.4), (980.1, 981.0)):
    for y0, y1 in ((W0, 85.6), (101.2, W1)): boolean(mb, cuboid(x0, x1, y0, y1, -18.35, -14.3), 'UNION')
h = fh.copy(); h.data = fh.data.copy(); bpy.context.scene.collection.objects.link(h)
boolean(mb, h, 'UNION')
bpy.data.objects.remove(fh)
# 4. Marcelo's list
boolean(mb, cuboid(980.5, BACK_X, W0, W1, -20.3, -16.9), 'UNION')
for y0, y1 in ((W0, 85.6), (101.2, W1)): boolean(mb, cuboid(980.2, BACK_X - 0.05, y0, y1, -17.4, -14.3), 'UNION')
for y0, y1 in ((83.0, 86.6), (100.2, 104.0)): boolean(mb, cuboid(927.0, 934.95, y0, y1, -17.2, -8.0), 'DIFFERENCE')
cut = cuboid(937.0, 941.4, 84.0, 103.0, -39.5, -20.3)
boolean(cut, cuboid(930.0, 945.0, 91.2, 95.6, -21.7, -19.0), 'DIFFERENCE')             # gear 4's pin
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=RING / 2 * MM, radius2=RING / 2 * MM, depth=20 * MM)
bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((938 * MM, Y0 * MM, MOT_Z * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
boolean(cut, mesh_obj(bm), 'DIFFERENCE')
boolean(mb, cut, 'DIFFERENCE')
boolean(mb, cuboid(COIL[0], COIL[1], 94.5, 103.0, -17.8, -16.5), 'DIFFERENCE')

# 5. each pair of legs joined into one bar (front: either side of the middle pin's post)
for x0, x1, y0, y1 in ((936.6, 939.4, 87.5, 92.2), (936.6, 939.4, 94.6, 99.3), (961.5, 965.9, 87.5, 99.3)):
    boolean(mb, cuboid(x0, x1, y0, y1, -43.4, -40.3), 'UNION')

# 6. the two screw cups on the tunnel floor shaved off, to the floor and to the ramp under the fan, and the marks
#    of their holes underneath filled
t = BVHTree.FromPolygons([mb.matrix_world @ v.co / MM for v in mb.data.vertices], [p.vertices[:] for p in mb.data.polygons])
za, zb = (t.ray_cast(Vector((978.0, y, 0)), Vector((0, 0, -1)))[0].z for y in (89.2, 91.4))   # the ramp, clear of the cups
slope = (zb - za) / 2.2
foot = 89.2 + (-17.2 - za) / slope                                        # where it meets the floor
bm = bmesh.new()
prof = [(85.0, -17.2), (foot, -17.2), (92.0, za + slope * 2.8), (92.0, -13.0), (85.0, -13.0)]
a, b = ([bm.verts.new((x * MM, y * MM, z * MM)) for y, z in prof] for x in (970.2, 978.2))
bm.faces.new(a); bm.faces.new(b[::-1])
for i in range(5): bm.faces.new((a[i], b[i], b[(i + 1) % 5], a[(i + 1) % 5]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
boolean(mb, mesh_obj(bm), 'DIFFERENCE')
boolean(mb, cuboid(970.2, 978.2, 95.0, 103.0, -17.2, -13.0), 'DIFFERENCE')
boolean(mb, cuboid(970.2, 978.2, 85.5, 101.3, -20.3, -18.5), 'UNION')

# boolean boxes have no material, so their faces land in an empty slot and show uncoloured (the tank was not black):
# every face in an empty slot goes back to the part's own colour, and the empty slots are dropped
for o in [o for o in bpy.data.objects if o.type == 'MESH' and any(sl.material is None for sl in o.material_slots)]:
    empty = {i for i, sl in enumerate(o.material_slots) if sl.material is None}
    keep = min(set(range(len(o.material_slots))) - empty, default=None)
    if keep is None: continue
    for p in o.data.polygons:
        if p.material_index in empty: p.material_index = keep
    bpy.context.view_layer.objects.active = o
    for i in sorted(empty, reverse=True):
        o.active_material_index = i; bpy.ops.object.material_slot_remove()

# ---------- checks ----------
for o in (mb, gp, lid, fan):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    T = np.array([[tuple(o.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
    bm = bmesh.new(); bm.from_mesh(o.data); opn = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print('S25 %s: thinner than %.1f mm: %.1f mm2, open edges %d' % (o.name, checkstl.THIN, checkstl.thin_area(T), opn))


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


ok = {('motor_box', 'gear_plate'),
      ('motor_box', '130 DC motor'),   # the top now 0.9 into the model motor: the real one is 1 mm lower (Marcelo)
      ('motor_box', 'block'), ('motor_box', 'cylinder_head'),   # the scans: shape.py CLEAR_BOXES makes the room
      ('motor_box', 'fan_idler_pin_2_mm'), ('motor_box', 'middle_pin_2_mm'), ('motor_box', 'fan_shaft_2_mm'),
      ('motor_box', 'fan_housing_lid'), ('motor_box', 'feed_tube'),
      ('gear_plate', 'motor_box'), ('gear_plate', 'fan_idler_pin_2_mm'), ('gear_plate', 'middle_pin_2_mm'),
      ('gear_plate', 'crank_rod_2_mm'),   # the U touches the rod, as asked
      ('gear_plate', 'block'), ('gear_plate', 'cylinder_head'),
      ('fan_housing_lid', 'motor_box'), ('fan_housing_lid', 'fan_shaft_2_mm'), ('fan_housing_lid', 'feed_tube')}
for a in (mb, gp, lid):
    ta = tree(a)
    for b in ob:
        if b.type == 'MESH' and b is not a and b.data.polygons and (a.name, b.name) not in ok and ta.overlap(tree(b)):
            print('S25 clash: %s cuts into %s' % (a.name, b.name))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S25 saved', OUT)
