# strip15 (Marcelo 2026-12-03): a box that carries the motor, its 10T and the middle 30T/10T, assembled outside
# the engine and dropped into the block from the top (head off). It sits on a floor added to the block, which
# sets the height at which the middle 10T meets the crank 30T on the rod, and is held by 4 M2 screws put in
# from below (sump off) through panels on the block into panels on the box (Marcelo; images/strip15-screw-panels.png).
# The crank 30T moves 5 mm back (x 928-931): block ribs at x 918-926 cover the old front gear layer from above.
# All sizes in mm, x along the crank (front = pulley = smaller x). Gears are still MODULE 0.5 placeholders.
# Usage: blender -b work/strip14.blend -P scripts/archive/strip12-17/motor_box.py -- work/strip15.blend
import sys, os, math, bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index('--') + 1]
MM = 0.001
ob = bpy.data.objects; sc = bpy.context.scene
ROD = (93.4, -52.4)                              # (y, z) of the crank rod
# the middle pin and the motor straight above the rod, 10 mm apart (MODULE 0.5, 10T + 30T): in a line, the
# middle 30T is no wider than the motor, so the whole box lifts out through the deck
PIN, MOT = (ROD[0], ROD[1] + 10.0), (ROD[0], ROD[1] + 20.0)
# OWN_GEARS=1 (Marcelo 2026-12-03, strip16): his own nylon gears. Motor 8T -> gear 2's 38T, its 8T -> gear 1's 38T
# on the rod: 11.5 + 11.5, so the motor goes 3 mm higher, straight above. His motor is 15 wide (was 16), so the
# box narrows to clear the head's rim, which its top now reaches.
OWN = os.environ.get('OWN_GEARS') == '1'
if OWN: PIN, MOT = (ROD[0], ROD[1] + 11.5), (ROD[0], ROD[1] + 23.0)
L1, L2 = (928.0, 931.0), (931.5, 934.5)          # gear layers: crank 30T + middle 10T, middle 30T + motor 10T
FP = (926.0, 927.6)                              # box front plate (x); a block shelf ends at x 925.9
if OWN: FP = (927.7, 929.3)                      # Marcelo: closer to the gears (0.1 mm off gear 2's 8T and gear 1)
FP_Y = (88.0, 100.0)                             # the front plate goes down over the crank 30T so it can't move
FP_UP_Y = (88.0, 96.0)                           # ... and is narrower above
if OWN: FP_Y = FP_UP_Y = (87.4, 99.4)            # Marcelo: one plain rectangle, no L
FP_LOW = ROD[1] + 1.5 + 0.3                      # forward, stopping just above the rod (Marcelo: up to the axle max)
BP = (935.0, 937.0)                              # box back plate (x)
SL_END = 966.0                                   # back end of the sleeve (motor body ends at 964, its rear boss at 966)
CATCH = (964.25, 964.75, 0.5)                    # catch at the back: square face at x, flat to x, height (mm)
MOTOR = (MOT[0] - 8.0, MOT[0] + 8.0, MOT[1] - 10.0, MOT[1] + 10.0)   # motor body y0 y1 z0 z1 (16 x 20)
if OWN: MOTOR = (MOT[0] - 7.5, MOT[0] + 7.5, MOT[1] - 10.0, MOT[1] + 10.0)   # measured: 15 x 20
CLEAR, TOPB = 0.1, 1.0                         # motor clearance, sleeve top and bottom plates
SIDE = (85.0, 101.8)                             # box width (y): near the top the block is only 84.6-102.0 wide
if OWN: SIDE = (85.6, 101.2)                     # the head's rim (y 85.3 and 101.45) is beside the box's top now
FLOOR_X = (939.6, 961.4)                         # floor on the block, wall to wall, 2 mm thick, the sleeve sits on it
PANEL_X = ((935.0, 939.5), (961.5, 966.0))       # screw panels, front and back: block below, box above
PANEL_IN = (88.5, 98.3)                          # the block panels reach in from the walls to here (y)
THICK = 2.0                                      # floor and block panel thickness
SCREWS = [(x, y) for x in (937.25, 963.75) for y in (86.75, 100.05)]   # M2, put in from below
HOLE, PILOT = 2.4, 1.6                           # through the block panel / into the box panel
PAD_TOP = -20.9                                  # pads on top, just under the head (head bottom -20.6)
if OWN: PAD_TOP = MOT[1] + 10.0 + 0.1 + 1.0 + 0.4  # the box's top is above the head's bottom now: 0.5 mm pads into the fan housing
DECK = (-23.0, -17.0)                            # the block's top deck (z), where the head-bolt bosses reach in
PASS = 0.1                                       # room left around the box when it goes through the deck (y)


