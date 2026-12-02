# Put every scanned part together, in place, in its print colour (colours.py):
#   <scan dir>/main/engine.blend          every part, a collection per colour, mm, the engine centred on the origin
#   <scan dir>/main/engine.stl            the same, every part in one STL
#   <scan dir>/main/engine-<colour>.stl   every part of that colour in one STL (an STL has no colour of its
#                                         own), centred on its own middle (stlout.py)
# Parts come from <scan dir>/parts/<part>.blend (scan.py, fit.py, partblends.py), not from the STLs.
# Usage: blender -b -P assemble.py -- <scan dir>
import sys, os, glob
OUT = sys.argv[sys.argv.index('--') + 1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, colours, stlout, blendio
from mathutils import Matrix, Vector
PARTS, MAIN = os.path.join(OUT, 'parts'), os.path.join(OUT, 'main'); os.makedirs(MAIN, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0     # no engine.blend1 backups
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
names = sorted(n for n in (os.path.basename(f)[:-4] for f in glob.glob(os.path.join(PARTS, '*.stl')))
               if not n.startswith('engine-') and os.path.exists(os.path.join(PARTS, n + '.blend')))
objs = []
for n in names:
    objs.append(blendio.load_part(os.path.join(PARTS, n + '.blend'), n))
colours.apply(objs)
# the whole engine centred on the origin, so it turns in place (Marcelo 2026-12-02)
pts = [Vector(c) for o in objs for c in o.bound_box]
mid = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
for o in objs: o.data.transform(Matrix.Translation(-mid))
blendio.frame_view(objs)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(MAIN, 'engine.blend'))
stlout.export(objs, os.path.join(MAIN, 'engine.stl'))      # every part, one STL, like engine.blend
for c in colours.RGBA:
    sel = [o for o in objs if colours.colour_of(o.name) == c]
    if not sel: continue
    stlout.export(sel, os.path.join(MAIN, 'engine-%s.stl' % c))
    print('ASSEMBLE %-5s %s' % (c, ', '.join(o.name for o in sel)), flush=True)
print('ASSEMBLE', len(objs), 'parts ->', os.path.join(MAIN, 'engine.blend'), flush=True)
