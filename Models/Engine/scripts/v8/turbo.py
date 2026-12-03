# strip16 turbo smoke fan (Marcelo 2026-12-03): the engine's own motor drives a cross-flow fan inside the
# head. It sucks air in through the 4 intake ports and blows it, past an e-cig coil fed from a glycerine tank
# under the oil cap, out through the 4 exhaust ports. Works on a copy of strip15 and saves it as strip16.
#
# Drive, in the motor gear's layer (x 931.5-934.5), all module 0.5, straight up the middle (y 93.4):
#   motor 10T (z -32.4) -> idler A 22T (z -24.4, pin in the motor box) -> idler B 22T (z -13.4, pin in the fan
#   housing) -> fan 10T (z -5.4) on the fan shaft: 1:1, the fan turns at motor speed (Marcelo: 1:1 for now).
# Idler A sits on the motor box and idler B on the head, so they only mesh once the head is on.
# Coil sizes are assumptions until measured (COIL): a bare e-cig coil with its wick, lying along x.
#
# Parts made (collection 'Turbo'): fan_housing, cross_flow_fan, gear_idler_A_22T, gear_idler_B_22T,
# gear_fan_10T, the three 2 mm steel pins, glycerine_tank and e-cig_coil (stand-in). Changed: motor_box (the
# bar over the gears goes, the front plate goes up to carry idler A's pin) and cylinder_head (its floor is cut
# out between the walls, Marcelo: all of it). The housing drops through onto the motor box top, the box's two
# pads keyed into pockets under it, so idlers A and B are held by parts that touch. The 'Unused' collection and
# its objects are deleted. Prints any part that cuts into another.
# Port 1 (intake and exhaust) is closed by two plates on the housing; a stray head face is deleted.
# Usage: blender -b work/strip15.blend -P scripts/v8/turbo.py -- work/strip16.blend
import sys, math, bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index('--') + 1]
MM = 0.001
ob = bpy.data.objects; sc = bpy.context.scene
if 'Unused' in bpy.data.collections:
    u = bpy.data.collections['Unused']
    for o in list(u.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(u)
MODULE, WIDTH = 0.5, 3.0
Y0 = 93.4                                          # the drive's middle line (y)
LAYER = (931.5, 934.5)                             # the motor 10T's layer (x)
MOT_Z, A_Z, B_Z, FAN_Z = -32.4, -24.4, -13.4, -5.4  # centres: motor, idler A, idler B, fan
FP, BP = (926.0, 927.6), (935.0, 937.0)            # motor box front and back plates (x), as motor_box.py
BOX_TOP = -21.3                                    # top of the motor box plates
BOX_END = 966.0                                    # back end of the motor box (x)
PADS, PAD_Y, PAD_TOP = ((945.0, 950.0), (959.0, 964.0)), (89.0, 97.0), -20.9   # the box's pads, as motor_box.py
FLOOR = -17.83                                     # top of the head floor inside the chamber
H_X = (935.0, 937.5, 984.0, 985.8)                 # housing: front wall, cavity, back wall (x)
FAN_R, FAN_X, BLADES = 5.5, (938.0, 983.5), 12     # fan drum radius, length, blade count
# Air must go intake -> exhaust (Marcelo), so the housing is a cross-flow fan's, not symmetric. The fan turns
# so its top moves from the intake side (low y) to the exhaust side (high y): seen from the pulley end the fan
# turns anticlockwise and, through the idlers, the motor and the crank clockwise, like a real engine.
# - scroll (back wall) over the top: 0.6 mm off the drum at the inlet edge, opening out to 3 mm where it meets
#   the outlet, so the blades carry the air along it from the inlet to the outlet;
# - tongue under the drum, 0.6 mm off it, between the outlet and the inlet, so air can't come back round;
# - blades lean forward, tips ahead in the turning direction.
# Angles in the y-z plane from +y towards +z; the fan turns towards smaller angles.
DUCT_FLOOR = -16.6                                 # top of the housing's bottom wall
SCROLL = (165.0, 90.0, -10.0)                      # scroll starts (inlet edge), passes the top, ends (outlet)
SCROLL_GAP = (0.6, 1.0, 3.0)                       # gap to the drum at those angles (mm)
TONGUE_AT, TONGUE_GAP = -75.0, 0.6                 # tongue tip, just on the outlet side of the bottom
TONGUE_FEET = (91.0, 97.5)                         # where the tongue's two faces meet the floor (y)
INLET_TOP = -6.0                                   # top of the inlet opening at the side wall (z)
LEAN = -0.45                                       # blade tip ahead of its root (rad, towards smaller angles)
COIL = dict(d=3.5, len=6.0, x=956.0, y=100.6, z=-9.0)   # assumed: bare coil + wick, along x
WICK_D = 2.0
WIRES = (968.0, 970.0)                             # coil wire holes (x), behind the motor box
TANK = (946.0, 967.0, 85.0, 101.0, None, 6.2)       # glycerine tank (x0 x1 y0 y1 z0 z1), open top under the oil cap;
                                                   # the rocker cover's roof is only z 6.1-8.5 inside


def wall_l(z): return 85.25 - 0.2021 * (z + 18)    # the head's inside walls lean out going up (measured)
def wall_r(z): return 101.52 + 0.2015 * (z + 18)


# ---------- helpers ----------
def new(name, bm, coll):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); return o