def verts(o):
    return np.array([o.matrix_world @ v.co for v in o.data.vertices]) / MM


def move(name, x0, yz, x1=None):
    """Move an object so it starts at x0 along x with its middle at yz (and stretch it to end at x1)."""
    o = ob[name]; V = verts(o)
    if x1 is not None:
        o.scale.x *= (x1 - x0) / np.ptp(V[:, 0]); bpy.context.view_layer.update(); V = verts(o)
    c = (V.min(0) + V.max(0)) / 2
    o.location += Vector((x0 - V[:, 0].min(), yz[0] - c[1], yz[1] - c[2])) * MM; bpy.context.view_layer.update()


# 1. gears and motor to their new places
move('gear_crank_30T', L1[0], ROD); move('gear_middle_10T', L1[0], PIN)
move('gear_middle_30T', L2[0], PIN); move('gear_motor_10T', L2[0], MOT)
if OWN:                                                              # 15 wide, as measured
    ob['130 DC motor'].scale.y *= 15.0 / 16.0; bpy.context.view_layer.update()
move('130 DC motor', L1[1], MOT)                                     # shaft tip at the back of layer 1
move('middle_pin_2_mm', FP[0], PIN, BP[1])


# 2. the box, as cuboids, then holes and notches cut out
def cuboid(bm, x0, x1, y0, y1, z0, z1):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector(((x0 if v.co.x < 0 else x1) * MM, (y0 if v.co.y < 0 else y1) * MM, (z0 if v.co.z < 0 else z1) * MM))


