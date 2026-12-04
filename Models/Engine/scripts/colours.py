# Print colour of each part (Marcelo 2026-11-22, by the numbers in images/v6-source-pieces.png):
#   1 oil_cap, 2 air_filter, 7 fan, 12 sump: red
#   3 rocker_cover, 4 intake_manifold, 6 exhaust_manifold: black
#   the rest (5 cylinder_head, 8 alternator_pulley, 9 block, 10 crank_pulley, 11 flywheel): grey
# (v5, 2026-11-21, had black oil cap, rocker cover, exhaust, both pulleys and flywheel; red air filter,
# fan and sump; grey intake, head and block.)
#
# apply(objects) gives each part a material in its colour (Blender's Solid view shows it) and, unless
# collections=False, puts it in a collection per colour. Run on its own, it colours the open file and saves it:
#   blender -b source/engine-parts.blend -P scripts/colours.py
import bpy

RGBA = {'black': (0.03, 0.03, 0.03, 1), 'red': (0.65, 0.04, 0.03, 1), 'grey': (0.55, 0.55, 0.57, 1)}
COLOUR = {
    'oil_cap': 'red', 'air_filter': 'red', 'fan': 'red', 'sump': 'red',
    'rocker_cover': 'black', 'intake_manifold': 'black', 'exhaust_manifold': 'black',
    'cylinder_head': 'grey', 'alternator_pulley': 'grey', 'block': 'grey', 'crank_pulley': 'grey', 'flywheel': 'grey',
}
ENGINE = tuple(COLOUR)          # the engine's own parts: open source surfaces that scan.py turns into solids
# Parts designed in the strip files (strip15-18), closed solids, never scanned (Marcelo 2026-12-04)
COLOUR.update({'motor_box': 'black', 'gear_plate': 'black', 'fan_housing': 'black', 'fan_housing_lid': 'black',
               'cross_flow_fan': 'red'})


def colour_of(name): return COLOUR.get(name, 'grey')


def apply(objects, collections=True):
    scene = bpy.context.scene
    for c in RGBA:
        if c not in bpy.data.materials:
            m = bpy.data.materials.new(c); m.diffuse_color = RGBA[c]   # viewport (Solid) colour
            try:                                                       # rendered colour too
                m.use_nodes = True
                bsdf = m.node_tree.nodes.get('Principled BSDF')
                bsdf.inputs['Base Color'].default_value = RGBA[c]; bsdf.inputs['Roughness'].default_value = 0.5
            except Exception: pass
        if collections and c not in bpy.data.collections: scene.collection.children.link(bpy.data.collections.new(c))
    for o in objects:
        if o.type != 'MESH': continue
        c = colour_of(o.name)
        o.data.materials.clear(); o.data.materials.append(bpy.data.materials[c]); o.color = RGBA[c]
        if not collections: continue
        for coll in list(o.users_collection): coll.objects.unlink(o)
        bpy.data.collections[c].objects.link(o)


if __name__ == '__main__':
    apply(list(bpy.data.objects))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_mainfile()
    print('COLOURED', bpy.data.filepath, flush=True)
