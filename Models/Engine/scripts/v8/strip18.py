# strip18 (Marcelo 2026-12-04), run on his re-saved strip17 (collections 'Gear box', 'Air tunnel' and their
# 'Not printed ...' children):
# - the gear plate's two pin holes no longer go through: each pin sits in a pot, a closed cup standing out of
#   the plate's front face, open only on the gear side, so the pin can't slide out of the front;
# - gear_4_spacer is joined into the gear plate (one part);
# - print colours: motor_box, fan_housing, fan_housing_lid, gear_plate black; cross_flow_fan red;
# - the two pins start at the pots' floors.
# Prints anything the gear plate cuts into and lifts the gear plate straight up out of the block.
# Usage: blender -b work/strip17.blend -P scripts/v8/strip18.py -- work/strip18.blend
import sys, math, bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

MM = 0.001
FP = (927.7, 929.3)                     # gear plate (x), as turbo.py
Y0, PIN_Z, A_Z = 93.4, -40.9, -19.4     # pins: gear 2's (middle) and gear 4's (fan idler)
GEAR4_X0 = 933.0                        # gear 4's front face; the spacer stops 0.05 short of it
SPACER = (4.0, 2.1)                     # as turbo.py: outside, bore
POT_D, POT_OUT, POT_CAP = 4.0, 2.0, 0.6  # pot: outside, how far it stands out of the front face, closed end
PIN_D = 2.0                             # hole the pin sits in
PIN_END = 937.0                         # the pins' back end stays in the back plate
BLACK, RED = (0.02, 0.02, 0.02, 1), (0.8, 0.05, 0.05, 1)
OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects


def cyl_x(x0, x1, yz, d, seg=48):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(x1 - x0) * MM,
                          matrix=Matrix.Translation(((x0 + x1) / 2 * MM, yz[0] * MM, yz[1] * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); return o


def boolean(target, tool, op):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = tool; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool)


def paint(o, c, name):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name); mat.diffuse_color = c
    o.data.materials.clear(); o.data.materials.append(mat); o.color = c


gp = ob['gear_plate']
floor = FP[0] - POT_OUT + POT_CAP
for z in (PIN_Z, A_Z):
    boolean(gp, cyl_x(FP[0] - POT_OUT, FP[1] - 0.1, (Y0, z), POT_D), 'UNION')        # pot, filling the old hole too
boolean(gp, cyl_x(FP[1] - 0.1, GEAR4_X0 - 0.05, (Y0, A_Z), SPACER[0]), 'UNION')        # the spacer, now part of it
bpy.data.objects.remove(ob['gear_4_spacer'])
boolean(gp, cyl_x(FP[1] - 0.01, GEAR4_X0, (Y0, A_Z), SPACER[1]), 'DIFFERENCE')        # spacer bore
for z in (PIN_Z, A_Z):
    boolean(gp, cyl_x(floor, FP[1] + 0.01, (Y0, z), PIN_D), 'DIFFERENCE')            # blind hole
print('S18 pots: %.1f out of the front face, %.1f closed end, pin hole %.1f deep' % (POT_OUT, POT_CAP, FP[1] - floor))

for n in ('middle_pin_2_mm', 'fan_idler_pin_2_mm'):                                  # pins start at the pot floor
    o = ob[n]; z = PIN_Z if n.startswith('middle') else A_Z
    new = cyl_x(floor + 0.01, PIN_END, (Y0, z), 2.0, 32)
    o.data = new.data; o.matrix_world = Matrix.Identity(4); bpy.data.objects.remove(new)
    print('S18 %s: x %.2f-%.2f' % (n, floor + 0.01, PIN_END))

for n in ('motor_box', 'fan_housing', 'fan_housing_lid', 'gear_plate'): paint(ob[n], BLACK, 'print_black')
paint(ob['cross_flow_fan'], RED, 'print_red')
for n in ('middle_pin_2_mm', 'fan_idler_pin_2_mm'): paint(ob[n], (0.55, 0.55, 0.58, 1), 'steel')


def tree(o, off=0.0):
    return BVHTree.FromPolygons([o.matrix_world @ v.co + Vector((0, 0, off * MM)) for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])


ok = {'middle_pin_2_mm', 'fan_idler_pin_2_mm', 'motor_box'}   # pins sit in it, it screws to the box
t = tree(gp)
for o in ob:
    if o.type == 'MESH' and o is not gp and o.name not in ok and o.data.polygons and tree(o).overlap(t):
        print('S18 clash: gear_plate cuts into', o.name)
fixed = [tree(ob[n]) for n in ('block', 'cylinder_head')]
hit = next((dz for dz in np.arange(0.5, 60, 0.5) if any(f.overlap(tree(gp, dz)) for f in fixed)), None)
print('S18 gear plate lifting straight up:', 'free' if hit is None else 'hits at %.1f mm' % hit)

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S18 saved', OUT)
