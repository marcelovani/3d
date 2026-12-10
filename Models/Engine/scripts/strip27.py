# strip27 (Marcelo 2026-12-10), on strip26: gears 3 and 6 swapped (10T on the motor, 8T on the fan), everything at the
# distance the teeth need. Sizes: images/motor-box-gears-3.png, checked by Marcelo.
# 1. Motor up 0.5 (z -28.9), gear 4's pin up 1.0 (-18.4), fan up 0.48 (-8.86). Crank and middle pin stay.
#    So in motor_box the floor, the motor's ceiling, its hole and the pillars go up 0.5 and the top edge 0.48; the
#    tunnel's floor stays (heights are moved by `shift`, a joined-up line, so nothing tears).
# 2. The bump behind the motor moves back to x 966.45 for the real 25 mm body.
# 3. A middle strip of the front leg bar runs back to x 941.5 (block notch: shape.py). The pin holes 16, 17 (motor_box) and
#    47 (gear 4's cup) are only 2 mm deep: Marcelo drills the rest.
# 4. The screw/peg holes in the leg bars and tunnel end walls, and the plate's top arm, are filled (Marcelo drills).
# 5. gear_plate: gear 4's cup is 1.7 long (was 3.4), the fan rod's hole 2.3 (was 1.7), a face pocket for the motor's gear
#    (5.9 long) too. fan_housing_lid goes up with the fan, its rim stays at z 5.0.
# Usage: blender -b work/strip26.blend -P scripts/strip27.py -- work/strip27.blend
import sys, os, math, bpy, bmesh, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checkstl

MM = 0.001
OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects
Y0, A_Z, PIN_Z, MOT_Z, ROD_Z = 93.4, -18.4, -40.9, -28.9, -52.4   # gear 4's pin, middle pin, motor, crank rod
OLD_A, OLD_FAN = (Y0, -19.4), (90.4, -9.34)
FAN_YZ = (90.4, -8.86)
OLD_FLOOR = -39.5                           # the motor's floor, -39.0 once moved
MODULE = 0.5


def mesh_obj(bm):
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); return o


def cuboid(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM))
                        @ Matrix.Diagonal(((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM, 1)))
    return mesh_obj(bm)


