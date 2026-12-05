# strip21 (Marcelo 2026-12-05), on strip20: the gearbox after the first print.
# 0. The real gears have hubs (Marcelo's measurements): gear 1 4 mm end to end (1 hub, 1.75 gear, 1.25 hub),
#    gear 2 5.7 from the back of the 38T to the front of the 8T, gear 3 4.93, gear 4 1.5 thick with a 1 mm hub
#    on the front. Gear meshes rebuilt (names kept), the gear plate thinned to 1.3 mm (x 927.7-929.0) to make
#    room; its boss round gear 4's pin stays as gear 4's spacer, cut back to x 932.35.
# 1-2. motor_box top 1 mm thicker (z -20.3..-18.3, touches the motor) and 17 mm wide end to end (y 84.9-101.9),
#    the tab included; its two screw holes cut again. The motor measured 17 wide at the back.
#    Floor and back plate widened to 17 as well (side strips, so their holes stay).
# 3. The two front pillars d 3.0 -> 4.5, moved 0.2 in (y 87.2 / 99.6) so they stay inside the 17 mm.
# 4. Gear 4's pin hole goes to x 938.5 (was 937), with the raise on the top lengthened over it and the fan
#    housing's notch with it. The middle pin's hole was open at the back: a pot under the floor, hole to 938.6.
#    Both pins lengthened to match.
# 6-7. Gear plate 17 wide, pillar holes moved with the pillars.
# 8. Gear plate down to z -55.5, past the crank rod, with an upside-down U (2 wide, round top) on the rod.
# 9. A third screw: the plate rises above the fan housing lid (riser x 926.7-929.0, to z 0.6), then an L leg goes
#    back over the lid (to x 941, 0.12 over it) and an M2 x 8 goes down through it into the lid.
# The block and cylinder head are scans: shape.py's CLEAR_BOXES empties the new room in them when rescanned.
# Motor box booleans use the EXACT solver with use_self, and the pin holes are 2.05: without both, its touching
# and coincident faces left 98 open edges.
# Prints thin walls and open edges of the designed parts, clashes, and saves a copy.
# Usage: blender -b work/strip20.blend -P scripts/strip21.py -- work/strip21.blend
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
    m.use_self = target.name == 'motor_box'   # its touching faces left 98 open edges without it; fan_housing gets 3 with it
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(tool)


def set_mesh(o, bm):
    """Replace o's mesh with bm (built in world coordinates), keeping the object, its name and its place."""
    bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update()


# ---------- gears (from turbo.py): the real ones, with their hubs ----------
def ring(bm, outline, hole_r, x0, x1, yz):
    n = len(outline); rings = []
    for x in (x0, x1):
        o = [bm.verts.new((x * MM, (yz[0] + a) * MM, (yz[1] + b) * MM)) for a, b in outline]
        h = [bm.verts.new((x * MM, (yz[0] + hole_r * math.cos(2 * math.pi * k / n)) * MM,
                           (yz[1] + hole_r * math.sin(2 * math.pi * k / n)) * MM)) for k in range(n)]
        rings.append((o, h))
    (o0, h0), (o1, h1) = rings
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((h0[k], h1[k], h1[j], h0[j]))
        bm.faces.new((o0[k], h0[k], h0[j], o0[j])); bm.faces.new((o1[k], o1[j], h1[j], h1[k]))


def outline(teeth):
    """teeth: a gear's outline; None: a 4 mm hub."""
    if teeth is None: return [(2.0 * math.cos(2 * math.pi * k / 64), 2.0 * math.sin(2 * math.pi * k / 64)) for k in range(64)]
    r = MODULE * teeth / 2; ra = r + MODULE; rf = r - 1.25 * MODULE; out = []
    for i in range(teeth):
        for f, rr in ((0.1, rf), (0.22, ra), (0.38, ra), (0.5, rf)):
            t = 2 * math.pi * (i + f) / teeth; out.append((rr * math.cos(t), rr * math.sin(t)))
    return out


