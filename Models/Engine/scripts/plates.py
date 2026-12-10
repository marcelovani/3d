# Print plates (Marcelo 2026-11-22): every part of one colour on the bed together, each turned to need
# the least support, so one print does the whole colour.
#   1. Orientation: 26 candidates per part, each face, edge and corner direction of a cube pointing down.
#      For each, the support needed is estimated as the volume under every face steeper than SUPPORT_ANGLE
#      (Cura's Creality profile at 0.28 mm layers: 35 degrees), down to the part below it or to the bed.
#      Rays go down the candidate direction on the part as it is, so the mesh is never rotated to test.
#      The least support wins. Within 5% of it, the lower print wins.
#   2. Turn about the vertical to the smallest footprint, then pack the footprints on the bed (biggest
#      first, lowest-left free spot on a 1 mm grid, GAP mm apart, either way round). Whatever doesn't fit
#      goes on another plate.
#   3. The packed group is centred on the bed, and the bed's centre is the origin.
# Parts in shape.PRINT_DOWN (the manifolds) keep that direction: their channels were shaped for it.
# Parts in PLATE_DOWN keep the direction given there, for printing reasons only (Marcelo 2026-12-05):
#   fan_housing_lid  open side up, so no support fills the air tunnel (v10 test print).
#   gear_plate       flat on its front face: standing on its edge it cracked along its layer lines (v10).
# Writes <scan dir>/plates/plate-<colour>[-n].stl (centred, stlout.py) and plate-<colour>[-n].blend (that
# plate's parts on its bed, mm), and prints each part's choice.
# Usage: blender -b <scan dir>/main/engine.blend -P plates.py
# A test plate of chosen parts only (Marcelo 2026-12-04: the motor box and gear plate, to try the gears):
#   PLATE_ONLY=motor_box,gear_plate PLATE_TAG=gearbox blender -b <scan dir>/main/engine.blend -P plates.py
#   writes plate-gearbox.stl and .blend; the colour plates are left as they are.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, colours, stlout, blendio
from shape import PRINT_DOWN     # parts whose print direction is fixed (manifold channels: pointed roofs on top)
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

PLATE_DOWN = {'fan_housing_lid': (0, 0, 1), 'gear_plate': (-1, 0, 0)}     # the side that goes on the bed, as the part sits in the engine

BED = (220.0, 220.0)    # mm, Ender 3 Pro
MARGIN = 8.0            # mm kept free at the bed edges (skirt, brim, support brim)
GAP = 6.0               # mm between parts
SUPPORT_ANGLE = 35.0    # degrees from vertical; steeper faces need support
MAX_RAYS = 30000        # rays per orientation (overhang faces are sampled by area beyond this)
OUT = os.path.join(os.path.dirname(os.path.dirname(bpy.data.filepath)), 'plates')   # <scan dir>/plates
os.makedirs(OUT, exist_ok=True)


def candidates():
    d = set()
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                if (x, y, z) != (0, 0, 0): d.add((x, y, z))
    return [Vector(v).normalized() for v in sorted(d)]


def mesh_arrays(o):
    me = o.data; n = len(me.polygons)
    nrm = np.empty(n * 3, np.float32); me.polygons.foreach_get('normal', nrm)
    cen = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', cen)
    area = np.empty(n, np.float32); me.polygons.foreach_get('area', area)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    return nrm.reshape(-1, 3), cen.reshape(-1, 3), area, co.reshape(-1, 3)


