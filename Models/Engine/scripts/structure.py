# Print structure preview (Marcelo 2026-12-02): see in Blender how much filament goes into supports, to make
# design decisions that save it. Each plate is sliced by Cura's own engine (CuraEngine, shipped inside the
# Cura app, run from the command line), the support and skirt/brim lines are read back from the G-code and
# drawn as their own objects in their own colours, next to the parts.
#
# The print plates are never touched. For each <out>/plates/plate-<colour>.blend this writes:
#   plate-<colour>-structure-<support>.blend   the plate's parts, plus 'support <g> g' (orange) and 'skirt <g> g' (blue)
#   plate-<colour>-<support>.gcode    the sliced plate, ready to print (Klipper cool-down fix applied)
#   structure-<support>.txt           grams per plate: parts, support, skirt
#
# Settings, from the environment (run.sh passes support=... on its command line through):
#   SUPPORT        normal (default) or tree. Tree uses less filament but was hard to remove (Marcelo).
#                  none slices without supports.
#   SUPPORT_WHERE  everywhere (default) or buildplate (supports only from the bed, never on the part)
#   LAYER          layer height, mm (default 0.28, Cura's Low profile)
#   CURA_SET       more CuraEngine settings, "key=value key=value"
# Usage: blender -b -P structure.py -- <out dir>
import sys, os, re, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, blendio

OUT = sys.argv[sys.argv.index('--') + 1]
PLATES = os.path.join(OUT, 'plates')
CURA = '/Applications/UltiMaker Cura.app/Contents'
ENGINE = CURA + '/Frameworks/CuraEngine'
RES = CURA + '/Resources/share/cura/resources'
BED = (220.0, 220.0)                                    # Ender 3 Pro; the engine puts the STL's (0, 0) here /2
SUPPORT = os.environ.get('SUPPORT', 'normal')
WHERE = os.environ.get('SUPPORT_WHERE', 'everywhere')
LAYER = float(os.environ.get('LAYER', '0.28'))
FIL_D, PLA = 1.75, 1.24                                 # filament diameter mm, PLA g/cm3
LINE_W = 0.4                                            # drawn width of a line, mm
# kinds of line drawn as structure, by Cura's ;TYPE: label, and their colours
KINDS = {'support': (('SUPPORT', 'SUPPORT-INTERFACE', 'SUPPORT-INFILL'), (1.0, 0.42, 0.0, 1)),
         'skirt': (('SKIRT',), (0.1, 0.45, 1.0, 1))}    # Cura labels a brim SKIRT too


def settings():
    s = {'layer_height': LAYER, 'adhesion_type': 'skirt', 'material_print_temperature': 200,
         'material_bed_temperature': 60, 'support_enable': SUPPORT != 'none',
         'support_structure': 'tree' if SUPPORT == 'tree' else 'normal', 'support_type': WHERE,
         # the command line engine stops with "no value given" without these (klipper-ender3-guide.md)
         'flooring_layer_count': 0, 'roofing_layer_count': 0, 'min_wall_line_width': 0.34,
         'support_extruder_nr': 0, 'support_z_seam_away_from_model': 'false'}
    for kv in os.environ.get('CURA_SET', '').split():
        k, v = kv.split('=', 1); s[k] = v
    return s


def slice_plate(stl, gcode):
    env = dict(os.environ, CURA_ENGINE_SEARCH_PATH=RES + '/definitions:' + RES + '/extruders')
    cmd = [ENGINE, 'slice', '-j', RES + '/definitions/creality_ender3pro.def.json']
    for k, v in settings().items():
        cmd += ['-s', '%s=%s' % (k, str(v).lower() if isinstance(v, bool) else v)]
    cmd += ['-l', stl, '-o', gcode]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if r.returncode or not os.path.exists(gcode):
        raise SystemExit('CuraEngine failed on %s:\n%s' % (stl, r.stderr[-2000:]))


def no_cooldown(path):
    """The command line slice cools the nozzle over the last layers, and Klipper stops below 170 C
    (klipper-ender3-guide.md, nocooldown.py)."""
    out, inprint = [], False
    for line in open(path):
        if line.startswith(';LAYER:0'): inprint = True
        elif inprint and line.startswith('M140 S0'): inprint = False
        if inprint and re.match(r'M104 S', line): continue
        out.append(line)
    open(path, 'w').writelines(out)


def read_gcode(path):
    """Extruded lines per kind as (x0, y0, x1, y1, z, h) rows, and filament mm per kind (and 'parts')."""
    kind_of = {t: k for k, (ts, _) in KINDS.items() for t in ts}
    x = y = z = e = 0.0; zprev = 0.0; h = LAYER; rel = False; kind = None
    segs = {k: [] for k in KINDS}; used = {k: 0.0 for k in list(KINDS) + ['parts']}
    for line in open(path):
        if line.startswith(';TYPE:'):
            kind = kind_of.get(line[6:].strip(), 'parts'); continue
        if line.startswith(';LAYER:'):
            kind = None; continue
        c = line.split(';', 1)[0].split()
        if not c: continue
        if c[0] == 'M83': rel = True
        elif c[0] == 'M82': rel = False
        elif c[0] == 'G92':
            for w in c[1:]:
                if w[0] == 'E': e = float(w[1:])
        elif c[0] in ('G0', 'G1'):
            v = {w[0]: float(w[1:]) for w in c[1:] if w[0] in 'XYZE'}
            nx, ny = v.get('X', x), v.get('Y', y)
            if 'Z' in v and v['Z'] != z:
                if v['Z'] > z: zprev, h = z, v['Z'] - z
                z = v['Z']
            if 'E' in v:
                de = v['E'] if rel else v['E'] - e
                e = e + de if rel else v['E']
                if de > 0 and (nx != x or ny != y) and kind:
                    used[kind] += de
                    if kind in segs: segs[kind].append((x, y, nx, ny, z, min(h, 2 * LAYER)))
            x, y = nx, ny
    grams = {k: mm * math.pi * (FIL_D / 2) ** 2 * PLA / 1000 for k, mm in used.items()}
    return {k: np.array(s, np.float32).reshape(-1, 6) for k, s in segs.items()}, grams