def prism(bm, prof, x0, x1):
    """A shape drawn in y-z (prof, mm), made long along x."""
    a = [bm.verts.new((x0 * MM, y * MM, z * MM)) for y, z in prof]; b = [bm.verts.new((x1 * MM, y * MM, z * MM)) for y, z in prof]
    bm.faces.new(a[::-1]); bm.faces.new(b); n = len(prof)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))


def circle(c, r, n=64, a0=0.0, a1=2 * math.pi):
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * k / n), c[1] + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n)]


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


def gear_outline(teeth):
    r = MODULE * teeth / 2; ra = r + MODULE; rf = r - 1.25 * MODULE; out = []
    for i in range(teeth):
        for f, rr in ((0.1, rf), (0.22, ra), (0.38, ra), (0.5, rf)):
            t = 2 * math.pi * (i + f) / teeth; out.append((rr * math.cos(t), rr * math.sin(t)))
    return out


def cyl_x(name, x0, x1, yz, d, coll):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(x1 - x0) * MM,
                          matrix=Matrix.Translation(((x0 + x1) / 2 * MM, yz[0] * MM, yz[1] * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return new(name, bm, coll)


def cyl_z(name, z0, z1, xy, d, coll):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(z1 - z0) * MM,
                          matrix=Matrix.Translation((xy[0] * MM, xy[1] * MM, (z0 + z1) / 2 * MM)))
    return new(name, bm, coll)


def cuboid(name, x0, x1, y0, y1, z0, z1, coll):
    bm = bmesh.new(); r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector(((x0 if v.co.x < 0 else x1) * MM, (y0 if v.co.y < 0 else y1) * MM, (z0 if v.co.z < 0 else z1) * MM))
    return new(name, bm, coll)


def boolean(o, cutter, op, solver='EXACT'):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = solver
    if isinstance(cutter, bpy.types.Collection): m.operand_type = 'COLLECTION'; m.collection = cutter
    else: m.object = cutter
    if solver == 'EXACT': m.use_self = True
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)


tmp = bpy.data.collections.new('tmp'); sc.collection.children.link(tmp)


def drop(objs):
    for o in objs: bpy.data.objects.remove(o)


def colour(o, rgba, name):
    o.color = rgba; mat = bpy.data.materials.new(name); mat.diffuse_color = rgba; o.data.materials.append(mat)


turbo = bpy.data.collections.new('Turbo'); sc.collection.children.link(turbo)

