# Gear drive for strip12 (Marcelo 2026-12-02): the DC motor turns the crank rod, which carries the crank
# pulley and the flywheel, through two pairs of gears on a middle pin (motor 10T -> middle 30T, middle 10T
# -> crank 30T: 9:1). The gears stand for Marcelo's nylon gears: set MODULE, teeth, widths and bores to
# their measured sizes and rerun. Positions are read from strip12 (crank pulley and flywheel axis, motor shaft).
#
# Writes <out>.blend and <out>.obj, in strip12's units (1 unit = 1 m, shown as cm), already in place,
# so File > Import (OBJ) or File > Append (blend, collection 'gear_drive') drops them where they belong.
# Usage: blender -b work/strip12.blend -P scripts/archive/strip12-17/gear_drive.py -- <out without extension>
import sys, math, bpy, bmesh, numpy as np
from mathutils import Vector, Matrix

MM = 0.001                      # strip12: 1 unit = 1 m
MODULE = 0.5                    # tooth size, mm (placeholder until the nylon gears are measured)
SMALL, BIG = 10, 30             # teeth
WIDTH = 3.0                     # gear thickness, mm
GAP = 0.5                       # between the two planes of gears, mm
ROD_D, PIN_D, MOTOR_SHAFT_D = 3.0, 2.0, 2.0    # crank rod, middle pin, motor shaft, mm
MOTOR = '130 DC motor'

OUT = sys.argv[sys.argv.index('--') + 1]


def bbox(o):
    P = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) / MM
    return P.min(0), P.max(0)


# crank axis: the centre of the crank pulley and of the flywheel (they share it)
pl, ph = bbox(bpy.data.objects['crank_pulley'])
fl, fh = bbox(bpy.data.objects['flywheel'])
crank = np.array([((pl + ph) / 2)[1], ((pl + ph) / 2)[2]])
rod_x = (pl[0] - 4, fh[0] + 4)
# motor shaft: the thin end of the motor, pointing to -x
m = bpy.data.objects[MOTOR]
V = np.array([m.matrix_world @ v.co for v in m.data.vertices]) / MM
tip = V[:, 0].min()
shaft = V[V[:, 0] < tip + 3]
motor = np.array([(shaft[:, 1].min() + shaft[:, 1].max()) / 2, (shaft[:, 2].min() + shaft[:, 2].max()) / 2])

# middle pin: MODULE*(SMALL+BIG)/2 from both the motor shaft and the crank rod
c = MODULE * (SMALL + BIG) / 2
d = np.linalg.norm(crank - motor)
if d > 2 * c: raise SystemExit('motor is %.1f mm from the crank: too far for two pairs of module %.2f' % (d, MODULE))
mid = (crank + motor) / 2
u = (crank - motor) / d; perp = np.array([-u[1], u[0]])
h = math.sqrt(c * c - (d / 2) ** 2)
block = bbox(bpy.data.objects['block'])
centre_y = (block[0][1] + block[1][1]) / 2
pin = max((mid + perp * h, mid - perp * h), key=lambda p: -abs(p[0] - centre_y))   # the side nearer the block's middle

# two planes: plane 1 on the motor shaft (motor 10T + middle 30T), plane 2 in front of it (middle 10T + crank 30T)
p1 = (tip + 0.5, tip + 0.5 + WIDTH)
p2 = (p1[0] - GAP - WIDTH, p1[0] - GAP)


def gear(name, teeth, x0, x1, yz, bore, colour):
    r = MODULE * teeth / 2; ra = r + MODULE; rf = r - 1.25 * MODULE
    outline = []
    for i in range(teeth):
        for f, rr in ((0.1, rf), (0.22, ra), (0.38, ra), (0.5, rf)):
            t = 2 * math.pi * (i + f) / teeth
            outline.append((rr * math.cos(t), rr * math.sin(t)))
    return ring(name, outline, bore / 2, x0, x1, yz, colour)


def ring(name, outline, hole_r, x0, x1, yz, colour):
    """A flat shape with a round hole, made thick along x, centred on (y, z)."""
    bm = bmesh.new(); n = len(outline)
    rings = []
    for x in (x0, x1):
        o = [bm.verts.new((x * MM, (yz[0] + a) * MM, (yz[1] + b) * MM)) for a, b in outline]
        hh = [bm.verts.new((x * MM, (yz[0] + hole_r * math.cos(2 * math.pi * k / n)) * MM,
                            (yz[1] + hole_r * math.sin(2 * math.pi * k / n)) * MM)) for k in range(n)]
        rings.append((o, hh))
    (o0, h0), (o1, h1) = rings
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((o0[k], o0[j], o1[j], o1[k]))      # outside
        bm.faces.new((h0[k], h1[k], h1[j], h0[j]))      # hole
        bm.faces.new((o0[k], h0[k], h0[j], o0[j]))      # face at x0
        bm.faces.new((o1[k], o1[j], h1[j], h1[k]))      # face at x1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = colour
    mat = bpy.data.materials.new(name); mat.diffuse_color = colour; me.materials.append(mat)
    return ob


def rod(name, d, x0, x1, yz, colour):
    circle = [(d / 2 * math.cos(2 * math.pi * k / 32), d / 2 * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    return ring(name, circle, 0.0001, x0, x1, yz, colour)


GREEN, LIGHT, STEEL = (0.18, 0.62, 0.36, 1), (0.36, 0.76, 0.54, 1), (0.55, 0.55, 0.58, 1)
parts = [
    gear('gear motor %dT' % SMALL, SMALL, *p1, motor, MOTOR_SHAFT_D, GREEN),
    gear('gear middle %dT' % BIG, BIG, *p1, pin, PIN_D, LIGHT),
    gear('gear middle %dT' % SMALL, SMALL, *p2, pin, PIN_D, GREEN),
    gear('gear crank %dT' % BIG, BIG, *p2, crank, ROD_D, LIGHT),
    rod('crank rod %g mm' % ROD_D, ROD_D, *rod_x, crank, STEEL),
    rod('middle pin %g mm' % PIN_D, PIN_D, p2[0] - 3, p1[1] + 3, pin, STEEL),
]

# a file with only the drive in it, for importing
for o in [o for o in bpy.data.objects if o not in parts]: bpy.data.objects.remove(o)
coll = bpy.data.collections.new('gear_drive'); bpy.context.scene.collection.children.link(coll)
for o in parts: coll.objects.link(o)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT + '.blend')
bpy.ops.wm.obj_export(filepath=OUT + '.obj', forward_axis='Y', up_axis='Z', export_materials=True)
print('GEAR crank axis y %.1f z %.1f | motor y %.1f z %.1f (%.1f mm apart) | middle pin y %.1f z %.1f' % (
    *crank, *motor, d, *pin))
print('GEAR planes x %.1f-%.1f and %.1f-%.1f | rod x %.1f-%.1f | ratio %d:1' % (*p1, *p2, *rod_x, (BIG // SMALL) ** 2))
