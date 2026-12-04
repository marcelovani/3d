# strip16 turbo smoke fan (Marcelo 2026-12-03): the engine's own motor drives a cross-flow fan inside the
# head. It sucks air in through the 4 intake ports and blows it, past an e-cig coil fed from a glycerine tank
# under the oil cap, out through the 4 exhaust ports. Works on a copy of strip15 and saves it as strip16.
#
# Drive, only Marcelo's own nylon gears (all module 0.5, NOTES.md "Marcelo's measurements"), straight up the
# middle (y 93.4). Two layers: back x 933-934.5 (the big gears), front x 929.4-931 (gear 2's 8T and gear 1).
#   crank: motor 8T (his gear 3, z -29.4) -> gear 2's 38T (z -40.9, middle pin in the motor box), gear 2's 8T ->
#          gear 1, 38T, on the crank rod (z -52.4): (38/8)^2 = 22.6:1. 11.5 + 11.5 apart, so the motor is 3 mm
#          higher than strip15's (motor_box.py with OWN_GEARS=1 makes work/strip15-own.blend). Rod 2 mm.
#   fan:   motor 8T -> gear 4, 32T (z -19.4, pin in the motor box) -> gear 6, 10T, on the fan shaft (z -9.34,
#          1.5 mm, its bore): the fan turns at 8/10 of the motor speed.
# Gear 5 is not used. Gear 4 needs a notch in the head's rim at the front, and the port-1 plates are cut round it.
# With one idler the fan turns the same way as the motor, so the motor and the crank turn anticlockwise seen
# from the pulley (Marcelo: any direction). No coil for now: the measured one (4.5 x 15) does not fit beside
# the fan; where it goes is open.
#
# Parts made (collection 'Turbo'): fan_housing, cross_flow_fan, the five gears, the fan idler pin and fan
# shaft, the lid (with the open glycerine tank on it), two M2 screws. Changed: motor_box (the bar over the gears goes, the front plate goes up
# to carry the fan idler's pin, the middle pin hole moves up 0.5 mm, a tab out the back takes the two screws),
# cylinder_head (its floor is cut out between the walls, Marcelo: all of it), the strip15 gears are replaced and
# the crank rod is 2 mm. The housing drops through onto the motor box top, the box's two pads keyed into
# pockets under it, and two M2 screws go up through the tab into it from below (Marcelo). The 'Unused'
# collection and its objects are deleted. Prints any part that cuts into another.
# Port 1 (intake and exhaust) is closed by two plates on the housing; a stray head face is deleted.
# Usage: blender -b work/strip15-own.blend -P scripts/archive/strip12-17/turbo.py -- work/strip17.blend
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
MODULE = 0.5
Y0 = 93.4                                          # the drive's middle line (y)
MOT_Z, ROD_Z = -29.4, -52.4                        # motor shaft and crank rod centres (z), as motor_box.py OWN_GEARS
PIN_Z = MOT_Z - MODULE * (8 + 38) / 2              # gear 2: 11.5 below the motor
A_Z = MOT_Z + MODULE * (8 + 32) / 2                # gear 4, fan idler: 10 above the motor
FAN_DY = -3.0                                      # Marcelo: the fan 3 mm towards the intake side, the coil beside it
FAN_Y = Y0 + FAN_DY                                # gear 6 sits round gear 4, 10.5 away
G6 = 10                                            # gear 6 teeth: Marcelo counted 10, 5.9 across (2026-12-04)
FAN_Z = A_Z + math.sqrt((MODULE * (32 + G6) / 2) ** 2 - FAN_DY ** 2)
BACK_X, FRONT_X = (933.0, 934.52), (929.4, 930.96)   # the two gear layers (x): his big gears are ~1.5 thick
G2_SMALL_X = (929.4, 933.05)                       # gear 2's 8T, joined to its 38T
MOTOR_X = (930.0, 935.0)                           # gear 3: 8T, 5 long, on the motor shaft
FAN_GEAR_X = (929.0, 934.9)                        # gear 6: 10T, 5.9 long
FAN_SHAFT_D = 1.5                                  # gear 6's bore
FP, BP = (927.7, 929.3), (935.0, 937.0)            # motor box front and back plates (x), as motor_box.py OWN_GEARS
SPACER = (4.0, 2.1)                                # tube on gear 4's pin between the front plate and gear 4 (outside, bore)
PILLARS = ((87.0, -29.4), (99.8, -29.4))           # (y, z) of the front plate's two screw pillars, clear of every gear
PILLAR_D = 3.0
BOX_TOP = MOT_Z + 11.1                             # top of the motor box (-18.3), as motor_box.py
BOX_END = 966.0                                    # back end of the motor box (x)
PADS, PAD_Y, PAD_TOP = (), (89.0, 97.0), BOX_TOP + 0.4   # no pads with OWN_GEARS: the T-rail locates the housing
# Front latch (Marcelo: hook the front first, then screw the back): a T-rail on the box's top at the front, under
# the front wall. The housing goes down 4.5 mm behind its place and slides forward onto them; the
# slot is open at the housing's front face and stops 0.6 mm past the rail's end. Then the two back screws.
# Marcelo: bigger, stronger. Two T-rails under the housing's solid front wall (x 935-939.5), on the box's back
# plate and the start of its top, one each side of the back plate's raise round gear 4's pin, clear of the lid
# screws: stem 1.6 wide, cap 3.2 wide, each 1.5 high, 3.5 long.
RAIL_X = (935.2, 938.7)
RAILS = (((88.4, 90.0), (87.6, 90.8)), ((96.8, 98.4), (96.0, 99.2)))   # (stem y, cap y) for each rail
RAIL_STEM_TOP, RAIL_CAP_TOP = BOX_TOP + 1.5, BOX_TOP + 3.0
FLOOR = -17.83                                     # top of the head floor inside the chamber
H_X = (935.0, 939.5, 982.0, 985.8)                 # housing: front wall, cavity, back wall (x); end walls 4.5 and 3.8 thick for the lid screws
FAN_R, FAN_X, BLADES = 5.5, (940.0, 981.5), 12     # fan drum radius, length, blade count
# Air must go intake -> exhaust (Marcelo), so the housing is a cross-flow fan's, not symmetric. The fan turns
# so its top moves from the intake side (low y) to the exhaust side (high y): seen from the pulley end the fan
# turns anticlockwise, and so do the motor (one idler between them) and the crank.
# - scroll (back wall) over the top: 0.6 mm off the drum at the inlet edge, opening out to 3 mm where it meets
#   the outlet, so the blades carry the air along it from the inlet to the outlet;
# - tongue under the drum, 0.6 mm off it, between the outlet and the inlet, so air can't come back round;
# - blades lean forward, tips ahead in the turning direction.
# Angles in the y-z plane from +y towards +z; the fan turns towards smaller angles.
DUCT_FLOOR = -17.2                                 # top of the housing's bottom wall at the sides (exhaust ports reach -17.3)
OUTLET_TOP = -7.0                                  # top of the outlet opening at the exhaust side (z)
SCROLL = (165.0, 90.0, -10.0)                      # scroll starts (inlet edge), passes the top, ends (outlet)
SCROLL_GAP = (0.6, 1.0, 3.0)                       # gap to the drum at those angles (mm)
TONGUE_AT, TONGUE_GAP = -75.0, 0.6                 # tongue tip, just on the outlet side of the bottom
TONGUE_FEET = (FAN_Y - 2.4, FAN_Y + 4.1)           # where the tongue's two faces meet the floor (y)
INLET_TOP = -6.0                                   # top of the inlet opening at the side wall (z)
LEAN = -0.45                                       # blade tip ahead of its root (rad, towards smaller angles)
COIL = dict(d=4.5, len=15.0, x0=951.5, y=99.7, z=-13.0)   # measured e-cig coil, lying along x beside the fan on the
                                                   # exhaust side, in the air the fan blows out to the exhaust ports