def support(o, arrays, tree, d, rng):
    """Support volume (cm3 of space under overhangs) if direction d points down onto the bed, and the height."""
    nrm, cen, area, co = arrays
    dn = np.array(d, np.float32)
    s = nrm @ dn                                    # > 0: the face looks down
    over = np.nonzero(s > math.sin(math.radians(SUPPORT_ANGLE)))[0]
    level = (co @ dn).max()                         # the bed, along d
    height = level - (co @ dn).min()
    if len(over) == 0: return 0.0, height
    w = area[over] * s[over]                        # area seen from below
    if len(over) > MAX_RAYS:
        pick = rng.choice(len(over), MAX_RAYS, replace=True, p=w / w.sum()); scale = w.sum() / MAX_RAYS
        idx = over[pick]; wts = np.full(MAX_RAYS, scale, np.float32)
    else:
        idx = over; wts = w
    vol = 0.0
    for i, wt in zip(idx, wts):
        c = Vector(cen[i]) + d * 1e-3
        hit = tree.ray_cast(c, d)
        h = hit[3] if hit[0] is not None else (level - float(cen[i] @ dn))
        vol += wt * h
    return vol / 1000.0, height


def place_down(o, d):
    """Rotate o so d points down, turn it about z to the smallest footprint, and stand it at the origin."""
    R = d.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4()
    o.data.transform(R); o.data.update()
    co = np.array([v.co for v in o.data.vertices])[:, :2]
    best = None
    for a in range(0, 90, 5):
        t = math.radians(a); c, s = math.cos(t), math.sin(t)
        p = co @ np.array([[c, s], [-s, c]])
        ext = p.max(0) - p.min(0)
        if best is None or ext[0] * ext[1] < best[0]: best = (ext[0] * ext[1], a)
    o.data.transform(Matrix.Rotation(math.radians(best[1]), 4, 'Z')); o.data.update()
    v = np.array([vv.co for vv in o.data.vertices]); lo = v.min(0)
    o.data.transform(Matrix.Translation(Vector((-lo[0], -lo[1], -lo[2])))); o.data.update()
    hi = v.max(0) - lo
    return float(hi[0]), float(hi[1]), float(hi[2])


def pack(items):
    """items: [(name, w, h)]. Biggest first, each at the lowest, then leftmost, free spot on a 1 mm grid of
    the bed, either way round, GAP mm from the others. Returns plates of [(name, x, y, turned)]."""
    W, H = int(BED[0] - 2 * MARGIN), int(BED[1] - 2 * MARGIN); g = int(math.ceil(GAP))
    todo = sorted(items, key=lambda t: -t[1] * t[2]); plates = []
    while todo:
        occ = np.zeros((W, H), bool); placed = []; rest = []
        for name, w, h in todo:
            best = None
            for turned, (a, b) in ((False, (w, h)), (True, (h, w))):
                a_, b_ = int(math.ceil(a)), int(math.ceil(b))
                if a_ > W or b_ > H: continue
                S = np.zeros((W + 1, H + 1), np.int32); S[1:, 1:] = occ.cumsum(0).cumsum(1)
                R = S[a_:, b_:] - S[:W - a_ + 1, b_:] - S[a_:, :H - b_ + 1] + S[:W - a_ + 1, :H - b_ + 1]
                free = np.argwhere(R == 0)
                if len(free) == 0: continue
                x, y = min(free.tolist(), key=lambda t: (t[1] + b_, t[0]))
                if best is None or (y + b_, x) < (best[1] + best[4], best[0]): best = (x, y, turned, a_, b_)
            if best is None: rest.append((name, w, h)); continue
            x, y, turned, a_, b_ = best
            occ[max(0, x - g):x + a_ + g, max(0, y - g):y + b_ + g] = True
            placed.append((name, float(x), float(y), turned))
        if not placed: raise SystemExit('does not fit on the bed: ' + ', '.join(n for n, _, _ in rest))
        plates.append(placed); todo = rest
    return plates


