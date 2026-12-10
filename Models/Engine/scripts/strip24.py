import os
# strip24 (Marcelo 2026-12-05), on strip23, after the tunnel test print:
# 1. One dovetail latch instead of the two T-rails: the T-slots needed support that was hard to clear. The rail
#    stands on the box's raise round gear 4's pin (y 91.2-95.6, top z -17.4), x 935.2-938.7, 1.2 high, 4.3 wide
#    at its foot (the raise's width) and 6.8 at its top (45 deg sides). The housing's slot is 0.2 bigger all round,
#    open at the front, its sides going on from the raise pocket's walls, with a 7.4 mm flat roof, so it prints without support. The old rails and slots are gone.
# 2. Both end walls of the housing broke on the test print: each is 2 mm thicker inwards (front 935-941.5, back
#    980-985.8), in the housing and the lid, made by stretching the wall's inner 0.5 mm.
# 3. The fan is 4 mm shorter (x 942-979.5) and simpler: 5 blades 1 mm thick on a 4.4 mm hub, 2 end discs 1.2 thick,
#    1 middle disc, and a boss (6 across, 3 long) inside each end; bored 2.1 for a 2 mm rod, and the end walls
#    bored 2.3 for it (was 12 blades 0.8 thick, 5 discs, 1.5 shaft).
# Prints thin walls and open edges of the designed parts, clashes, and saves a copy.
# Usage: blender -b work/strip23.blend -P scripts/strip24.py -- work/strip24.blend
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


def boolean(target, tool, op, self_=False):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = tool; m.solver = 'EXACT'
    m.use_self = self_ or target.name in ('motor_box', 'gear_plate')   # touching faces left open edges without it (fan_housing gets 3 with it)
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
FAN_X = (942.0, 979.5); FAN_R, HUB_D, BLADES, LEAN = 5.5, 4.4, 5, -0.45
ROD_HOLE = 2.1                              # 2 mm rod, a tight fit (Marcelo)
BOSS_D, BOSS_L = 6.0, 3.0                   # a boss each end round the rod


def extend_wall(o, x0, x1, to, yz=(78, 110, -25, 10)):
    """o's slab x0..x1 stretched along x so its far face goes from x1 to `to` (one union, nothing face to face)."""
    slab = o.copy(); slab.data = o.data.copy(); bpy.context.scene.collection.objects.link(slab)
    boolean(slab, cuboid(x0, x1, *yz), 'INTERSECT')
    fixed = x0 if to > x1 else x1; moving = x1 if to > x1 else x0; k = (to - fixed) / (moving - fixed)
    for v in slab.data.vertices:
        w = slab.matrix_world @ v.co; w.x = (fixed + (w.x / MM - fixed) * k) * MM; v.co = slab.matrix_world.inverted() @ w
    boolean(o, slab, 'UNION', o.name == 'fan_housing')   # open edges otherwise (the lid is clean without)