WICK = (959.0, 2.0)                                # feed tube from the tank's floor down onto the coil (x, outside d); Marcelo:
TUBE_ID = 1.0                                      # a hose, not a cotton wick (silicone or PTFE, 2 x 1 mm)
SOCKET = (1.9, 3.0, 1.0)                           # the hose pushes up into the lid under the tank: tight 1.9 hole, 3 deep,
                                                   # then a 1 mm hole through the tank's floor for the liquid
BP_BOSS = 2.2                                      # half-width of the back plate's raise round gear 4's pin
CRADLES = (954.0, 964.0)                           # two U-cradles on the housing floor holding the coil (x)
# Marcelo: a lid to put the fan in. The housing is split at the fan's axis (z FAN_Z): the fan shaft drops into
# the half-holes in the end walls and is trapped when the lid goes on. The lid presses on with 1.4 mm pins into
# 1.45 holes: two in each end wall and two along the exhaust side, the only places the halves meet.
LID_PINS = ()                                      # none: the end walls have the screws
# Marcelo: no thin strip along the exhaust side under the lid's edge; left open, the lid covers it
STRIP_CUT = (97.5, 108.0, -10.8)                   # y from, y to, z from (up to the split)
PIN_D, PIN_HOLE, PIN_L = 1.4, 1.45, 2.0
# Marcelo: the fan spins fast and pushes on the gears, so the lid is screwed down too: two M2 x 12 screws in each
# end wall (thickened for them), down through the lid (2.2 clearance) into the bottom half (1.6 pilot).
LID_SCREWS = (((937.25, 86.3), None, -13.4), ((937.25, 100.4), None, -13.4),     # (x, y), head z (None: the
              ((983.9, 87.6), None, -13.4), ((983.9, 98.0), None, -13.4))          # lid's top), tip z
