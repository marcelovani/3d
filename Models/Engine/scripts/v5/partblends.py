# Make each <part>.blend of a scan open in Blender with the part showing. scan.py and fit.py write them
# with bpy.data.libraries.write, which stores the object as data only: Blender then opens an empty scene
# (Marcelo 2026-12-02: "the exported .blend files are not opening"). This resaves each one as a normal
# file: the part linked in the scene, centred on the origin, in its colour (colours.py), millimetre
# units. Its place in the engine is kept in 'assembled_at'; fit.py and assemble.py load it with
# blendio.load_part(), which puts it back.
# Usage: blender -b -P partblends.py -- <scan dir>     (run.sh runs it last)
import sys, os, glob
OUT = sys.argv[sys.argv.index('--') + 1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, colours, blendio
from mathutils import Matrix, Vector

SKIP = ('engine', 'plates', 'block-view', 'scan')
for f in sorted(glob.glob(os.path.join(OUT, '*.blend'))):
    name = os.path.basename(f)[:-6]
    if name in SKIP: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    with bpy.data.libraries.load(f) as (src, dst): found = name in src.objects
    if not found: print('PARTBLEND', name, 'no object of that name, left as is', flush=True); continue
    o = blendio.load_part(f, name)                     # in engine coordinates
    sc = bpy.context.scene
    # centre it on the origin so it turns in place; remember where it goes in the engine
    v = [Vector(c) for c in o.bound_box]; mid = Vector([(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)])
    o.data.transform(Matrix.Translation(-mid)); o['assembled_at'] = list(mid)
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
    colours.apply([o], collections=False)
    blendio.frame_view([o])
    bpy.ops.wm.save_as_mainfile(filepath=f)
    print('PARTBLEND', name, colours.colour_of(name), flush=True)