def prism_x(x0, x1, prof):
    """A prism along x with the y-z polygon prof."""
    bm = bmesh.new(); n = len(prof)
    v = [bm.verts.new((x * MM, y * MM, z * MM)) for x in (x0, x1) for y, z in prof]
    bm.faces.new(v[:n]); bm.faces.new(v[n:])
    for i in range(n): bm.faces.new((v[i], v[(i + 1) % n], v[n + (i + 1) % n], v[n + i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mesh_obj(bm)


# ---------- latch: one dovetail ----------
boolean(mb, cuboid(935.0, 938.85, 87.4, 91.1, -18.3, -15.1), 'DIFFERENCE')       # old rails off
boolean(mb, cuboid(935.0, 938.85, 95.7, 99.4, -18.3, -15.1), 'DIFFERENCE')
boolean(fh, cuboid(935.0, 938.9, 87.4, 91.0, -18.3, -15.1), 'UNION')            # old slots filled
boolean(fh, cuboid(935.0, 938.9, 95.8, 99.4, -18.3, -15.1), 'UNION')
Y, ZB, ZT = 93.4, -17.4, -16.2
boolean(mb, prism_x(935.2, 938.7, [(Y - 2.15, ZB - 0.05), (Y + 2.15, ZB - 0.05), (Y + 3.4, ZT), (Y - 3.4, ZT)]), 'UNION')
# the slot's sides carry on from the raise pocket's walls (y 91.0, 95.8): a narrower foot left a sliver under 0.3 mm
boolean(fh, prism_x(934.8, 938.9, [(Y - 2.4, -17.3), (Y + 2.4, -17.3), (Y + 3.7, -16.0), (Y - 3.7, -16.0)]), 'DIFFERENCE')

# ---------- motor box top: the other 0.5 mm off over the motor ----------
# v10's motor didn't fit with the top 1 mm too thick; strip22 took off only 0.5. Now 1.0 thick (z -19.3..-18.3),
# same footprint as strip22's cut, clear of the back plate (Marcelo)
boolean(mb, cuboid(941.3, 967.0, 85.7, 101.1, -19.85, -19.3), 'DIFFERENCE')

# ---------- end walls 2 mm thicker ----------
# slab bounds per part: each is the one that leaves no open edges (the housing's cavity end faces are at 939.5
# and 982, so its slabs stay 0.05 off them; the lid's are clean on them)
extend_wall(fh, 939.0, 939.45, 941.5); extend_wall(fh, 982.05, 982.55, 980.0)
extend_wall(lid, 939.0, 939.5, 941.5); extend_wall(lid, 982.0, 982.5, 980.0)

# ---------- fan: 5 blades on a hub, for a 2 mm rod ----------
# Each piece is its own solid and joined one by one (a first try put the discs and hub in one mesh, overlapping,
# and the union kept only the blades). A boss each end, inside the drum, holds the rod (Marcelo).
fan = ob['cross_flow_fan']; fy, fz = FAN_YZ
xm = (FAN_X[0] + FAN_X[1]) / 2
new = cyl_x(FAN_X[0], FAN_X[1], FAN_YZ, HUB_D)
pieces = [cyl_x(FAN_X[0], FAN_X[0] + 1.2, FAN_YZ, 2 * FAN_R), cyl_x(FAN_X[1] - 1.2, FAN_X[1], FAN_YZ, 2 * FAN_R),
          cyl_x(xm - 0.5, xm + 0.5, FAN_YZ, 2 * FAN_R),
          cyl_x(FAN_X[0] + 1.0, FAN_X[0] + 1.0 + BOSS_L, FAN_YZ, BOSS_D), cyl_x(FAN_X[1] - 1.0 - BOSS_L, FAN_X[1] - 1.0, FAN_YZ, BOSS_D)]
for k in range(BLADES):
    a = 2 * math.pi * k / BLADES; b = a + LEAN; r0, r1, th = HUB_D / 2 - 0.3, FAN_R - 0.3, 1.0   # tips inside the rim: at 0.05 the corners grazed it
    p0 = np.array((r0 * math.cos(a), r0 * math.sin(a))); p1 = np.array((r1 * math.cos(b), r1 * math.sin(b)))
    d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array((-d[1], d[0])) * th / 2
    pieces.append(prism_x(FAN_X[0] + 0.6, FAN_X[1] - 0.6, [tuple(np.array((fy, fz)) + p) for p in (p0 - n, p1 - n, p1 + n, p0 + n)]))
for p in pieces: boolean(new, p, 'UNION')
boolean(new, cyl_x(FAN_X[0] - 1, FAN_X[1] + 1, FAN_YZ, ROD_HOLE), 'DIFFERENCE')
bmn = bmesh.new(); bmn.from_mesh(new.data); bmn.transform(new.matrix_world); bpy.data.objects.remove(new)
# the boss crossing the disc's inner face left a 3-edge sliver there; merging near vertices closes it
bmesh.ops.remove_doubles(bmn, verts=bmn.verts, dist=0.0005 * MM)
set_mesh(fan, bmn)
# the rod goes through the housing's and lid's end walls: holes 2.3 (was for the 1.5 shaft)
for o in (fh, lid):
    boolean(o, cyl_x(925.0, 990.0, FAN_YZ, 2.3), 'DIFFERENCE', o.name == 'fan_housing')
# the shaft is now a 2 mm rod, and gear 6's bore 2.0 to take it (both were 1.5; Marcelo)
sh = ob['fan_shaft_1.5_mm']; rod = cyl_x(928.5, 985.8, FAN_YZ, 2.0)
bm2 = bmesh.new(); bm2.from_mesh(rod.data); bm2.transform(rod.matrix_world); bpy.data.objects.remove(rod)
set_mesh(sh, bm2); sh.name = sh.data.name = 'fan_shaft_2_mm'
boolean(ob['gear_6_fan_10T'], cyl_x(925.0, 940.0, FAN_YZ, 2.0), 'DIFFERENCE')

# ---------- glycerine tank: plain box (Marcelo 2026-12-05) ----------
# Four flat 1 mm walls, rim flat at z 5.0, and the air tunnel's top panel (z -1.54) as the only floor: no steps,
# notches or levels. Long sides are flat top to bottom at y 83.1 / 102.9 (rocker cover skirt at 82.7 / 103.1).
# Shape from Marcelo's own drawing (source/tank-lid-marcelo.blend), rebuilt from boxes: his mesh broke booleans.
boolean(lid, cuboid(945.5, 986.5, 82.0, 105.0, -1.54, 7.0), 'DIFFERENCE')            # old tank off, floor kept
boolean(lid, cuboid(934.0, 987.0, 102.9, 106.0, -10.0, 7.0), 'DIFFERENCE')           # near side flat
boolean(lid, cuboid(934.0, 987.0, 79.0, 83.1, -10.0, 7.0), 'DIFFERENCE')             # far side flat
tank = cuboid(946.0, 985.8, 83.1, 102.9, -1.6, 5.0)
boolean(tank, cuboid(947.0, 984.8, 84.1, 101.9, -1.54, 7.0), 'DIFFERENCE')
boolean(lid, tank, 'UNION')
boolean(lid, cuboid(957.8, 960.2, 98.5, 100.9, -2.1, -1.54), 'UNION')                # feed hole plugged, Marcelo drills it
# Back end filled flat to the lid's bottom (no corner notches). The cylinder head bosses under it come up to -3.4,
# so they are cut down to -4.7 to make room; the fill reaches x 982.4 so the floor beside it is not 0.06 thick.
boolean(bpy.data.objects['cylinder_head'], cuboid(982.2, 986.0, 82.9, 103.1, -4.7, -1.0), 'DIFFERENCE')
boolean(lid, cuboid(982.4, 985.8, 83.1, 102.9, -4.6, -1.54), 'UNION')
boolean(lid, cuboid(947.0, 984.8, 84.1, 101.9, -1.54, 7.0), 'DIFFERENCE')            # one flat floor inside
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
for o in (mb, gp, fh, lid, fan):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    T = np.array([[tuple(o.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
    bm = bmesh.new(); bm.from_mesh(o.data); opn = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print('S24 %s: thinner than %.1f mm: %.1f mm2, open edges %d' % (o.name, checkstl.THIN, checkstl.thin_area(T), opn))


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


ok = {('motor_box', 'gear_plate'), ('motor_box', 'fan_housing'), ('fan_housing', 'motor_box'),
      ('motor_box', '130 DC motor'),   # the top now 0.9 into the model motor: the real one is 1 mm lower (Marcelo)
      ('motor_box', 'block'), ('motor_box', 'cylinder_head'),   # the scans: shape.py CLEAR_BOXES makes the room
      ('motor_box', 'fan_idler_pin_2_mm'), ('motor_box', 'middle_pin_2_mm'), ('fan_housing', 'fan_shaft_2_mm'),
      ('fan_housing', 'fan_housing_lid'), ('fan_housing', 'feed_tube'),
      ('gear_plate', 'motor_box'), ('gear_plate', 'fan_idler_pin_2_mm'), ('gear_plate', 'middle_pin_2_mm'),
      ('gear_plate', 'crank_rod_2_mm'),   # the U touches the rod, as asked
      ('gear_plate', 'block'), ('gear_plate', 'cylinder_head'),
      ('fan_housing_lid', 'fan_housing'), ('fan_housing_lid', 'fan_shaft_2_mm'), ('fan_housing_lid', 'feed_tube')}
for a in (mb, gp, fh, lid):
    ta = tree(a)
    for b in ob:
        if b.type == 'MESH' and b is not a and b.data.polygons and (a.name, b.name) not in ok and ta.overlap(tree(b)):
            print('S24 clash: %s cuts into %s' % (a.name, b.name))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S24 saved', OUT)