WIRE_XY = ()                                       # its wires: no holes (Marcelo drills them)
# Housing screwed to the motor box from below (Marcelo): the box's top gets a tab out the back, under the
# housing, and the housing's foot comes down onto it; two M2 screws go up through the tab into the foot.
TAB_END, TAB_T = 981.0, 1.0                        # the box's top plate goes straight on back to x TAB_END, same thickness
                                                   # (Marcelo: no step down behind the box, the motor slides in there)
TAB_Y = (86.0, 100.4)                              # narrower than the box: the block's deck lips are at y 85.6 and 100.8
SCREWS = ((973.0, 89.0), (973.0, 97.8))            # M2 x 3 (x 4 would poke 0.2 out of the post): 2.2 clearance in the tab, 1.6 pilot up into a post in the housing
POST_D, POST_TOP = 4.0, FAN_Z - FAN_R - 0.5        # posts on the housing floor, under the fan, 0.36 below the blade tips
TANK = (946.0, 981.0, 85.0, 101.0, None, 6.2)       # glycerine tank, part of the lid, open on top (Marcelo: cotton in it) (x0 x1 y0 y1 z0 z1), closed top 0.8 thick;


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


def gear_outline(teeth, turn=0.0):
    r = MODULE * teeth / 2; ra = r + MODULE; rf = r - 1.25 * MODULE; out = []
    for i in range(teeth):
        for f, rr in ((0.1, rf), (0.22, ra), (0.38, ra), (0.5, rf)):
            t = 2 * math.pi * (i + f) / teeth + math.radians(turn); out.append((rr * math.cos(t), rr * math.sin(t)))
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

# ---------- 1. gears and pins: strip15's placeholders go, the real ones come in ----------
STEEL, GREEN, LIGHT = (0.55, 0.55, 0.58, 1), (0.18, 0.62, 0.36, 1), (0.36, 0.76, 0.54, 1)
for n in ('gear_motor_10T', 'gear_middle_30T', 'gear_middle_10T', 'gear_crank_30T'):
    if n in ob: bpy.data.objects.remove(ob[n])


