# Loading a part from its <part>.blend. partblends.py saves each part centred on the origin, so it turns
# in place in Blender (Marcelo 2026-12-02), and keeps where it goes in the engine in the object property
# 'assembled_at'. load_part() moves it back there, so fit.py and assemble.py work in engine coordinates.
import bpy
from mathutils import Matrix, Vector


def load_part(path, name):
    with bpy.data.libraries.load(path) as (src, dst): dst.objects = [name]
    o = dst.objects[0]; o.use_fake_user = False
    bpy.context.scene.collection.objects.link(o)
    if 'assembled_at' in o:
        o.data.transform(Matrix.Translation(Vector(o['assembled_at']))); del o['assembled_at']
    return o


def frame_view(objs, fill=1.4):
    """Set the 3D view the file opens with to show all of objs (Marcelo 2026-12-02: it opened inside the
    part). Looks at their middle from a little above and to the front, far enough to see them whole."""
    from math import radians
    from mathutils import Euler
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    mid = (lo + hi) / 2; r = max((hi - lo).length / 2, 1.0)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D': continue
            for space in area.spaces:
                if space.type != 'VIEW_3D': continue
                space.clip_start = r / 1000; space.clip_end = r * 100
                rv = space.region_3d
                rv.view_location = mid; rv.view_distance = r * 2 * fill
                rv.view_rotation = Euler((radians(65), 0, radians(-35))).to_quaternion()
                rv.view_perspective = 'PERSP'