def lines_mesh(name, s, colour):
    """Each extruded line as a flat bar LINE_W wide and one layer high (top, bottom and sides), so it is
    seen from every side. Coordinates: the bed centre is the origin, as in the plate .blend."""
    n = len(s)
    p0 = s[:, 0:2] - np.array(BED, np.float32) / 2; p1 = s[:, 2:4] - np.array(BED, np.float32) / 2
    d = p1 - p0; ln = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    side = np.stack([-d[:, 1], d[:, 0]], 1) / ln * (LINE_W / 2)
    z1 = s[:, 4:5]; z0 = z1 - s[:, 5:6]
    corners = []
    for p in (p0, p1):
        for sg in (1, -1):
            for zz in (z0, z1):
                corners.append(np.concatenate([p + sg * side, zz], 1))
    V = np.stack(corners, 1).reshape(-1, 3)              # per bar: p0+ lo, p0+ hi, p0- lo, p0- hi, p1+ ..., p1- ...
    q = np.array([[1, 5, 7, 3], [0, 2, 6, 4], [0, 4, 5, 1], [2, 3, 7, 6], [0, 1, 3, 2], [4, 6, 7, 5]], np.int32)
    F = (q[None] + (np.arange(n, dtype=np.int32) * 8)[:, None, None]).reshape(-1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    nf = n * 6
    me.loops.add(nf * 4); me.loops.foreach_set('vertex_index', F)
    me.polygons.add(nf)
    me.polygons.foreach_set('loop_start', np.arange(0, nf * 4, 4, dtype=np.int32))
    me.update(); me.validate()
    o = bpy.data.objects.new(name, me); o.color = colour
    m = bpy.data.materials.new(name); m.diffuse_color = colour; me.materials.append(m)
    return o


bpy.context.preferences.filepaths.save_version = 0
plates = sorted(f for f in os.listdir(PLATES) if re.fullmatch(r'plate-[a-z0-9-]+\.blend', f) and '-structure' not in f)
if os.environ.get('PLATE_TAG'): plates = ['plate-%s.blend' % os.environ['PLATE_TAG']]   # just that plate (plates.py PLATE_ONLY)
report = ['support %s, where %s, layer %.2f mm' % (SUPPORT, WHERE, LAYER)]
for f in plates:
    tag = f[len('plate-'):-len('.blend')]
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PLATES, f))
    vl = bpy.context.view_layer
    parts = [o for o in vl.objects if o.type == 'MESH' and not o.name.startswith('bed')]
    lo_z = min((o.matrix_world @ o.data.vertices[i].co).z for o in parts for i in range(0, len(o.data.vertices), 50))
    if abs(lo_z) > 0.5: raise SystemExit('plate-%s does not stand on the bed (lowest z %.2f)' % (tag, lo_z))
    for o in vl.objects: o.select_set(o in parts)
    stl = os.path.join(PLATES, 'plate-%s-slice.stl' % tag)    # as it sits on the bed: not centred like the plate STL
    bpy.ops.wm.stl_export(filepath=stl, export_selected_objects=True)
    gcode = os.path.join(PLATES, 'plate-%s-%s.gcode' % (tag, SUPPORT))
    slice_plate(stl, gcode); os.remove(stl); no_cooldown(gcode)
    segs, grams = read_gcode(gcode)
    coll = bpy.data.collections.new('structure'); bpy.context.scene.collection.children.link(coll)
    for k, (_, colour) in KINDS.items():
        if len(segs[k]) == 0: continue
        coll.objects.link(lines_mesh('%s %.1f g' % (k, grams[k]), segs[k], colour))
    total = sum(grams.values())
    t = re.search(r';TIME:(\d+)', open(gcode).read(4000))
    hours = int(t.group(1)) / 3600 if t else 0
    line = 'plate-%-8s parts %6.1f g  support %6.1f g  skirt %4.1f g  total %6.1f g  (%2.0f%% support)  %4.1f h' % (
        tag, grams['parts'], grams['support'], grams['skirt'], total, 100 * grams['support'] / max(total, 1e-6), hours)
    print('STRUCT', line, flush=True); report.append(line)
    blendio.frame_view(parts)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PLATES, 'plate-%s-structure-%s.blend' % (tag, SUPPORT)))
open(os.path.join(PLATES, 'structure-%s.txt' % SUPPORT), 'w').write('\n'.join(report) + '\n')