# ---------- 1. gears and pins ----------
STEEL, GREEN, LIGHT = (0.55, 0.55, 0.58, 1), (0.18, 0.62, 0.36, 1), (0.36, 0.76, 0.54, 1)
for name, teeth, z, c in (('gear_idler_A_22T', 22, A_Z, LIGHT), ('gear_idler_B_22T', 22, B_Z, LIGHT), ('gear_fan_10T', 10, FAN_Z, GREEN)):
    bm = bmesh.new(); ring(bm, gear_outline(teeth), 1.0, *LAYER, (Y0, z)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    colour(new(name, bm, turbo), c, name)
for name, x0, x1, z in (('idler_A_pin_2_mm', FP[0], BP[1], A_Z), ('idler_B_pin_2_mm', LAYER[0] - 0.5, H_X[1], B_Z),
                        ('fan_shaft_2_mm', LAYER[0] - 0.5, H_X[3], FAN_Z)):
    colour(cyl_x(name, x0, x1, (Y0, z), 2.0, turbo), STEEL, name)

# ---------- 2. motor box: the bar over the gears would hit idler A; the front plate carries its pin instead ----------
box = ob['motor_box']
cut = cuboid('c', FP[1] + 0.01, BP[0] - 0.01, 86.0, 98.0, -28.5, -26.1, tmp); boolean(box, cut, 'DIFFERENCE'); drop([cut])
add = cuboid('c', FP[0], FP[1], 88.0, 96.0, -26.5, BOX_TOP, tmp); boolean(box, add, 'UNION'); drop([add])
hole = cyl_x('c', FP[0] - 1, BP[1] + 1, (Y0, A_Z), 2.0, tmp); boolean(box, hole, 'DIFFERENCE'); drop([hole])


# ---------- 3. head floor: a slot for the two idlers (the head is not a closed solid: cut a patch, as motor_box.py) ----------
def patch_cut(o, lo, hi):
    mw = o.matrix_world; m = 1.0
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f in bm.faces:
        P = np.array([mw @ v.co for v in f.verts]) / MM
        f.select = bool(np.all(P.max(0) >= np.array(lo) - m) and np.all(P.min(0) <= np.array(hi) + m))
    n = sum(f.select for f in bm.faces); bm.to_mesh(o.data); bm.free()
    for x in sc.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED')
    bpy.ops.object.mode_set(mode='OBJECT')
    patch = [x for x in bpy.context.selected_objects if x != o][0]
    c = cuboid('slot', lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], tmp)
    md = patch.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c
    md.solver = 'EXACT'; md.use_hole_tolerant = True; md.use_self = True
    me = bpy.data.meshes.new_from_object(patch.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    patch.modifiers.clear(); old = patch.data; patch.data = me; bpy.data.meshes.remove(old); drop([c])
    for x in sc.objects: x.select_set(x in (o, patch))
    bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=1e-7); bpy.ops.object.mode_set(mode='OBJECT')
    print('TURBO head: cut a patch of %d faces' % n)


# a stray flat triangle left inside the chamber by the strip14 hole cut (x 977.2, y 75-93.5, z -13): delete it
hd = ob['cylinder_head']; bm = bmesh.new(); bm.from_mesh(hd.data)
stray = [f for f in bm.faces if len(f.verts) == 3 and all(abs((hd.matrix_world @ v.co).x / MM - 977.23) < 0.1 for v in f.verts)
         and np.ptp([(hd.matrix_world @ v.co).y / MM for v in f.verts]) > 10]
bmesh.ops.delete(bm, geom=stray, context='FACES_ONLY'); bm.to_mesh(hd.data); bm.free()
print('TURBO head: deleted %d stray face(s)' % len(stray))
# the floor (z -19.9 to -17.83) goes, between the inside walls (85.21 and 101.55 at its top) and the chamber's
# ends; the strips under the walls stay as the rim the head sits on
patch_cut(ob['cylinder_head'], (915.9, 85.3, -21.0), (986.1, 101.45, FLOOR + 0.03))
# the head is not a closed solid, so the cutter's top face is left across the chamber as a lid: delete it
bm = bmesh.new(); bm.from_mesh(hd.data)
lid = [f for f in bm.faces if all(abs((hd.matrix_world @ v.co).z / MM - (FLOOR + 0.03)) < 0.005 and
                                  85.29 < (hd.matrix_world @ v.co).y / MM < 101.46 for v in f.verts)]
bmesh.ops.delete(bm, geom=lid, context='FACES'); bm.to_mesh(hd.data); bm.free()
print('TURBO head floor: removed, and %d lid face(s) left by the cut' % len(lid))

# ---------- 4. fan housing: sits on the head floor between its walls (0.3 mm off them), back wall against the
# back of the chamber. Open on both long sides: the inlet duct faces the intake ports, the outlet the exhaust ports.
def at(deg, gap):
    r = FAN_R + gap; t = math.radians(deg); return (Y0 + r * math.cos(t), FAN_Z + r * math.sin(t))


def scroll_gap(deg):
    (a0, a1, a2), (g0, g1, g2) = SCROLL, SCROLL_GAP
    return g0 + (g1 - g0) * (a0 - deg) / (a0 - a1) if deg >= a1 else g1 + (g2 - g1) * (a1 - deg) / (a1 - a2)


scroll = [at(d, scroll_gap(d)) for d in np.linspace(SCROLL[2], SCROLL[0], 60)]   # outlet end first
tip = at(TONGUE_AT, TONGUE_GAP)
cavity = ([(78.0, DUCT_FLOOR), (TONGUE_FEET[0], DUCT_FLOOR), tip, (TONGUE_FEET[1], DUCT_FLOOR), (108.0, DUCT_FLOOR),
           (108.0, scroll[0][1])] + scroll + [(78.0, INLET_TOP)])
