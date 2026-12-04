# strip20 (Marcelo 2026-12-04), on strip19: walls too thin to print (checkstl.py's thin-wall check, 0.3 mm),
# in the designed parts:
# - motor_box: the side walls beside the motor were 0.2 mm (y 85.6-85.8 and 101.0-101.2). They can't be
#   thicker: outward the head's rim (y 85.3 / 101.45), inward the motor (15.0 wide). Marcelo: remove them. The
#   motor is held by the floor, the top, the stop wall and the screws.
# - motor_box: the 4 screw pilot holes stopped 0.1 mm under the floor's top (z -39.5): now 0.6 (an M2 x 4 from
#   below reaches z -41.4).
# - motor_box: gear 4's pin hole ran 1 mm past the back plate (to x 938, under the box top), leaving 0.1 mm
#   over it. The pin ends at x 937: the last 1 mm of hole is filled.
# - fan_housing: the two T-rail slots ran to x 939.3, 0.2 mm short of the fan cavity (939.5). The rails end at
#   938.7: the slots now end at 938.9 (0.2 clear of the rails), so the wall there is 0.6 and the fan stays sealed.
# - fan_housing: two 0.02 mm fins where the port-1 plates meet the walls (x 928.6-935, y 85.15 and 101.62) go.
# - fan_housing: the coil cradles' lips were 0.2-0.3 mm at their tips; each is thickened outward to 0.8 mm,
#   then the coil (4.5 mm) is cut back out with 0.05 mm round it.
# - gear 6 (not printed) turned 13.5 deg so its teeth clear gear 4's, as turbo.py.
# Prints what is left thinner than checkstl.THIN in each part, clashes, and saves a copy.
# Usage: blender -b work/strip19.blend -P scripts/strip20.py -- work/strip20.blend
import sys, os, math, bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checkstl

MM = 0.001
OUT = sys.argv[sys.argv.index('--') + 1]
ob = bpy.data.objects
Y0, A_Z = 93.4, -19.4                       # gear 4's pin
COIL_YZ, COIL_D = (99.7, -13.0), 4.5        # e-cig coil, along x
CRADLE_X = ((953.0, 955.0), (963.0, 965.0))


def mesh_obj(bm):
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); return o


def cuboid(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM))
                        @ Matrix.Diagonal(((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM, 1)))
    return mesh_obj(bm)


def cyl_x(x0, x1, yz, d):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(x1 - x0) * MM,
                          matrix=Matrix.Translation(((x0 + x1) / 2 * MM, yz[0] * MM, yz[1] * MM)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return mesh_obj(bm)


def cyl_z(z0, z1, xy, d):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=d / 2 * MM, radius2=d / 2 * MM, depth=(z1 - z0) * MM,
                          matrix=Matrix.Translation((xy[0] * MM, xy[1] * MM, (z0 + z1) / 2 * MM)))
    return mesh_obj(bm)


def boolean(target, tool, op):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = tool; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(tool)


mb, fh = ob['motor_box'], ob['fan_housing']
# motor box: side walls beside the motor go (cut a little into the empty inside; floor and top untouched)
for y0, y1 in ((85.5, 85.9), (100.9, 101.3)):
    boolean(mb, cuboid(941.33, 966.0, y0, y1, -39.5, -19.3), 'DIFFERENCE')
boolean(mb, cyl_x(937.0, 938.1, (Y0, A_Z), 2.1), 'UNION')                 # gear 4's pin hole stops at the pin
for x in (937.25, 963.75):                                                # the 4 pilot holes stop 0.6 under the floor's top
    for y in (86.75, 100.05):
        boolean(mb, cyl_z(-40.1, -39.55, (x, y), 1.7), 'UNION')
# fan housing: rail slots end 0.2 past the rails; port-plate fins; cradle lips
boolean(fh, cuboid(938.9, 939.55, 87.3, 101.45, -17.25, -15.15), 'UNION')
for y0, y1 in ((84.9, 85.3), (101.5, 101.8)):
    boolean(fh, cuboid(928.5, 935.1, y0, y1, -16.1, -15.85), 'DIFFERENCE')
for x0, x1 in CRADLE_X:
    boolean(fh, cuboid(x0, x1, 96.9, 98.3, -15.6, -14.2), 'UNION')
boolean(fh, cyl_x(950.0, 968.0, COIL_YZ, COIL_D + 0.1), 'DIFFERENCE')

# gear 6 (not printed) turned 13.5 deg about its own axis so its teeth sit between gear 4's (turbo.py does it;
# the strip17 Marcelo re-saved was from before that). Only matters for the clash and slide checks.
g6 = ob['gear_6_fan_10T']; V = np.array([g6.matrix_world @ v.co for v in g6.data.vertices])
c = Vector((V.min(0) + V.max(0)) / 2)
g6.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(13.5), 4, 'X') @ Matrix.Translation(-c) @ g6.matrix_world
bpy.context.view_layer.update()
print('S20 gear 6 overlaps gear 4:', bool(BVHTree.FromPolygons([g6.matrix_world @ v.co for v in g6.data.vertices], [p.vertices[:] for p in g6.data.polygons])
      .overlap(BVHTree.FromPolygons([ob['gear_4_fan_idler_32T'].matrix_world @ v.co for v in ob['gear_4_fan_idler_32T'].data.vertices],
                                    [p.vertices[:] for p in ob['gear_4_fan_idler_32T'].data.polygons]))))

# check: thin walls left (in mm, as checkstl reads them), clashes with every other mesh
for o in (mb, fh):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    T = np.array([[tuple(o.matrix_world @ me.vertices[i].co / MM) for i in t.vertices] for t in me.loop_triangles], np.float32)
    bm = bmesh.new(); bm.from_mesh(o.data); opn = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    print('S20 %s: thinner than %.1f mm: %.1f mm2, open edges %d' % (o.name, checkstl.THIN, checkstl.thin_area(T), opn))


def tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


ok = {('motor_box', 'gear_plate'), ('motor_box', 'fan_housing'), ('fan_housing', 'motor_box'), ('motor_box', '130 DC motor'),
      ('motor_box', 'block'),   # touching, as in strip19 (the box sits on the block, the housing on the box)
      ('motor_box', 'fan_idler_pin_2_mm'), ('motor_box', 'middle_pin_2_mm'), ('fan_housing', 'fan_shaft_1.5_mm'),
      ('fan_housing', 'fan_housing_lid'), ('fan_housing', 'feed_tube')}
for a in (mb, fh):
    ta = tree(a)
    for b in ob:
        if b.type == 'MESH' and b is not a and b.data.polygons and (a.name, b.name) not in ok and ta.overlap(tree(b)):
            print('S20 clash: %s cuts into %s' % (a.name, b.name))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('S20 saved', OUT)