bpy.context.preferences.filepaths.save_version = 0
rng = np.random.default_rng(1)
ONLY = [n for n in os.environ.get('PLATE_ONLY', '').split(',') if n]
parts = [o for o in bpy.data.objects if o.type == 'MESH' and (not ONLY or o.name in ONLY)]
if ONLY and sorted(o.name for o in parts) != sorted(ONLY): raise SystemExit('PLATE_ONLY: no part named %s' % sorted(set(ONLY) - {o.name for o in parts}))
dims = {}
for o in parts:
    o.data = o.data.copy()                      # never touch the assembled mesh
    arrays = mesh_arrays(o)
    tree = BVHTree.FromPolygons([tuple(v) for v in arrays[3]], [tuple(p.vertices) for p in o.data.polygons])
    res = [(d,) + support(o, arrays, tree, d, rng) for d in candidates()]
    least = min(r[1] for r in res)
    d, vol, height = min((r for r in res if r[1] <= least * 1.05 + 0.05), key=lambda r: r[2])
    fixed = PRINT_DOWN.get(o.name) or PLATE_DOWN.get(o.name)   # shape.py's channels, or a printing choice
    if fixed:
        d, vol, height = min(res, key=lambda r: (Vector(fixed).normalized() - r[0]).length)
    worst = max(r[1] for r in res)
    if ONLY:                                    # test plate: show every way it could print, best first
        for r in sorted(res, key=lambda r: r[1]):
            print('PLATE   %-18s down %-22s support %5.1f cm3, height %5.1f mm' % (o.name, tuple(round(x, 2) for x in r[0]), r[1], r[2]), flush=True)
    dims[o.name] = place_down(o, d)
    print('PLATE %-18s down %-15s support %5.1f cm3 (worst way %5.1f), height %5.1f mm, footprint %.0f x %.0f mm'
          % (o.name, tuple(round(x, 2) for x in d), vol, worst, dims[o.name][2], dims[o.name][0], dims[o.name][1]), flush=True)

scene = bpy.context.scene
for coll in list(bpy.data.collections): bpy.data.collections.remove(coll)
tags = []
groups = [(os.environ.get('PLATE_TAG', 'test'), ONLY)] if ONLY else \
    [(c, [o.name for o in parts if colours.colour_of(o.name) == c]) for c in colours.RGBA]
for c, names in groups:
    if not names: continue
    for n_, plate in enumerate(pack([(n, dims[n][0], dims[n][1]) for n in names]), 1):
        tag = c if n_ == 1 else '%s-%d' % (c, n_)
        coll = bpy.data.collections.new('plate-' + tag); scene.collection.children.link(coll)
        objs = []
        for name, x, y, turned in plate:
            o = bpy.data.objects[name]
            if turned:
                o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))
                v = np.array([vv.co for vv in o.data.vertices]); lo = v.min(0)
                o.data.transform(Matrix.Translation(Vector((-lo[0], -lo[1], 0)))); o.data.update()
            o.location = (MARGIN + x - BED[0] / 2, MARGIN + y - BED[1] / 2, 0)   # bed centre at the origin
            for u in list(o.users_collection): u.objects.unlink(o)
            coll.objects.link(o); objs.append(o)
        # centre the packed group on the bed
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(cc) for o in objs for cc in o.bound_box]
        for o in objs:
            o.location.x -= (min(p.x for p in pts) + max(p.x for p in pts)) / 2
            o.location.y -= (min(p.y for p in pts) + max(p.y for p in pts)) / 2
        # the bed, for the plate's .blend
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.01))
        bed = bpy.context.object; bed.scale = (BED[0], BED[1], 1); bed.name = 'bed-' + tag
        for u in list(bed.users_collection): u.objects.unlink(bed)
        coll.objects.link(bed)
        bpy.context.view_layer.update()
        stlout.export(objs, os.path.join(OUT, 'plate-%s.stl' % tag))
        print('PLATE plate-%s: %s' % (tag, ', '.join(n for n, *_ in plate)), flush=True)
        tags.append(tag)
# one .blend per plate: only that plate's collection linked in the scene when it is saved
colls = {t: bpy.data.collections['plate-' + t] for t in tags}
for t in tags:
    for u, cl in colls.items():
        if u != t and cl.name in scene.collection.children: scene.collection.children.unlink(cl)
    if colls[t].name not in scene.collection.children: scene.collection.children.link(colls[t])
    blendio.frame_view([o for o in colls[t].objects if o.type == 'MESH'])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'plate-%s.blend' % t), copy=True)
    print('PLATE saved', os.path.join(OUT, 'plate-%s.blend' % t), flush=True)
