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
