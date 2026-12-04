# STL export, centred. An STL keeps the coordinates it is given, and each part sits where it goes in the
# engine, up to 150 mm from the origin. Viewers such as Finder's preview turn a model about the origin, so
# an off-centre part swings around instead of turning (Marcelo 2026-11-22). Each STL is moved so the
# middle of its bounding box is at the origin. The .blend files keep the assembled positions, which
# fit.py and assemble.py need.
import bpy
from mathutils import Vector


def export(objs, path):
    """Write objs into one STL, centred on their combined bounding box. Their positions are restored."""
    bpy.context.view_layer.update()     # a new object's world matrix is not set until then (2026-12-04: not centred)
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    mid = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    for o in objs: o.location -= mid
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    for o in objs: o.location += mid
    bpy.context.view_layer.update()
