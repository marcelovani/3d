# Place the 'Gears' collection of strip12 so the motor drives the crank (Marcelo 2026-12-02): motor 10T ->
# middle 30T, middle 10T -> crank 30T on a middle pin (9:1), the crank 30T on the rod through the crank
# pulley and the flywheel. Saves a copy; the source file is not changed.
#
# The motor shaft is put MOTOR_DIST mm from the crank axis, MOTOR_ANGLE degrees round it (90 = straight
# above, 0 = towards +y), tip at x MOTOR_TIP_X mm, pointing to the front (-x). Environment overrides:
# MOTOR_DIST, MOTOR_ANGLE, MOTOR_TIP_X. With the engine at 15 cm the motor fitted 75-105 degrees; at 10 cm
# only 90 degrees with the tip at x 925-945 (below the crank it cuts into the sump, elsewhere the block),
# and only at 19.8 mm: nearer, the middle 30T cuts into the block. Gears are moved, never resized: their
# sizes come from scripts/archive/strip12-17/gear_drive.py (MODULE 0.5 placeholders until the nylon gears are measured).
# Prints any part of the drive that cuts into another part of the engine.
# Usage: blender -b work/strip13.blend -P scripts/archive/strip12-17/place_gears.py -- work/strip13.blend
import sys, os, math, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MM = 0.001
MODULE, SMALL, BIG, WIDTH, GAP = 0.5, 10, 30, 3.0, 0.5      # as gear_drive.py
MOTOR = '130 DC motor'
MOTOR_DIST = float(os.environ.get('MOTOR_DIST', 19.8))       # at most MODULE * (SMALL + BIG) = 20
MOTOR_ANGLE = float(os.environ.get('MOTOR_ANGLE', 90))
MOTOR_TIP_X = float(os.environ.get('MOTOR_TIP_X', 935))
OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects


def verts(o):
    return np.array([o.matrix_world @ v.co for v in o.data.vertices]) / MM


def centre(o):
    V = verts(o); return (V.min(0) + V.max(0)) / 2


def move(o, target):
    """Move o so the middle of its box is at target (mm)."""
    o.location += Vector((np.asarray(target) - centre(o)) * MM)
    bpy.context.view_layer.update()


# crank axis, middle pin and the two gear planes, as gear_drive.py works them out
pl = verts(ob['crank_pulley']); fl = verts(ob['flywheel'])
crank = ((pl.min(0) + pl.max(0)) / 2)[1:]
a = math.radians(MOTOR_ANGLE); motor = crank + MOTOR_DIST * np.array([math.cos(a), math.sin(a)])
m = ob[MOTOR]; V = verts(m); tip = V[:, 0].min(); sh = V[V[:, 0] < tip + 2.5]
now = np.array([tip, sh[:, 1].mean(), sh[:, 2].mean()])
m.location += Vector((np.array([MOTOR_TIP_X, *motor]) - now) * MM); bpy.context.view_layer.update()
c = MODULE * (SMALL + BIG) / 2; d = np.linalg.norm(crank - motor)
u = (crank - motor) / d; perp = np.array([-u[1], u[0]]); h = math.sqrt(c * c - (d / 2) ** 2)
bl = verts(ob['block']); cy = (bl[:, 1].min() + bl[:, 1].max()) / 2
pins = sorted(((crank + motor) / 2 + perp * h, (crank + motor) / 2 - perp * h), key=lambda p: abs(p[0] - cy))
pin = pins[int(os.environ.get('PIN_SIDE', 0))]     # 0: the side nearer the block's middle, 1: the other side
p1 = MOTOR_TIP_X + 0.5 + WIDTH / 2
p2 = p1 - WIDTH - GAP
rod_x = (pl[:, 0].min() - 4 + fl[:, 0].max() + 4) / 2

move(ob['gear_motor_10T'], (p1, *motor))
move(ob['gear_middle_30T'], (p1, *pin))
move(ob['gear_middle_10T'], (p2, *pin))
move(ob['gear_crank_30T'], (p2, *crank))
move(ob['middle_pin_2_mm'], ((p2 - WIDTH / 2 - 3 + p1 + WIDTH / 2 + 3) / 2, *pin))
rod = ob['crank_rod_3_mm']; R = verts(rod)                # the rod runs from 4 mm before the pulley to 4 mm past the flywheel
want = fl[:, 0].max() + 4 - (pl[:, 0].min() - 4)
rod.scale.x *= want / np.ptp(R[:, 0]); bpy.context.view_layer.update()
move(rod, (rod_x, *crank))
print('PLACE crank y %.1f z %.1f | motor y %.1f z %.1f, %.1f mm apart | pin y %.1f z %.1f | 9:1' % (*crank, *motor, d, *pin))


def bvh(o):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    return t


drive = list(bpy.data.collections['Gears'].objects)
others = [o for o in ob if o.type == 'MESH' and o not in drive and o.name not in ('Cylinder', 'Axel')]
trees = {o.name: bvh(o) for o in drive + others}
for a in drive:
    for b in others:
        if trees[a.name].overlap(trees[b.name]): print('PLACE clash: %s cuts into %s' % (a.name, b.name))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('PLACE saved', OUT)