def gear(name, parts_, bore, z):
    bm = bmesh.new()
    for teeth, x0, x1 in parts_: ring(bm, outline(teeth), bore / 2, x0, x1, (Y0, z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); set_mesh(ob[name], bm)


gear('gear_1_crank_38T', [(None, 929.05, 930.05), (38, 930.05, 931.8), (None, 931.8, 933.05)], 1.8, ROD_Z)
gear('gear_2_38T_8T', [(8, 929.15, 933.35), (38, 933.35, 934.85)], 2.0, PIN_Z)
gear('gear_3_motor_8T', [(8, 930.0, 934.93)], 2.0, MOT_Z)
gear('gear_4_fan_idler_32T', [(None, 932.4, 933.4), (32, 933.4, 934.9)], 1.8, A_Z)
set_mesh(ob['fan_idler_pin_2_mm'], cyl_bm(926.31, 938.4, (Y0, A_Z), 2.0))
set_mesh(ob['middle_pin_2_mm'], cyl_bm(926.31, 938.5, (Y0, PIN_Z), 2.0))
bpy.context.view_layer.update()

# ---------- motor box ----------
mb, fh, gp, lid = ob['motor_box'], ob['fan_housing'], ob['gear_plate'], ob['fan_housing_lid']
boolean(mb, cuboid(935.0, 981.0, W0, W1, -20.3, -18.3), 'UNION')               # top: 2 mm, 17 wide, tab included
for y in (89.0, 97.8):                                                         # the tab's screws, again
    boolean(mb, cyl_z(-20.6, -18.0, (973.0, y), 2.2), 'DIFFERENCE')
for y0, y1 in ((W0, 85.7), (101.1, W1)):                                       # floor and back plate, 17 wide
    boolean(mb, cuboid(935.0, 966.0, y0, y1, -40.5, -39.5), 'UNION')
    boolean(mb, cuboid(935.0, 937.0, y0, y1, -40.5, -18.3), 'UNION')
for yz in PILLARS:                                                             # pillars d 4.5, pilots again
    boolean(mb, cyl_x(929.05, 935.5, yz, 4.5), 'UNION')                       # 4.6 would touch the side, open edges
    boolean(mb, cyl_x(929.0, 934.5, yz, 1.6), 'DIFFERENCE')
boolean(mb, cuboid(936.0, 938.8, Y0 - 2.2, Y0 + 2.2, -18.4, -17.4), 'UNION')   # raise over gear 4's pin, longer
boolean(mb, cuboid(937.0, 939.35, Y0 - 2.2, Y0 + 2.2, -43.4, -39.5), 'UNION')  # middle pin's pot under the floor
boolean(mb, cyl_x(934.9, 938.5, (Y0, A_Z), 2.05), 'DIFFERENCE')                # gear 4's pin hole, deeper (2.0 sat on the old hole's walls)
boolean(mb, cyl_x(934.9, 938.6, (Y0, PIN_Z), 2.05), 'DIFFERENCE')
boolean(fh, cuboid(934.9, 939.1, Y0 - 2.4, Y0 + 2.4, -19.3, -17.2), 'DIFFERENCE')   # housing notch over the raise

# ---------- gear plate ----------
boolean(gp, cuboid(GP[1], 934.0, 80.0, 106.0, -60.0, 5.0), 'DIFFERENCE')       # 1.3 thick: room for the hubs
for y0, y1 in ((W0, 85.7), (101.1, W1)):                                       # 17 wide
    boolean(gp, cuboid(GP[0], GP[1], y0, y1, -55.5, -17.2), 'UNION')
boolean(gp, cuboid(GP[0], GP[1], W0, W1, -55.5, -50.5), 'UNION')               # down past the crank rod
boolean(gp, cuboid(GP[0] - 0.2, GP[1] + 0.2, ROD_Y - 1.0, ROD_Y + 1.0, -56.0, ROD_Z), 'DIFFERENCE')   # the U
boolean(gp, cyl_x(GP[0] - 0.2, GP[1] + 0.2, (ROD_Y, ROD_Z), 2.0), 'DIFFERENCE')
for y in (87.0, 99.8):                                                         # old pillar holes filled
    boolean(gp, cyl_x(GP[0], GP[1], (y, MOT_Z), 2.3), 'UNION')
for yz in PILLARS:
    boolean(gp, cyl_x(GP[0] - 0.5, GP[1] + 0.5, yz, 2.2), 'DIFFERENCE')
boolean(gp, cuboid(926.7, GP[1], 88.5, 98.3, -21.4, 0.6), 'UNION')             # riser
boolean(gp, cuboid(926.7, 941.0, 88.5, 98.3, -1.42, 0.6), 'UNION')             # L leg over the lid
boolean(gp, cyl_x(GP[1], 932.35, (Y0, A_Z), 4.0), 'UNION')                     # gear 4's spacer
boolean(gp, cyl_x(926.3, GP[1] + 0.05, (Y0, A_Z), 2.0), 'DIFFERENCE')          # gear 4's pin: blind from 926.3
boolean(gp, cyl_x(GP[1] - 0.05, 932.5, (Y0, A_Z), 2.1), 'DIFFERENCE')          # spacer bore
boolean(gp, cyl_x(928.7, GP[1] + 0.1, FAN_YZ, 7.2), 'DIFFERENCE')              # room for gear 6's face
boolean(gp, cyl_x(927.85, GP[1] + 0.1, FAN_YZ, 1.7), 'DIFFERENCE')             # fan shaft's pot
boolean(gp, cyl_z(-1.6, 0.8, LID_SCREW, 2.2), 'DIFFERENCE')                    # third screw: clearance
boolean(lid, cyl_z(-7.5, -1.4, LID_SCREW, 1.6), 'DIFFERENCE')                  # ... and its pilot in the lid
bpy.context.view_layer.update()

# ---------- checks ----------
for o in (mb, gp, fh, lid):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    T = np.array([[tuple(o.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
    bm = bmesh.new(); bm.from_mesh(o.data); opn = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print('S21 %s: thinner than %.1f mm: %.1f mm2, open edges %d' % (o.name, checkstl.THIN, checkstl.thin_area(T), opn))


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
            print('S21 clash: %s cuts into %s' % (a.name, b.name))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S21 saved', OUT)
