# Merge, split and rename pieces of the simplified source, as Marcelo decides them.
# Reads source/engine-simplified.blend (never changed), writes source/engine-parts.blend and .obj.
# Usage: blender -b -P prepare.py -- <in.blend> <out.blend>
#
# MERGE: new name -> source objects joined into one (numbers are from images/v5-source-pieces.png)
# SPLIT: source object -> how many parts to split it into (loose islands clustered by position;
#        the biggest N clusters are the parts, every small loose bit joins the nearest part)
# NAME:  source object -> new name, for pieces kept as they are
import sys, os
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[:2]
import bpy, bmesh, numpy as np

MERGE = {
    'cylinder_head': ['mesh15', 'mesh16', 'mesh26', 'mesh72'],   # sheet 3+10+22+20 (16 = mesh74 kept apart: it sits on 11, not the head)
    'sump': ['mesh18', 'mesh20'],                                 # sheet 9+25 (sump + its gasket)
}
SPLIT = {'mesh131': 2, 'mesh25': 2, 'mesh120': 2, 'mesh9': 2}    # sheet 4, 17, 23, 26
NAME = {    # proposed 2026-11-21 from position (crank axis y87 z52, fan axis y60 z90, mm); Marcelo to confirm
    'mesh13': 'block', 'mesh40': 'rocker_cover', 'mesh83': 'oil_cap', 'mesh22.007': 'air_filter',
    'mesh70.007': 'carburettor', 'mesh35': 'intake_manifold', 'mesh0': 'exhaust_manifold',
    'mesh137': 'timing_cover', 'mesh11': 'head_front_cover', 'mesh2': 'oil_filter',
    'mesh115': 'flywheel', 'mesh136': 'rear_plate', 'mesh5': 'rear_oil_seal',
    'mesh17': 'fan', 'mesh138': 'fan_pulley', 'mesh131_b': 'water_pump', 'mesh25_a': 'water_pump_hub',
    'mesh131_a': 'alternator', 'mesh120_a': 'alternator_pulley',
    'mesh25_b': 'crank_pulley', 'mesh120_b': 'crank_pulley_bolt',
    'mesh28': 'thermostat_housing', 'mesh74': 'thermostat_cover', 'mesh9_a': 'thermostat_ring', 'mesh9_b': 'thermostat_disc',
    'mesh54': 'washer',
}
DELETE = ['washer', 'rear_oil_seal']   # paper-thin; nothing sits on them, so no gap is left

bpy.ops.wm.open_mainfile(filepath=SRC)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))   # colours.py
from parts import *             # join, split, snap, bridge, rehome_loose, attach_all, pin_from_bolt, K, O ...
bake()


for new, names in MERGE.items(): join(names, new)
for name, n in SPLIT.items(): split(name, n)
for old, new in NAME.items():
    if old in O: O[old].name = new; O[new].data.name = new

# --- 2026-11-21, Marcelo's second round ---
for n in DELETE: O.remove(O[n]); print('DELETE', n, flush=True)
join(['thermostat_cover', 'thermostat_ring', 'thermostat_disc'], 'thermostat_top')
snap('thermostat_top', 'thermostat_housing'); join(['thermostat_housing', 'thermostat_top'], 'thermostat_housing')
# (thermostat_housing is no longer snapped onto the intake: Marcelo, 2026-11-21 - it belongs to the head)
snap('water_pump_hub', 'water_pump'); join(['water_pump', 'water_pump_hub'], 'water_pump')
host = pin_from_bolt('crank_pulley_bolt', ['timing_cover', 'block'], 'crank_pin')
join([host, 'crank_pin'], host)
# found by contacts.py: these touched nothing; move them down onto what they sit on
snap('oil_cap', 'rocker_cover')
snap('oil_filter', 'timing_cover')
snap('carburettor', 'intake_manifold', also=('air_filter',))
# --- 2026-11-21, Marcelo's third round (numbers from images/v5-parts.png, 21 parts) ---
join(['cylinder_head', 'head_front_cover'], 'cylinder_head')                       # 6+7 (5 held: it sits on the intake, 2 mm off the head)
join(['intake_manifold', 'carburettor'], 'intake_manifold')                       # 4+8, touching (0.003 mm)
join(['fan', 'fan_pulley'], 'fan')                                                # 11+12, touching (0.004 mm)
bridge('timing_cover', 'block')                                                    # 0.71 mm gap
bridge('alternator', 'block')                                                      # 0.47 mm gap
join(['block', 'timing_cover', 'alternator', 'rear_plate', 'oil_filter'], 'block')  # 13+14+16+17+20
# --- 2026-11-21, fourth round ---
# Marcelo (2026-11-21): the thermostat housing belongs to the head (his original 6+7+5), not the intake.
# Its side is 1.83 mm from the head; fill that gap and merge it into the head.
g = gap('thermostat_housing', 'cylinder_head')[0] * K
bridge('thermostat_housing', 'cylinder_head', max_gap=g + 0.5)
join(['cylinder_head', 'thermostat_housing'], 'cylinder_head')
rehome_loose('water_pump', dry=bool(os.environ.get('DRY')), max_size=10)   # bits < 10 mm go where they touch; bigger pieces stay, gap filled
# --- 2026-11-21, fifth round ---
join(['block', 'water_pump'], 'block')                                             # 7+10, touching (0.001 mm)
# The alternator's shaft was deleted in the hand simplification, leaving nothing for the pulley to sit on.
# Marcelo (2026-11-21): bring back only the pin, merged with the alternator + block; the pulley goes onto it.
# recover.py copied it from the original (source/engine.usdz, same coordinates):
#   blender -b -P scripts/archive/v5/recover.py -- source/engine.usdz source/engine-simplified.blend \
#       source/alternator-shaft.blend alternator_shaft "cyl:mesh120/pulley:15:35:shaft"
with bpy.data.libraries.load(os.path.join(os.path.dirname(SRC), 'alternator-shaft.blend')) as (src_, dst_):
    dst_.objects = ['alternator_shaft']
for ob in dst_.objects: bpy.context.scene.collection.objects.link(ob)
if not os.environ.get('SKIP_SHAFT'): attach_all('alternator_shaft', 'block')
for o in O: o.data.name = o.name
# print colours (Marcelo 2026-11-21), so the parts show in their colours when the file is opened
import colours; colours.apply(O)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.wm.obj_export(filepath=os.path.splitext(OUT)[0] + '.obj', export_materials=False)
print('PARTS', len([o for o in O if o.type == 'MESH']), flush=True)
