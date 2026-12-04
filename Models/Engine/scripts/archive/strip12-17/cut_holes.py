# Cut hole1..hole8 out of cylinder_head (Marcelo 2026-12-03), saving a copy. The head is not a closed solid
# (thousands of open edges, sheets inside it), so a boolean on the whole head leaves sheets standing in some
# holes, and the tolerant boolean on all of it runs out of memory. So each hole is cut from a small patch of
# the head around it (MARGIN mm), with Exact + hole tolerant + self intersection (then Float, then plain Exact,
# if a sheet is still standing in the hole), and the patch is welded back.
# Each hole is then checked: 12 rays along it, inside its radius, must not hit the head.
# Usage: blender -b work/strip13.blend -P scripts/archive/strip12-17/cut_holes.py -- work/strip14.blend
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT = sys.argv[sys.argv.index('--') + 1]
MARGIN = 2.0
PASSES = 3
SOLVERS = (('EXACT', True), ('FLOAT', None), ('EXACT', False))     # tried in turn on each patch
ob = bpy.data.objects; head = ob['cylinder_head']; sc = bpy.context.scene
holes = sorted((o for o in ob if o.name.startswith('hole') and o.type == 'MESH'), key=lambda o: o.name)


def box(o):
    V = np.array([o.matrix_world @ v.co for v in o.data.vertices]); return V.min(0), V.max(0)


def blocked(h, o):
    T = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    lo, hi = box(h); c = (lo + hi) / 2
    ax = int(np.argmax(hi - lo)); r = np.sort(hi - lo)[1] / 2; q = [i for i in range(3) if i != ax]; n = 0
    for k in range(12):
        t = 2 * np.pi * k / 12; p = c.copy(); p[q[0]] += 0.7 * r * np.cos(t); p[q[1]] += 0.7 * r * np.sin(t); p[ax] = lo[ax]
        d = Vector((0, 0, 0)); d[ax] = 1; n += T.ray_cast(Vector(p), d, hi[ax] - lo[ax])[0] is not None
    return n


def select_only(objs, active):
    for o in sc.objects: o.select_set(o in objs)
    bpy.context.view_layer.objects.active = active


n0 = len(head.data.polygons)
# every patch is cut by all the holes at once: a big face can reach into two holes' patches, and cutting it
# for one hole alone can close the other again
cutters = bpy.data.collections.new('cutters')
for h in holes: cutters.objects.link(h)
todo = holes
for rnd in range(PASSES):      # a hole still blocked is tried again on the head as it now is
    for h in todo:
        lo, hi = box(h); m = MARGIN * 0.001; lo -= m; hi += m
        # the patch: every face that reaches into the hole's box (+ MARGIN)
        mw = head.matrix_world
        bm = bmesh.new(); bm.from_mesh(head.data)
        for f in bm.faces:      # faces whose own box overlaps it: big faces crossing the hole count too
            P = np.array([mw @ v.co for v in f.verts]); f.select = bool(np.all(P.max(0) >= lo) and np.all(P.min(0) <= hi))
        nsel = sum(f.select for f in bm.faces); bm.to_mesh(head.data); bm.free()
        if not nsel:
            print('CUT %s misses the head' % h.name); continue
        select_only([head], head)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.separate(type='SELECTED')
        bpy.ops.object.mode_set(mode='OBJECT')
        patch = [o for o in bpy.context.selected_objects if o != head][0]
        orig = patch.data
        for solver in SOLVERS:      # the first that leaves the hole clear
            b = patch.modifiers.new('cut', 'BOOLEAN'); b.operation = 'DIFFERENCE'
            b.operand_type = 'COLLECTION'; b.collection = cutters
            b.solver = solver[0]
            if solver[0] == 'EXACT': b.use_hole_tolerant = b.use_self = solver[1]
            me = bpy.data.meshes.new_from_object(patch.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            patch.modifiers.clear(); patch.data = me
            if len(me.polygons) and not any(blocked(k, patch) for k in holes): break
            patch.data = orig; bpy.data.meshes.remove(me)
        if patch.data is not orig: bpy.data.meshes.remove(orig)
        # weld the patch back: its edge vertices sit exactly where the head's are
        select_only([head, patch], head); bpy.ops.object.join()
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles(threshold=1e-7); bpy.ops.object.mode_set(mode='OBJECT')
        print('CUT %s: patch %d faces, %s, %d/12 rays blocked' % (h.name, nsel, solver[0] + (' tolerant' if solver[1] else ''), blocked(h, head)), flush=True)
    todo = [h for h in holes if blocked(h, head)]
    if not todo: break
bpy.data.collections.remove(cutters)
for h in holes: print('CUT check %s: %d/12 rays blocked' % (h.name, blocked(h, head)))
bm = bmesh.new(); bm.from_mesh(head.data)
print('CUT head faces %d -> %d, open edges %d' % (n0, len(head.data.polygons), sum(1 for e in bm.edges if not e.is_manifold)))
for h in holes: h.hide_set(True); h.hide_render = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
print('CUT saved', OUT)