def gear(name, parts_, bore, z, c, y=Y0, turn=0.0):
    """parts_: (teeth, x0, x1) pieces on one hub, centred on (y, z). turn: degrees, so the teeth interleave."""
    bm = bmesh.new()
    for teeth, x0, x1 in parts_: ring(bm, gear_outline(teeth, turn), bore / 2, x0, x1, (y, z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = new(name, bm, turbo); colour(o, c, name); return o


gear('gear_3_motor_8T', [(8, *MOTOR_X)], 2.0, MOT_Z, GREEN)
gear('gear_2_38T_8T', [(38, *BACK_X), (8, *G2_SMALL_X)], 2.0, PIN_Z, LIGHT)
gear('gear_1_crank_38T', [(38, *FRONT_X)], 1.8, ROD_Z, LIGHT)
gear('gear_4_fan_idler_32T', [(32, *BACK_X)], 1.8, A_Z, LIGHT)
gear('gear_6_fan_%dT' % G6, [(G6, *FAN_GEAR_X)], FAN_SHAFT_D, FAN_Z, GREEN, FAN_Y, 13.5)   # 10T: teeth clear gear 4's at 9-18 deg
colour(cyl_x('fan_idler_pin_2_mm', FP[0], BP[1], (Y0, A_Z), 2.0, turbo), STEEL, 'pin')
sp = cyl_x('gear_4_spacer', FP[1] + 0.05, BACK_X[0] - 0.05, (Y0, A_Z), SPACER[0], turbo)   # Marcelo: fill the gap
b_ = cyl_x('c', FP[1], BACK_X[0], (Y0, A_Z), SPACER[1], tmp); boolean(sp, b_, 'DIFFERENCE'); drop([b_]); colour(sp, LIGHT, 'spacer')
colour(cyl_x('fan_shaft_1.5_mm', FAN_GEAR_X[0] - 0.5, H_X[3], (FAN_Y, FAN_Z), FAN_SHAFT_D, turbo), STEEL, 'shaft')
rod = ob['crank_rod_3_mm']; rod.scale.y *= 2 / 3; rod.scale.z *= 2 / 3; rod.name = rod.data.name = 'crank_rod_2_mm'
bpy.context.view_layer.update()

# ---------- 2. motor box: the bar over the gears would hit the fan idler; the front plate carries its pin instead ----------
box = ob['motor_box']
cut = cuboid('c', FP[1] + 0.01, BP[0] - 0.01, 86.0, 98.0, BOX_TOP - 7.2, BOX_TOP - 4.8, tmp); boolean(box, cut, 'DIFFERENCE'); drop([cut])
# Marcelo: the front plate is its own part, as wide as the box, screwed on after the gears go on their pins: two
# M2 screws through it into two pillars that come forward from the back plate where no gear passes.
gp = cuboid('gear_plate', FP[0], FP[1], 85.6, 101.2, ROD_Z + 1.8, A_Z + 2.2, turbo)
for yz in ((Y0, PIN_Z), (Y0, A_Z)):                                       # the two pins
    h = cyl_x('c', FP[0] - 1, FP[1] + 1, yz, 2.0, tmp); boolean(gp, h, 'DIFFERENCE'); drop([h])
for yz in PILLARS:
    pl_ = cyl_x('c', FP[1] + 0.05, BP[0] + 0.5, yz, PILLAR_D, tmp); boolean(box, pl_, 'UNION'); drop([pl_])
    h = cyl_x('c', FP[1], BP[0] - 0.5, yz, 1.6, tmp); boolean(box, h, 'DIFFERENCE'); drop([h])        # pilot
    h = cyl_x('c', FP[0] - 1, FP[1] + 1, yz, 2.2, tmp); boolean(gp, h, 'DIFFERENCE'); drop([h])       # clearance
colour(gp, (0.75, 0.6, 0.85, 1), 'gear_plate')
# Marcelo: gear 4 must be held by the box at both ends of its pin. The back plate's top (BOX_TOP) is only 0.1 mm
# over the pin, so it goes up round it too; the housing has a notch for it, open at its front face for the slide.
add = cuboid('c', BP[0], BP[1], Y0 - BP_BOSS, Y0 + BP_BOSS, BOX_TOP - 0.1, A_Z + 2.0, tmp); boolean(box, add, 'UNION'); drop([add])
hole = cyl_x('c', FP[0] - 1, BP[1] + 1, (Y0, A_Z), 2.0, tmp); boolean(box, hole, 'DIFFERENCE'); drop([hole])
tab = cuboid('c', BOX_END - 1.0, TAB_END, *TAB_Y, BOX_TOP - TAB_T, BOX_TOP, tmp); boolean(box, tab, 'UNION'); drop([tab])
for xy in SCREWS + WIRE_XY:
    h = cyl_z('c', BOX_TOP - TAB_T - 1, BOX_TOP + 0.5, xy, 2.2 if xy in SCREWS else 1.2, tmp); boolean(box, h, 'DIFFERENCE'); drop([h])
for stem_y, cap_y in RAILS:                                              # the front T-rails
    for y_, z_ in ((stem_y, (BOX_TOP - 0.05, RAIL_STEM_TOP + 0.05)), (cap_y, (RAIL_STEM_TOP, RAIL_CAP_TOP))):
        r_ = cuboid('c', *RAIL_X, *y_, *z_, tmp); boolean(box, r_, 'UNION'); drop([r_])


# ---------- 3. head floor: out, for the fan idler and the housing (the head is not a closed solid: cut a patch, as motor_box.py) ----------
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
# gear 4 (17 across) is wider than the chamber where the head sits on the block: notch the rim and the wall
# foot each side, at the front only (gear 4 is at x 933-934.5)
for y0, y1 in ((84.3, 85.6), (101.2, 102.5)):
    patch_cut(ob['cylinder_head'], (932.4, y0, -21.0), (934.9, y1, -16.8))

# ---------- 4. fan housing: sits on the head floor between its walls (0.3 mm off them), back wall against the
# back of the chamber. Open on both long sides: the inlet duct faces the intake ports, the outlet the exhaust ports.
def at(deg, gap):
    r = FAN_R + gap; t = math.radians(deg); return (FAN_Y + r * math.cos(t), FAN_Z + r * math.sin(t))


def scroll_gap(deg):
    (a0, a1, a2), (g0, g1, g2) = SCROLL, SCROLL_GAP
    return g0 + (g1 - g0) * (a0 - deg) / (a0 - a1) if deg >= a1 else g1 + (g2 - g1) * (a1 - deg) / (a1 - a2)


scroll = [at(d, scroll_gap(d)) for d in np.linspace(SCROLL[2], SCROLL[0], 60)]   # outlet end first
tip = at(TONGUE_AT, TONGUE_GAP)
cavity = ([(78.0, DUCT_FLOOR), (TONGUE_FEET[0], DUCT_FLOOR), tip, (TONGUE_FEET[1], DUCT_FLOOR), (108.0, DUCT_FLOOR),
           (108.0, OUTLET_TOP)]
          + scroll + [(78.0, INLET_TOP)])
z0, zt = FLOOR + 0.03, max(z for _, z in scroll) + 1.2
print('TURBO housing: scroll %.1f-%.1f mm off the drum, tongue %.1f, top at z %.2f' % (SCROLL_GAP[0], SCROLL_GAP[2], TONGUE_GAP, zt))
outer = [(wall_l(z0) + 0.3, z0), (wall_r(z0) - 0.3, z0), (wall_r(zt) - 0.3, zt), (wall_l(zt) + 0.3, zt)]
if zt > -4.0:                                       # above z -4 the walls step: go straight up there
    outer = [(wall_l(z0) + 0.3, z0), (wall_r(z0) - 0.3, z0), (wall_r(-4.0) - 0.3, -4.0), (103.0, -4.0), (103.0, zt),
             (wall_l(-4.0) + 0.3, zt)]
bm = bmesh.new(); prism(bm, outer, H_X[0], H_X[3]); housing = new('fan_housing', bm, turbo)
# foot: over the motor box the housing goes on down to the box's top; behind it down onto the tab
foot = cuboid('c', H_X[0], BOX_END + 2.0, wall_l(z0) + 0.31, wall_r(z0) - 0.31, BOX_TOP, z0 + 0.1, tmp)
boolean(housing, foot, 'UNION'); drop([foot])
foot = cuboid('c', BOX_END + 2.0, H_X[2] + 0.6, *TAB_Y, BOX_TOP, z0 + 0.1, tmp); boolean(housing, foot, 'UNION'); drop([foot])
cav = bpy.data.collections.new('cav'); sc.collection.children.link(cav)
bm = bmesh.new(); prism(bm, cavity, H_X[1], H_X[2]); new('c', bm, cav)
cyl_x('c', H_X[0] - 1, H_X[3] + 1, (FAN_Y, FAN_Z), FAN_SHAFT_D + 0.3, cav)   # fan shaft runs in both end walls
cyl_z('c', COIL['z'], zt + 0.5, (WICK[0], COIL['y']), WICK[1] + 0.2, cav)     # feed tube, tank down to the coil
for xy in WIRE_XY: cyl_z('c', BOX_TOP - 1, DUCT_FLOOR + 0.5, xy, 1.2, cav)       # its wires down through the floor
for y0, y1 in ((78.0, 85.2), (100.1, 108.0)):                            # round the head-bolt bosses in the back corners
    cuboid('c', 983.3, 990.0, y0, y1, -4.6, zt + 1, cav)
boolean(housing, cav, 'DIFFERENCE'); drop(list(cav.objects)); bpy.data.collections.remove(cav)
for xy in SCREWS:                                                        # a post for each screw, then its pilot
    p_ = cyl_z('c', DUCT_FLOOR - 0.5, POST_TOP, xy, POST_D, tmp); boolean(housing, p_, 'UNION'); drop([p_])
    h = cyl_z('c', BOX_TOP - 1, POST_TOP - 0.6, xy, 1.6, tmp); boolean(housing, h, 'DIFFERENCE'); drop([h])
for stem_y, cap_y in RAILS:                                              # T-slots, open at the front face
    for y_, z_ in ((stem_y, (BOX_TOP - 1, RAIL_STEM_TOP + 0.1)), (cap_y, (RAIL_STEM_TOP - 0.1, RAIL_CAP_TOP + 0.1))):
        sl = cuboid('c', H_X[0] - 0.1, RAIL_X[1] + 0.6, y_[0] - 0.2, y_[1] + 0.2, *z_, tmp)
        boolean(housing, sl, 'DIFFERENCE'); drop([sl])
nt = cuboid('c', H_X[0] - 0.1, BP[1] + 0.3, Y0 - BP_BOSS - 0.2, Y0 + BP_BOSS + 0.2, BOX_TOP - 1, A_Z + 2.2, tmp)   # back plate's raise
boolean(housing, nt, 'DIFFERENCE'); drop([nt])
for x0, x1 in PADS:
    pk = cuboid('c', x0 - 0.1, x1 + 0.1, PAD_Y[0] - 0.1, PAD_Y[1] + 0.1, BOX_TOP - 1, PAD_TOP + 0.1, tmp)
    boolean(housing, pk, 'DIFFERENCE'); drop([pk])

# port 1, intake and exhaust, is in front of the housing by the gears and would let air past the fan:
# a plate against each wall, joined to the front wall, closes them (Marcelo: block them)
zb = -8.0
for prof in ([(wall_l(z0) + 0.3, z0), (wall_l(z0) + 1.5, z0), (wall_l(zb) + 1.5, zb), (wall_l(zb) + 0.3, zb)],
             [(wall_r(z0) - 1.5, z0), (wall_r(z0) - 0.3, z0), (wall_r(zb) - 0.3, zb), (wall_r(zb) - 1.5, zb)]):
    bm = bmesh.new(); prism(bm, prof, 928.6, H_X[0] + 0.5); pl = new('c', bm, tmp); boolean(housing, pl, 'UNION'); drop([pl])
g4 = cyl_x('c', 928.0, H_X[0], (Y0, A_Z), 2 * (MODULE * 34 / 2 + 0.4), tmp)   # room for gear 4 (32T) past the plates
boolean(housing, g4, 'DIFFERENCE'); drop([g4])
for xc in CRADLES:                                                       # coil cradles
    cr = cuboid('c', xc - 1.0, xc + 1.0, COIL['y'] - 1.9, COIL['y'] + 1.2, DUCT_FLOOR - 0.5, COIL['z'] - 0.2, tmp)   # clear of the head's wall
    boolean(housing, cr, 'UNION'); drop([cr])
    cs = cyl_x('c', xc - 1.5, xc + 1.5, (COIL['y'], COIL['z']), COIL['d'] + 0.1, tmp); boolean(housing, cs, 'DIFFERENCE'); drop([cs])
# split into the housing and its lid at the fan's axis, then the pins
lid = housing.copy(); lid.data = housing.data.copy(); turbo.objects.link(lid); lid.name = lid.data.name = 'fan_housing_lid'
up = cuboid('c', 900.0, 1000.0, 60.0, 130.0, FAN_Z, 30.0, tmp)
boolean(housing, up, 'DIFFERENCE'); boolean(lid, up, 'INTERSECT'); drop([up])
sc_ = cuboid('c', H_X[1], H_X[2], STRIP_CUT[0], STRIP_CUT[1], STRIP_CUT[2], FAN_Z + 0.1, tmp)
boolean(housing, sc_, 'DIFFERENCE'); drop([sc_])
for xy in LID_PINS:
    pn = cyl_z('c', FAN_Z - PIN_L, FAN_Z + 0.5, xy, PIN_D, tmp); boolean(lid, pn, 'UNION'); drop([pn])
    ph = cyl_z('c', FAN_Z - PIN_L - 0.3, FAN_Z + 0.1, xy, PIN_HOLE, tmp); boolean(housing, ph, 'DIFFERENCE'); drop([ph])
for i, ((x, y), zh, ztip) in enumerate(LID_SCREWS):
    zh = zt if zh is None else zh
    c_ = cyl_z('c', FAN_Z - 0.1, zh + 0.5, (x, y), 2.2, tmp); boolean(lid, c_, 'DIFFERENCE'); drop([c_])
    c_ = cyl_z('c', ztip - 0.6, FAN_Z + 0.1, (x, y), 1.6, tmp); boolean(housing, c_, 'DIFFERENCE'); drop([c_])
colour(housing, (0.56, 0.27, 0.68, 1), 'fan_housing')
colour(lid, (0.66, 0.42, 0.78, 1), 'fan_housing_lid')

# ---------- 5. cross-flow fan: a drum of curved-forward blades between discs, on the 2 mm shaft ----------
parts = bpy.data.collections.new('fanparts'); sc.collection.children.link(parts)
L = FAN_X[1] - FAN_X[0]; discs = [FAN_X[0] + 0.5, FAN_X[1] - 0.5] + [FAN_X[0] + L * k / 4 for k in (1, 2, 3)]
fan = None
for i, xc in enumerate(discs):
    t = 1.0 if i < 2 else 0.8
    bm = bmesh.new(); ring(bm, circle((0, 0), FAN_R, 64), FAN_SHAFT_D / 2, xc - t / 2, xc + t / 2, (FAN_Y, FAN_Z))
    o = new('fan_disc', bm, turbo if fan is None else parts); fan = fan or o
r_in, th = 3.6, 0.8
for k in range(BLADES):
    a = 2 * math.pi * k / BLADES; b = a + LEAN                               # leans forward
    p0 = np.array((r_in * math.cos(a), r_in * math.sin(a))); p1 = np.array(((FAN_R - 0.05) * math.cos(b), (FAN_R - 0.05) * math.sin(b)))
    d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array((-d[1], d[0])) * th / 2
    prof = [tuple(np.array((FAN_Y, FAN_Z)) + p) for p in (p0 - n, p1 - n, p1 + n, p0 + n)]
    bm = bmesh.new(); prism(bm, prof, FAN_X[0] + 0.1, FAN_X[1] - 0.1); new('blade', bm, parts)
boolean(fan, parts, 'UNION'); drop(list(parts.objects)); bpy.data.collections.remove(parts)
fan.name = fan.data.name = 'cross_flow_fan'; colour(fan, (0.18, 0.53, 0.87, 1), 'cross_flow_fan')

# ---------- 6. glycerine tank: part of the lid, an open box on its top (Marcelo: cotton goes in it) ----------
x0, x1, y0, y1, _, tz1 = TANK
tk = cuboid('c', x0, x1, y0, y1, zt - 0.2, tz1, tmp); boolean(lid, tk, 'UNION'); drop([tk])
inner = cuboid('c', x0 + 1, x1 - 1, y0 + 1, y1 - 1, zt, tz1 + 1, tmp); boolean(lid, inner, 'DIFFERENCE'); drop([inner])
n = cuboid('c', 958.6, 960.1, y1 - 1.5, y1 + 1, 5.8, tz1 + 1, tmp); boolean(lid, n, 'DIFFERENCE'); drop([n])   # rib in the rocker cover
for ny0, ny1 in ((y0 - 1, y0 + 1.5), (y1 - 2.5, y1 + 1)):                # two more ribs at x 974.5
    n = cuboid('c', 973.6, 975.6, ny0, ny1, 5.6, tz1 + 1, tmp); boolean(lid, n, 'DIFFERENCE'); drop([n])
# hose connector under the tank: fill the tube's clearance hole near the top, then a tight socket and a liquid hole
hx = (WICK[0], COIL['y'])
f_ = cyl_z('c', zt - SOCKET[1] - 0.5, zt + 0.1, hx, WICK[1] + 0.6, tmp); boolean(lid, f_, 'UNION'); drop([f_])
c_ = cyl_z('c', zt - SOCKET[1] - 1.0, zt - 0.6, hx, SOCKET[0], tmp); boolean(lid, c_, 'DIFFERENCE'); drop([c_])
c_ = cyl_z('c', zt - 1.0, zt + 0.5, hx, SOCKET[2], tmp); boolean(lid, c_, 'DIFFERENCE'); drop([c_])
colour(cyl_x('e-cig_coil', COIL['x0'], COIL['x0'] + COIL['len'], (COIL['y'], COIL['z']), COIL['d'], turbo), (0.75, 0.22, 0.17, 1), 'e-cig_coil')
tube = cyl_z('feed_tube', COIL['z'] + COIL['d'] / 2 - 0.3, zt - 0.6, hx, WICK[1], turbo)     # up into the socket
bore = cyl_z('c', COIL['z'], zt + 1.0, hx, TUBE_ID, tmp); boolean(tube, bore, 'DIFFERENCE'); drop([bore])
colour(tube, (0.9, 0.9, 0.95, 1), 'feed_tube')
# no screw objects: only their holes (Marcelo: screws are not modelled anywhere else either)
bpy.data.collections.remove(tmp)


# ---------- 7. checks ----------
def tree(o, d=(0, 0, 0)):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    return BVHTree.FromPolygons([o.matrix_world @ v.co + Vector(d) * MM for v in me.vertices], [p.vertices[:] for p in me.polygons])


new_parts = list(turbo.objects)
fixed = [o for o in sc.objects if o.type == 'MESH' and o not in new_parts and o.name not in ('Cube', 'Cylinder.001')
         and o.visible_get()]
allowed = {frozenset(p) for p in (
    ('gear_4_fan_idler_32T', 'fan_idler_pin_2_mm'), ('gear_4_spacer', 'fan_idler_pin_2_mm'), ('gear_4_spacer', 'gear_4_fan_idler_32T'), ('fan_idler_pin_2_mm', 'motor_box'), ('fan_idler_pin_2_mm', 'gear_plate'), ('middle_pin_2_mm', 'gear_plate'), ('gear_plate', 'motor_box'), ('fan_housing', 'motor_box'), ('fan_housing', 'fan_housing_lid'), ('fan_shaft_1.5_mm', 'fan_housing_lid'),
    ('feed_tube', 'fan_housing_lid'), ('e-cig_coil', 'fan_housing'),
    ('gear_6_fan_%dT' % G6, 'fan_shaft_1.5_mm'), ('cross_flow_fan', 'fan_shaft_1.5_mm'), ('fan_shaft_1.5_mm', 'fan_housing'),
    ('gear_2_38T_8T', 'middle_pin_2_mm'), ('gear_1_crank_38T', 'crank_rod_2_mm'), ('gear_3_motor_8T', '130 DC motor'),
    ('feed_tube', 'e-cig_coil'), ('feed_tube', 'fan_housing'),
    ('gear_3_motor_8T', 'gear_2_38T_8T'), ('gear_2_38T_8T', 'gear_1_crank_38T'),      # meshing teeth
    ('gear_3_motor_8T', 'gear_4_fan_idler_32T'), ('gear_4_fan_idler_32T', 'gear_6_fan_%dT' % G6))}
T = {o.name: tree(o) for o in new_parts + fixed}
for a in new_parts:
    for b in new_parts + fixed:
        if a is b or (b in new_parts and b.name < a.name) or frozenset((a.name, b.name)) in allowed: continue
        if T[a.name].overlap(T[b.name]): print('TURBO clash: %s cuts into %s' % (a.name, b.name))
head = [ob[n] for n in ('cylinder_head', 'rocker_cover', 'oil_cap')]
lift = next((dz for dz in np.arange(0.5, 40, 0.5) if any(tree(o, (0, 0, dz)).overlap(T[h.name]) for o in
             (box, ob['gear_4_fan_idler_32T'], ob['gear_plate']) for h in (ob['block'],))), None)
print('TURBO box + fan idler lifting straight up: %s' % ('free' if lift is None else 'hits the block %.1f mm up' % lift))
print('TURBO centres z: crank %.2f, middle %.2f, motor %.2f, fan idler %.2f, fan %.2f' % (ROD_Z, PIN_Z, MOT_Z, A_Z, FAN_Z))
print('TURBO motor:crank = %.1f:1, fan turns at %.2f x motor' % ((38 / 8) ** 2, 8 / G6))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('TURBO saved', OUT)