z0, zt = FLOOR + 0.03, max(z for _, z in scroll) + 1.2
print('TURBO housing: scroll %.1f-%.1f mm off the drum, tongue %.1f, top at z %.2f' % (SCROLL_GAP[0], SCROLL_GAP[2], TONGUE_GAP, zt))
outer = [(wall_l(z0) + 0.3, z0), (wall_r(z0) - 0.3, z0), (wall_r(-4.0) - 0.3, -4.0), (103.0, -4.0), (103.0, zt),
         (wall_l(-4.0) + 0.3, zt)]
bm = bmesh.new(); prism(bm, outer, H_X[0], H_X[3]); housing = new('fan_housing', bm, turbo)
cav = bpy.data.collections.new('cav'); sc.collection.children.link(cav)
bm = bmesh.new(); prism(bm, cavity, H_X[1], H_X[2]); new('c', bm, cav)
cyl_x('c', H_X[0] - 1, H_X[3] + 1, (Y0, FAN_Z), 2.3, cav)                 # fan shaft runs in both end walls
cyl_x('c', H_X[0] - 1, H_X[1] - 0.6, (Y0, B_Z), 2.0, cav)                 # idler B pin, pressed into the front wall
cyl_z('c', COIL['z'], zt + 0.5, (COIL['x'], COIL['y']), WICK_D + 0.2, cav)   # wick, tank down to the coil
for y0, y1 in ((78.0, 85.2), (100.1, 108.0)):                            # round the head-bolt bosses in the back corners
    cuboid('c', 983.3, 990.0, y0, y1, -4.6, zt + 1, cav)
for xw in WIRES:                                                         # coil wires, out through the floor behind the box
    cyl_z('c', z0 - 0.5, DUCT_FLOOR + 0.5, (xw, COIL['y']), 1.2, cav)
boolean(housing, cav, 'DIFFERENCE'); drop(list(cav.objects)); bpy.data.collections.remove(cav)
# foot: over the motor box the housing goes on down to the box's top, with pockets for the box's two pads
foot = cuboid('c', H_X[0], BOX_END, wall_l(z0) + 0.31, wall_r(z0) - 0.31, BOX_TOP, z0 + 0.1, tmp)
boolean(housing, foot, 'UNION'); drop([foot])
for x0, x1 in PADS:
    pk = cuboid('c', x0 - 0.1, x1 + 0.1, PAD_Y[0] - 0.1, PAD_Y[1] + 0.1, BOX_TOP - 1, PAD_TOP + 0.1, tmp)
    boolean(housing, pk, 'DIFFERENCE'); drop([pk])

# port 1, intake and exhaust, is in front of the housing by the gears and would let air past the fan:
# a plate against each wall, joined to the front wall, closes them (Marcelo: block them)
zb = -8.0
for prof in ([(wall_l(z0) + 0.3, z0), (wall_l(z0) + 1.5, z0), (wall_l(zb) + 1.5, zb), (wall_l(zb) + 0.3, zb)],
             [(wall_r(z0) - 1.5, z0), (wall_r(z0) - 0.3, z0), (wall_r(zb) - 0.3, zb), (wall_r(zb) - 1.5, zb)]):
    bm = bmesh.new(); prism(bm, prof, 928.6, H_X[0] + 0.5); pl = new('c', bm, tmp); boolean(housing, pl, 'UNION'); drop([pl])
colour(housing, (0.56, 0.27, 0.68, 1), 'fan_housing')

# ---------- 5. cross-flow fan: a drum of curved-forward blades between discs, on the 2 mm shaft ----------
parts = bpy.data.collections.new('fanparts'); sc.collection.children.link(parts)
L = FAN_X[1] - FAN_X[0]; discs = [FAN_X[0] + 0.5, FAN_X[1] - 0.5] + [FAN_X[0] + L * k / 4 for k in (1, 2, 3)]
fan = None
for i, xc in enumerate(discs):
    t = 1.0 if i < 2 else 0.8
    bm = bmesh.new(); ring(bm, circle((0, 0), FAN_R, 64), 1.0, xc - t / 2, xc + t / 2, (Y0, FAN_Z))
    o = new('fan_disc', bm, turbo if fan is None else parts); fan = fan or o
r_in, th = 3.6, 0.8
for k in range(BLADES):
    a = 2 * math.pi * k / BLADES; b = a + LEAN                               # leans forward
    p0 = np.array((r_in * math.cos(a), r_in * math.sin(a))); p1 = np.array(((FAN_R - 0.05) * math.cos(b), (FAN_R - 0.05) * math.sin(b)))
    d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array((-d[1], d[0])) * th / 2
    prof = [tuple(np.array((Y0, FAN_Z)) + p) for p in (p0 - n, p1 - n, p1 + n, p0 + n)]
    bm = bmesh.new(); prism(bm, prof, FAN_X[0] + 0.1, FAN_X[1] - 0.1); new('blade', bm, parts)
