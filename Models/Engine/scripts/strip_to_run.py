# Get a strip file ready for scripts/run.sh (Marcelo 2026-12-04: every STL must be right; the engine's own
# parts in a strip file are open source surfaces that only run.sh's scan turns into solids).
#   1. <src>: the engine's own parts only (the names in scripts/colours.py ENGINE), '.001' dropped, all shown.
#   2. <out>/parts: an engine part whose mesh is the same as in PREV_SRC gets PREV_OUT's scan (STL and .blend)
#      copied, so run.sh skips it; a changed one is left for run.sh to scan. RESCAN=block,cylinder_head scans
#      those again anyway: a change to scripts/shape.py changes the scan, not the mesh (strip21, 2026-12-05).
#   3. <out>/parts: every closed mesh outside the 'Not printed' collections that is not an engine part (motor
#      box, gear plate, fan housing and lid, cross-flow fan) is written as it is, not scanned (the scan's
#      0.08-0.25 mm voxels would blur its 1.6-2 mm holes), in the scan's frame: mm, the source's min corner at 0.
# Usage: PREV_SRC=source/engine-simplified-v8.blend PREV_OUT=output/v8 \
#        blender -b work/strip18.blend -P scripts/strip_to_run.py -- source/engine-simplified-v9.blend output/v9
import sys, os, shutil, hashlib, bpy, bmesh, numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colours, stlout

SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
PREV_SRC, PREV_OUT = os.environ.get('PREV_SRC'), os.environ.get('PREV_OUT')
RESCAN = set(filter(None, os.environ.get('RESCAN', '').split(',')))
P = os.path.join(OUT, 'parts'); os.makedirs(P, exist_ok=True)
ENGINE = set(colours.ENGINE)


def world(o):
    """o's world matrix from its parents' local ones: a library-loaded object has no world matrix yet, and
    in the strip files some parts hang off the imported model's empties (exhaust_manifold)."""
    return (world(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix.Identity(4)) @ o.matrix_basis


def key(o):
    """Vertices (world, m) and faces. Compared with a 1 micron tolerance, not exactly: a part whose parent was
    baked in (exhaust_manifold in a v9 source) differs from the strip file in the last float digits."""
    M = world(o)
    return (np.array([M @ v.co for v in o.data.vertices]), np.array([i for p in o.data.polygons for i in p.vertices]))


def same(a, b):
    return a[0].shape == b[0].shape and np.array_equal(a[1], b[1]) and np.allclose(a[0], b[0], rtol=0, atol=1e-6)


def closed(o):
    bm = bmesh.new(); bm.from_mesh(o.data); n = sum(1 for e in bm.edges if not e.is_manifold); bm.free(); return n == 0


engine, extra = {}, []
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.data.polygons or any(c.name.startswith('Not printed') for c in o.users_collection):
        continue
    n = o.name.split('.')[0]
    if n in ENGINE: engine[n] = o
    elif closed(o): extra.append(o)
    else: print('PREP skipped %s: open and not an engine part' % o.name)
keys = {n: key(o) for n, o in engine.items()}
V = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in engine.values()])
lo = V.min(0)                                                   # scan.py: (world - lo) * 1000

# 2. reuse the previous scans of unchanged parts
if PREV_SRC:
    with bpy.data.libraries.load(PREV_SRC) as (src, dst): dst.objects = [n for n in src.objects if n.split('.')[0] in ENGINE]
    for o in dst.objects:
        n = o.name.split('.')[0]
        if n in RESCAN and n in keys: print('PREP %s: RESCAN, to scan' % n)
        elif o.type == 'MESH' and n in keys and same(key(o), keys[n]):
            for ext in ('.stl', '.blend'): shutil.copy(os.path.join(PREV_OUT, 'parts', n + ext), os.path.join(P, n + ext))
            print('PREP %s: unchanged, %s scan reused' % (n, PREV_OUT))
        elif n in keys: print('PREP %s: changed, to scan' % n)
        bpy.data.objects.remove(o)

# 3. the new parts, as they are, in the scan's frame
for o in extra:
    n = o.name.split('.')[0]
    o.name = n + '_strip'                                       # free the name: the part file's object must be n
    me = o.data.copy(); me.transform(Matrix.Translation(-lo) @ o.matrix_world); me.transform(Matrix.Scale(1000, 4))
    p = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(p)
    bpy.data.libraries.write(os.path.join(P, n + '.blend'), {p}, fake_user=True)
    stlout.export([p], os.path.join(P, n + '.stl'))
    bpy.data.objects.remove(p)
    print('PREP %s: written as it is (%s)' % (n, colours.colour_of(n)))

# 1. the source for run.sh: engine parts only, each baked where it is (its parent empty is deleted with the
# rest: 2026-12-04 the exhaust moved 1.2 m that way and dragged the scan's frame with it)
for o in engine.values():
    M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M
for o in list(bpy.data.objects):
    if o.name.split('.')[0] not in ENGINE or o.type != 'MESH': bpy.data.objects.remove(o)
for o in bpy.data.objects:
    o.name = o.name.split('.')[0]; o.hide_set(False); o.hide_viewport = False; o.hide_render = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=SRC, copy=True)
print('PREP source %s: %s' % (SRC, ', '.join(sorted(engine))))