def cylinder_x(name, x0, x1, yz, d):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(x1 - x0) * MM,
                          matrix=Matrix.Translation(((x0 + x1) / 2 * MM, yz[0] * MM, yz[1] * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def cylinder_z(name, z0, z1, xy, d):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(z1 - z0) * MM,
                          matrix=Matrix.Translation((xy[0] * MM, xy[1] * MM, (z0 + z1) / 2 * MM)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def obj(name, boxes):
    bm = bmesh.new()
    for b in boxes: cuboid(bm, *b)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def boolean(o, cutter, op):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'EXACT'; m.use_self = True
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)


iz0, iz1 = MOTOR[2] - CLEAR, MOTOR[3] + CLEAR; oz0, oz1 = iz0 - TOPB, iz1 + TOPB
# no side walls: the block is too narrow near the top. The motor is held between a top and a bottom plate,
# with a thin lip along each edge so it can't slide sideways.
parts = [] if OWN else [                                            # OWN: the front plate is a separate part (turbo.py)
    (FP[0], FP[1], *FP_UP_Y, PIN[1] - 2.5, oz1 - 5.0),                 # front plate: holds the pin
    (FP[0], FP[1], FP_Y[0], FP_Y[1], FP_LOW, PIN[1] - 2.4),            # ... and on down over the crank 30T
]
parts += [
    *([] if OWN else [(FP[0], BP[0] + 0.1, 88.0, 96.0, oz1 - 7.0, oz1 - 5.0)]),   # bar over the gears to the back plate
    (BP[0], BP[1], SIDE[0], SIDE[1], PIN[1] - 2.5, oz1),               # back plate: pin and motor boss
    (BP[1] - 0.1, SL_END, SIDE[0], SIDE[1], oz0, iz0),                 # sleeve bottom
    (BP[1] - 0.1, SL_END, SIDE[0], SIDE[1], iz1, oz1),                 # sleeve top
]
if OWN:   # Marcelo: nothing stopped the motor sliding forward (its face is 4.4 mm behind the back plate): a stop
    # wall fills the gap, with a hole for the motor's front boss
    Vm = verts(ob['130 DC motor']); FACE = Vm[np.abs(Vm[:, 1] - MOT[0]) > 4.0][:, 0].min()
    parts.append((BP[1] - 0.1, FACE - 0.1, SIDE[0], SIDE[1], iz0, iz1))
    print('BOX motor face at x %.2f: stop wall x %.2f-%.2f' % (FACE, BP[1], FACE - 0.1))
for z0, z1 in ((iz0 - 0.1, iz0 + 1.5), (iz1 - 1.5, iz1 + 0.1)):        # lips, bottom and top
    parts += [(BP[1] - 0.1, SL_END, SIDE[0], MOTOR[0] - CLEAR, z0, z1), (BP[1] - 0.1, SL_END, MOTOR[1] + CLEAR, SIDE[1], z0, z1)]
for x0, x1 in (() if OWN else ((945.0, 950.0), (959.0, 964.0))):     # pads the head presses on (OWN: a T-rail
    parts.append((x0, x1, 89.0, 97.0, oz1 - 0.1, PAD_TOP))             # made by turbo.py locates the housing instead)
# box screw panels, front and back, inside the box's width (anything wider can't pass the top opening),
# down to the bottom of the back plate; they rest on the block panels
PZ = PIN[1] - 2.5                                                      # bottom of the back plate and the panels
for x0, x1 in PANEL_X:
    parts += [(x0, x1, SIDE[0], PANEL_IN[0], PZ, oz0 + 0.1), (x0, x1, PANEL_IN[1], SIDE[1], PZ, oz0 + 0.1)]
box = obj('motor_box', parts[:1])
for p in parts[1:]:
    t = obj('t', [p]); boolean(box, t, 'UNION'); bpy.data.objects.remove(t)


def prism_x(name, prof, y0, y1):
    """A shape drawn in x-z (prof, mm), made thick from y0 to y1."""
    bm = bmesh.new(); n = len(prof)
    a = [bm.verts.new((x * MM, y0 * MM, z * MM)) for x, z in prof]; b = [bm.verts.new((x * MM, y1 * MM, z * MM)) for x, z in prof]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


# catches at the back end (Marcelo: back and front; the front is the back plate the motor's face sits on):
# a ramp the motor rides over going in, and a square face behind it that stops it sliding back out.
# The top and bottom plates bend a little to let it past.
x0, x1, h = CATCH
for zw, s_ in ((iz1, -1), (iz0, 1)):
    t = prism_x('t', [(x0, zw + 0.2 * -s_), (x0, zw + s_ * h), (x1, zw + s_ * h), (SL_END, zw + 0.2 * -s_)], 88.0, 98.8)
    boolean(box, t, 'UNION'); bpy.data.objects.remove(t)
cut = [cylinder_x('c', FP[0] - 1, BP[1] + 1, PIN, 2.0),               # pin: tight in both plates
       cylinder_x('c', BP[0] - 1, (FACE if OWN else BP[1]) + 1, MOT, 6.6)]   # motor front boss
cut += [cylinder_z('c', PZ - 1, iz0 - 0.1, xy, PILOT) for xy in SCREWS]  # pilot holes, stopping under the motor
for c in cut: boolean(box, c, 'DIFFERENCE'); bpy.data.objects.remove(c)
coll = bpy.data.collections.new('Motor box'); sc.collection.children.link(coll)
sc.collection.objects.unlink(box); coll.objects.link(box)
box.color = (0.56, 0.27, 0.68, 1); mat = bpy.data.materials.new('motor_box'); mat.diffuse_color = box.color; box.data.materials.append(mat)


# 3. the floor and the block screw panels, joined to the block. Each follows the block's inside wall along x
# (the walls lean out going down and have two rib recesses), reaching 0.6 mm into it.
blk = ob['block']
TB0 = BVHTree.FromPolygons([blk.matrix_world @ v.co for v in blk.data.vertices], [p.vertices[:] for p in blk.data.polygons])


def wall_y(side, x, z):
    r = TB0.ray_cast(Vector((x * MM, ROD[0] * MM, z * MM)), Vector((0, side, 0)), 0.06)
    return r[0].y / MM


def slab(bm, x0, x1, ztop, yin_l, yin_r):
    """A plate from x0 to x1, THICK down from ztop. yin_l/yin_r: its inner edges, or None to reach the wall."""
    xs = np.linspace(x0, x1, max(2, int((x1 - x0) / 0.5) + 1)); zm = ztop - THICK / 2
    left = [wall_y(-1, x, zm) - 0.6 for x in xs]; right = [wall_y(1, x, zm) + 0.6 for x in xs]
    pieces = []
    if yin_l is None: pieces.append([(x, l) for x, l in zip(xs, left)] + [(x, r) for x, r in zip(xs[::-1], right[::-1])])
    else:
        pieces.append([(x, l) for x, l in zip(xs, left)] + [(x1, yin_l), (x0, yin_l)])
        pieces.append([(x0, yin_r), (x1, yin_r)] + [(x, r) for x, r in zip(xs[::-1], right[::-1])])
    for poly in pieces:
        top = [bm.verts.new((x * MM, y * MM, ztop * MM)) for x, y in poly]
        bot = [bm.verts.new((x * MM, y * MM, (ztop - THICK) * MM)) for x, y in poly]
        bm.faces.new(top); bm.faces.new(bot[::-1]); n = len(poly)
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((bot[i], bot[j], top[j], top[i]))


bm = bmesh.new()
slab(bm, *FLOOR_X, oz0, None, None)
for x0, x1 in PANEL_X: slab(bm, x0, x1, PZ, *PANEL_IN)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('mounts'); bm.to_mesh(me); bm.free()
mounts = bpy.data.objects.new('mounts', me); sc.collection.objects.link(mounts)
for xy in SCREWS:                                                      # clearance holes for the screws
    c = cylinder_z('c', PZ - THICK - 1, PZ + 0.5, xy, HOLE); boolean(mounts, c, 'DIFFERENCE'); bpy.data.objects.remove(c)
me = mounts.data; me.transform(blk.matrix_world.inverted()); mounts.matrix_world = blk.matrix_world
for o in sc.objects: o.select_set(o in (blk, mounts))
bpy.context.view_layer.objects.active = blk; bpy.ops.object.join()
block = blk


# 4. the head-bolt bosses round the deck opening reach in to y 85.2 and 101.1, and the motor is 85.4-101.4
# wide: shave them back to the box's width (+ PASS), over the box's length, so it lifts out (Marcelo: shave).
# The block is not a closed solid, so the cut is made on a patch of it (as cut_holes.py) and welded back.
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
    c = obj('deck_cut', [(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])])
    m_ = patch.modifiers.new('b', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = c
    m_.solver = 'EXACT'; m_.use_hole_tolerant = True; m_.use_self = True
    me = bpy.data.meshes.new_from_object(patch.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    patch.modifiers.clear(); old = patch.data; patch.data = me; bpy.data.meshes.remove(old); bpy.data.objects.remove(c)
    for x in sc.objects: x.select_set(x in (o, patch))
    bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=1e-7); bpy.ops.object.mode_set(mode='OBJECT')
    print('BOX deck: shaved a patch of %d faces' % n)


patch_cut(block, (FP[0] - 0.3, SIDE[0] - PASS, DECK[0]), (SL_END + 0.3, SIDE[1] + PASS, DECK[1]))


# 5. checks
def tree(o, dz=0.0):
    return BVHTree.FromPolygons([o.matrix_world @ v.co + Vector((0, 0, dz * MM)) for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


TB = tree(block)
print('BOX clash with the block in place:', bool(tree(box).overlap(TB)))
lift = next((dz for dz in np.arange(0.5, 32, 0.5) if tree(box, dz).overlap(TB)), None)
print('BOX lifting straight up: %s' % ('free all the way out' if lift is None else 'hits the block %.1f mm up' % lift))
for n in ('gear_crank_30T', 'gear_middle_10T', 'gear_middle_30T', 'gear_motor_10T', '130 DC motor', 'crank_rod_3_mm'):
    print('BOX %-16s clash with box: %s, with block: %s' % (n, bool(tree(ob[n]).overlap(tree(box))), bool(tree(ob[n]).overlap(TB))))
for xy in SCREWS:      # straight up a screw line: through the block's hole, then the first thing is the top of the pilot
    hit = BVHTree.FromPolygons([o.matrix_world @ v.co for o in (block, box) for v in o.data.vertices],
                               [tuple(i + (0 if o is block else len(block.data.vertices)) for i in p.vertices) for o in (block, box) for p in o.data.polygons]
                               ).ray_cast(Vector((xy[0] * MM, xy[1] * MM, (PZ - THICK - 3) * MM)), Vector((0, 0, 1)), 0.02)
    print('BOX screw at x %.2f y %.2f: first hit going up at z %.2f (pilot top %.2f)' % (*xy, hit[0].z / MM if hit[0] else float('nan'), iz0 - 0.1))
ys = verts(box)
print('BOX size x %.1f-%.1f y %.1f-%.1f z %.1f-%.1f' % (*[f(ys[:, i]) for i in range(3) for f in (np.min, np.max)],))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('BOX saved', OUT)