boolean(fan, parts, 'UNION'); drop(list(parts.objects)); bpy.data.collections.remove(parts)
fan.name = fan.data.name = 'cross_flow_fan'; colour(fan, (0.18, 0.53, 0.87, 1), 'cross_flow_fan')

# ---------- 6. glycerine tank on the housing, open on top under the oil cap; wick hole down to the coil ----------
x0, x1, y0, y1, tz0, tz1 = TANK; tz0 = zt                                   # on the housing's top
tank = cuboid('glycerine_tank', x0, x1, y0, y1, tz0 + 0.03, tz1, turbo)
inner = cuboid('c', x0 + 1, x1 - 1, y0 + 1, y1 - 1, tz0 + 1.03, tz1 + 1, tmp); boolean(tank, inner, 'DIFFERENCE'); drop([inner])
w = cyl_z('c', tz0 - 1, tz0 + 2, (COIL['x'], COIL['y']), WICK_D + 0.2, tmp); boolean(tank, w, 'DIFFERENCE'); drop([w])
n = cuboid('c', 958.6, 960.1, y1 - 1.5, y1 + 1, 5.8, tz1 + 1, tmp); boolean(tank, n, 'DIFFERENCE'); drop([n])   # rib in the rocker cover
colour(tank, (0.61, 0.35, 0.71, 1), 'glycerine_tank')
colour(cyl_x('e-cig_coil', COIL['x'] - COIL['len'] / 2, COIL['x'] + COIL['len'] / 2, (COIL['y'], COIL['z']), COIL['d'], turbo),
       (0.75, 0.22, 0.17, 1), 'e-cig_coil')
colour(cyl_z('wick', COIL['z'], tz0 + 1.03, (COIL['x'], COIL['y']), WICK_D, turbo), (0.95, 0.92, 0.8, 1), 'wick')
bpy.data.collections.remove(tmp)


# ---------- 7. checks ----------
def tree(o, d=(0, 0, 0)):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    return BVHTree.FromPolygons([o.matrix_world @ v.co + Vector(d) * MM for v in me.vertices], [p.vertices[:] for p in me.polygons])


new_parts = list(turbo.objects)
fixed = [o for o in sc.objects if o.type == 'MESH' and o not in new_parts and o.name not in ('Cube', 'Cylinder.001')
         and o.visible_get()]
allowed = {frozenset(p) for p in (('gear_idler_A_22T', 'idler_A_pin_2_mm'), ('gear_idler_B_22T', 'idler_B_pin_2_mm'),
           ('gear_fan_10T', 'fan_shaft_2_mm'), ('cross_flow_fan', 'fan_shaft_2_mm'), ('idler_A_pin_2_mm', 'motor_box'),
           ('idler_B_pin_2_mm', 'fan_housing'), ('fan_housing', 'motor_box'), ('fan_shaft_2_mm', 'fan_housing'), ('wick', 'e-cig_coil'),
           ('wick', 'glycerine_tank'), ('wick', 'fan_housing'),
           ('gear_idler_A_22T', 'gear_motor_10T'), ('gear_idler_A_22T', 'gear_idler_B_22T'), ('gear_idler_B_22T', 'gear_fan_10T'))}   # meshing teeth
T = {o.name: tree(o) for o in new_parts + fixed}
for a in new_parts:
    for b in new_parts + fixed:
        if a is b or (b in new_parts and b.name < a.name) or frozenset((a.name, b.name)) in allowed: continue
        if T[a.name].overlap(T[b.name]): print('TURBO clash: %s cuts into %s' % (a.name, b.name))
head = [ob[n] for n in ('cylinder_head', 'rocker_cover', 'oil_cap')]
lift = next((dz for dz in np.arange(0.5, 40, 0.5) if any(tree(o, (0, 0, dz)).overlap(T[h.name]) for o in
             (box, ob['gear_idler_A_22T']) for h in (ob['block'],))), None)
print('TURBO box + idler A lifting straight up: %s' % ('free' if lift is None else 'hits the block %.1f mm up' % lift))
for n, z in (('gear_idler_A_22T', A_Z), ('gear_idler_B_22T', B_Z), ('gear_fan_10T', FAN_Z)):
    print('TURBO %s centre z %.1f' % (n, z))
print('TURBO ratio motor:fan = 1:%g' % (10 / 10))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('TURBO saved', OUT)