def cyl_bm(x0, x1, yz, d):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(x1 - x0) * MM,
                          matrix=Matrix.Translation(((x0 + x1) / 2 * MM, yz[0] * MM, yz[1] * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return bm


def cyl_x(x0, x1, yz, d): return mesh_obj(cyl_bm(x0, x1, yz, d))


def prism_y(y0, y1, prof):
    """A prism along y with the x-z polygon prof."""
    bm = bmesh.new(); n = len(prof)
    a, b = ([bm.verts.new((x * MM, y * MM, z * MM)) for x, z in prof] for y in (y0, y1))
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mesh_obj(bm)


def boolean(target, tool, op):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = tool
    m.solver = 'MANIFOLD'                                   # EXACT left open edges in motor_box
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(tool)


def shift(o, points):
    """Move o's vertices up by the line through points (old z, mm up)."""
    z, up = zip(*points); bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    for v in bm.verts: v.co.z += float(np.interp(v.co.z / MM, z, up)) * MM
    set_mesh(o, bm)


def set_mesh(o, bm):
    bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update()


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


def gear(name, new, parts_, yz):
    bm = bmesh.new()
    for teeth, x0, x1 in parts_: ring(bm, outline(teeth), 1.0, x0, x1, yz)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); set_mesh(ob[name], bm); ob[name].name = new


mb, gp, lid = ob['motor_box'], ob['gear_plate'], ob['fan_housing_lid']

# ---------- motor box ----------
# All but gear 4's pin hole is done at the old heights and moved by the shift: booleans after it left open edges.
boolean(mb, cyl_x(935.0, 938.7, OLD_A, 2.3), 'UNION')                          # gear 4's pin's old hole
boolean(mb, cuboid(964.0, 966.0, 87.5, 99.3, OLD_FLOOR, -38.0), 'DIFFERENCE')  # the old bump
boolean(mb, cuboid(970.5, 977.0, 86.0, 101.0, -19.2, -17.4), 'UNION')          # old screw holes' marks, just above the ceiling now
for x, y, z0, z1 in ((937.25, 86.75, -43.4, -40.0), (937.25, 100.05, -43.4, -40.0), (963.75, 86.75, -43.4, -40.0), (963.75, 100.05, -43.4, -40.0),
                     (937.25, 86.3, -14.2, -9.34), (937.25, 100.4, -14.2, -9.34), (983.9, 87.6, -14.2, -9.34), (983.9, 98.0, -14.2, -9.34)):
    boolean(mb, cuboid(x - 0.9, x + 0.9, y - 0.9, y + 0.9, z0, z1), 'UNION')
boolean(mb, cyl_x(935.3, 938.8, (Y0, PIN_Z), 2.3), 'UNION')                     # the middle pin's old hole
boolean(mb, cuboid(935.3, 941.5, 89.4, 97.4, -43.4, -40.2), 'UNION')           # the strip for the middle pin (from 938 it left a cut)
boolean(mb, cyl_x(934.0, 937.0, (Y0, PIN_Z), 2.05), 'DIFFERENCE')
F, H = OLD_FLOOR, OLD_FLOOR + 1.08
boolean(mb, prism_y(84.9, 101.9, [(965.0, -40.5), (966.0, -40.5), (968.2, -39.85), (968.2, F), (965.0, F)]), 'UNION')
boolean(mb, prism_y(88.0, 98.8, [(966.45, F - 0.2), (966.45, H), (966.95, H), (968.1, F), (968.1, F - 0.2)]), 'UNION')
shift(mb, [(-50, 0), (-39.85, 0), (OLD_FLOOR, 0.5), (-19.3, 0.5), (-17.85, 0), (-16.5, 0), (-10.6, 0.48), (20, 0.48)])
boolean(mb, cyl_x(934.0, 937.0, (Y0, A_Z), 2.05), 'DIFFERENCE')

# ---------- gear plate ----------
boolean(gp, cuboid(929.0, 933.0, 90.0, 97.0, -23.0, -15.0), 'DIFFERENCE')      # gear 4's cup, both sides, off
boolean(gp, cuboid(925.0, 926.7, 90.0, 97.0, -23.0, -15.0), 'DIFFERENCE')
boolean(gp, cyl_x(926.7, 929.0, OLD_A, 2.6), 'UNION')
boolean(gp, cuboid(926.7, 929.0, 88.5, 94.5, -14.0, -4.0), 'UNION')            # the fan rod's hole and gear 6's pocket
boolean(gp, cuboid(936.0, 938.7, 92.0, 94.8, -1.42, 0.6), 'UNION')             # the arm's hole
shift(gp, [(-99, 0), (-38.5, 0), (-33, 0.5), (-26, 0.5), (-9, 0.48), (20, 0.48)])
boolean(gp, cyl_x(925.7, 930.7, (Y0, A_Z), 4.0), 'UNION')
boolean(gp, cyl_x(928.7, 931.0, (Y0, A_Z), 2.1), 'DIFFERENCE')
boolean(gp, cyl_x(928.7, 930.0, FAN_YZ, 7.2), 'DIFFERENCE')
boolean(gp, cyl_x(927.85, 929.5, FAN_YZ, 2.3), 'DIFFERENCE')
boolean(gp, cyl_x(928.7, 930.0, (Y0, MOT_Z), 7.2), 'DIFFERENCE')               # the motor's gear is 5.9 long, 6.0 of room

# ---------- lid, fan and its rod, motor ----------
shift(lid, [(-99, 0.48), (-1.0, 0.48), (5.0, 0), (20, 0)])
for n, dz in (('cross_flow_fan', 0.48), ('fan_shaft_2_mm', 0.48), ('130 DC motor', 0.5)):
    ob[n].matrix_world = Matrix.Translation((0, 0, dz * MM)) @ ob[n].matrix_world
bpy.context.view_layer.update()

# ---------- gears and pins ----------
m, f = ob['gear_6_fan_10T'], ob['gear_3_motor_8T']
gear('gear_6_fan_10T', 'gear_6_motor_10T', [(10, 929.0, 934.9)], (Y0, MOT_Z))
gear('gear_3_motor_8T', 'gear_3_fan_8T', [(8, 929.9, 934.9)], FAN_YZ)
gear('gear_4_fan_idler_32T', 'gear_4_fan_idler_32T', [(None, 930.9, 933.4), (32, 933.4, 934.9)], (Y0, A_Z))
gear('gear_1_crank_38T', 'gear_1_crank_38T', [(None, 929.05, 930.05), (38, 930.05, 931.65), (None, 931.65, 933.15)], (Y0, ROD_Z))
set_mesh(ob['fan_idler_pin_2_mm'], cyl_bm(928.71, 936.9, (Y0, A_Z), 2.0))
set_mesh(ob['middle_pin_2_mm'], cyl_bm(926.31, 936.9, (Y0, PIN_Z), 2.0))
bpy.context.view_layer.update()

# boolean boxes have no material: their faces go to the part's own colour
for o in (mb, gp, lid):
    empty = {i for i, s in enumerate(o.material_slots) if s.material is None}
    if not empty: continue
    keep = min(set(range(len(o.material_slots))) - empty)
    for p in o.data.polygons:
        if p.material_index in empty: p.material_index = keep
    bpy.context.view_layer.objects.active = o
    for i in sorted(empty, reverse=True):
        o.active_material_index = i; bpy.ops.object.material_slot_remove()

# ---------- checks ----------
for o in (mb, gp, lid):
    me = o.data; me.calc_loop_triangles()
    T = np.array([[tuple(o.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
    bm = bmesh.new(); bm.from_mesh(me); opn = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume() * 1e9
    seen = set(); n = 0
    for v in bm.verts:
        if v in seen: continue
        n += 1; todo = [v]; seen.add(v)
        while todo:
            for e in todo.pop().link_edges:
                for w in e.verts:
                    if w not in seen: seen.add(w); todo.append(w)
    bm.free()
    print('S27 %s: thinner than %.1f mm: %.1f mm2, open edges %d, pieces %d, %.0f mm3' % (o.name, checkstl.THIN, checkstl.thin_area(T), opn, n, vol))


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


for a in (mb, gp, lid):
    ta = tree(a)
    for b in ob:
        if b.type == 'MESH' and b is not a and b.data.polygons:
            k = len(ta.overlap(tree(b)))
            if k: print('S27 touches: %s / %s (%d)' % (a.name, b.name, k))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S27 saved', OUT)
