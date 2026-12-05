# Regression tests for the STL pipeline (Marcelo 2026-12-04). Run inside Blender, from Models/Engine:
#   /Applications/Blender.app/Contents/MacOS/Blender -b -P tests/test_pipeline.py
# Exits 1 if any test fails. Small made-up meshes only, so it runs in seconds; the real scan is not run here.
import sys, os, glob, re, shutil, struct, subprocess, tempfile, unittest
import bpy, bmesh, numpy as np
from mathutils import Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'scripts')
BLENDER = bpy.app.binary_path
sys.path.insert(0, SCRIPTS)
import colours, stlout, checkstl, shape


def cube(name, size=10.0, at=(0, 0, 0), drop_face=False, coll=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=size); bm.faces.ensure_lookup_table()
    if drop_face: bmesh.ops.delete(bm, geom=[bm.faces[0]], context='FACES_ONLY')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = at
    (coll or bpy.context.scene.collection).objects.link(o); return o


def write_stl(path, tris):
    with open(path, 'wb') as f:
        f.write(b'\0' * 80 + struct.pack('<I', len(tris)))
        for t in tris: f.write(struct.pack('<12fH', 0, 0, 0, *[c for v in t for c in v], 0))


class CheckStl(unittest.TestCase):
    def setUp(self): self.d = tempfile.mkdtemp(); os.makedirs(os.path.join(self.d, 'parts'))
    def tearDown(self): shutil.rmtree(self.d)

    def tris_of(self, o):
        o.data.calc_loop_triangles()
        return [[tuple(o.data.vertices[i].co) for i in t.vertices] for t in o.data.loop_triangles]

    def test_closed_cube_has_no_holes(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.assertEqual(checkstl.holes(np.array(self.tris_of(cube('c')), np.float32))[0], 0)

    def test_open_cube_has_holes(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.assertEqual(checkstl.holes(np.array(self.tris_of(cube('c', drop_face=True)), np.float32))[0], 4)

    def test_zero_area_triangle_is_not_a_hole(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        t = self.tris_of(cube('c')); a, b = t[0][0], t[0][1]
        t.append([a, b, a])                                   # degenerate: the scans have thousands of these
        self.assertEqual(checkstl.holes(np.array(t, np.float32))[0], 0)

    def test_reads_binary_stl_and_fails_the_run_on_a_hole(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        write_stl(os.path.join(self.d, 'parts', 'ok.stl'), self.tris_of(cube('a')))
        write_stl(os.path.join(self.d, 'parts', 'bad.stl'), self.tris_of(cube('b', drop_face=True)))
        r = subprocess.run([BLENDER, '-b', '-P', os.path.join(SCRIPTS, 'checkstl.py'), '--', self.d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('parts/bad.stl', r.stdout); self.assertNotIn('parts/ok.stl,', r.stdout)


    def test_thin_wall_is_found(self):
        """2026-12-04: fan_housing had a 0.02 mm strip; closed, so only a thickness check sees it."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        thin = cube('t', 10.0); thin.scale = (1, 1, 0.01); bpy.context.view_layer.update()   # 10 x 10 x 0.1 mm
        thin.data.transform(thin.matrix_world); thin.matrix_world = Matrix.Identity(4)
        self.assertGreater(checkstl.thin_area(np.array(self.tris_of(thin), np.float32)), 100)
        self.assertEqual(checkstl.thin_area(np.array(self.tris_of(cube('c', 10.0)), np.float32)), 0)


    def test_scanned_parts_held_to_their_baseline_designed_parts_strict(self):
        self.assertGreater(checkstl.allowed_thin('intake_manifold'), 92)
        self.assertLess(checkstl.allowed_thin('intake_manifold'), 110)
        self.assertEqual(checkstl.allowed_thin('motor_box'), checkstl.THIN_AREA)


class StlOut(unittest.TestCase):
    def test_export_is_centred_and_object_stays_put(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o = cube('c', at=(0.5, 0.2, -0.1))
        p = os.path.join(tempfile.mkdtemp(), 'c.stl'); stlout.export([o], p)
        T = checkstl.triangles(p).reshape(-1, 3)
        np.testing.assert_allclose((T.min(0) + T.max(0)) / 2, 0, atol=1e-5)
        self.assertEqual(tuple(round(x, 6) for x in o.location), (0.5, 0.2, -0.1))


class Colours(unittest.TestCase):
    DESIGNED = ('motor_box', 'gear_plate', 'fan_housing', 'fan_housing_lid', 'cross_flow_fan')

    def test_every_part_has_a_print_colour(self):
        for n in colours.COLOUR: self.assertIn(colours.COLOUR[n], colours.RGBA, n)

    def test_designed_parts_are_not_scanned(self):
        for n in self.DESIGNED:
            self.assertIn(n, colours.COLOUR); self.assertNotIn(n, colours.ENGINE)

    def test_strip18_colours(self):
        for n in ('motor_box', 'gear_plate', 'fan_housing', 'fan_housing_lid'): self.assertEqual(colours.colour_of(n), 'black')
        self.assertEqual(colours.colour_of('cross_flow_fan'), 'red')


class StripToRun(unittest.TestCase):
    """A tiny strip file: an open engine part, a closed designed part, a part that is not printed."""

    def build(self, path, block_size=0.01):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene.collection
        np_ = bpy.data.collections.new('Not printed GB'); sc.children.link(np_)
        cube('block', block_size, drop_face=True)               # engine part: open source surface
        cube('flywheel', 0.004, at=(0.02, 0, 0), drop_face=True)
        cube('motor_box', 0.005, at=(0.01, 0, 0))               # designed part: closed
        cube('130 DC motor', 0.003, at=(0.01, 0, 0), coll=np_)  # not printed
        bpy.ops.wm.save_as_mainfile(filepath=path)

    def run_prep(self, strip, src, out, env=None):
        r = subprocess.run([BLENDER, '-b', strip, '-P', os.path.join(SCRIPTS, 'strip_to_run.py'), '--', src, out],
                           capture_output=True, text=True, env={**os.environ, **(env or {})})
        self.assertEqual(r.returncode, 0, r.stderr[-2000:]); return r.stdout

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.strip = os.path.join(self.d, 'strip.blend'); self.build(self.strip)

    def tearDown(self): shutil.rmtree(self.d)

    def test_source_has_engine_parts_only(self):
        src = os.path.join(self.d, 'src.blend'); self.run_prep(self.strip, src, os.path.join(self.d, 'out'))
        with bpy.data.libraries.load(src) as (s, d): names = sorted(s.objects)
        self.assertEqual(names, ['block', 'flywheel'])

    def test_parented_part_keeps_its_place(self):
        """2026-12-04: exhaust_manifold hangs off an empty in the strip files; deleting the empty moved it 1.2 m
        and the scan's frame with it, so the rescanned block and head sat 1.2 m from the rest."""
        bpy.ops.wm.open_mainfile(filepath=self.strip)
        e = bpy.data.objects.new('root', None); bpy.context.scene.collection.objects.link(e)
        e.location = (1.0, 0, 0); e.rotation_euler = (0, 0, 1.0)
        fw = bpy.data.objects['flywheel']; bpy.context.view_layer.update()
        before = [tuple(fw.matrix_world @ v.co) for v in fw.data.vertices]
        M = fw.matrix_world.copy(); fw.parent = e; fw.matrix_world = M; bpy.context.view_layer.update()
        bpy.ops.wm.save_as_mainfile(filepath=self.strip)
        src = os.path.join(self.d, 'src.blend'); self.run_prep(self.strip, src, os.path.join(self.d, 'out'))
        bpy.ops.wm.open_mainfile(filepath=src); fw = bpy.data.objects['flywheel']
        np.testing.assert_allclose([tuple(fw.matrix_world @ v.co) for v in fw.data.vertices], before, atol=1e-6)

    def test_designed_part_written_closed_with_its_own_name(self):
        out = os.path.join(self.d, 'out'); self.run_prep(self.strip, os.path.join(self.d, 'src.blend'), out)
        P = os.path.join(out, 'parts')
        self.assertEqual(sorted(os.listdir(P)), ['motor_box.blend', 'motor_box.stl'])
        with bpy.data.libraries.load(os.path.join(P, 'motor_box.blend')) as (s, d): names = list(s.objects)
        self.assertEqual(names, ['motor_box'])                  # was 'motor_box.001': assemble.py failed
        self.assertEqual(checkstl.holes(checkstl.triangles(os.path.join(P, 'motor_box.stl')))[0], 0)

    def test_designed_part_in_scan_frame_mm(self):
        out = os.path.join(self.d, 'out'); self.run_prep(self.strip, os.path.join(self.d, 'src.blend'), out)
        with bpy.data.libraries.load(os.path.join(out, 'parts', 'motor_box.blend')) as (s, d): d.objects = ['motor_box']
        V = np.array([v.co for v in d.objects[0].data.vertices])
        # block's min corner (-5 mm) is the frame's 0; motor_box spans 7.5-12.5 mm in x there
        np.testing.assert_allclose(V.min(0), (12.5, 2.5, 2.5), atol=1e-3)

    def test_unchanged_part_reuses_previous_scan_changed_one_does_not(self):
        prev_src, prev_out = os.path.join(self.d, 'prev.blend'), os.path.join(self.d, 'prev')
        os.makedirs(os.path.join(prev_out, 'parts'))
        self.run_prep(self.strip, prev_src, os.path.join(self.d, 'x'))
        for n in ('block', 'flywheel'):
            for ext in ('.stl', '.blend'): open(os.path.join(prev_out, 'parts', n + ext), 'w').write('previous scan')
        self.build(self.strip, block_size=0.012)                # the block changes, the flywheel does not
        out = os.path.join(self.d, 'out')
        log = self.run_prep(self.strip, os.path.join(self.d, 'src.blend'), out, {'PREV_SRC': prev_src, 'PREV_OUT': prev_out})
        self.assertIn('PREP flywheel: unchanged', log); self.assertIn('PREP block: changed', log)
        self.assertTrue(os.path.exists(os.path.join(out, 'parts', 'flywheel.stl')))
        self.assertFalse(os.path.exists(os.path.join(out, 'parts', 'block.stl')))

    def test_rescan_overrides_reuse(self):
        """2026-12-05 strip21: shape.py's CLEAR_BOXES changed the block's scan but not its mesh; v9's scan was reused."""
        prev_src, prev_out = os.path.join(self.d, 'prev.blend'), os.path.join(self.d, 'prev')
        os.makedirs(os.path.join(prev_out, 'parts'))
        self.run_prep(self.strip, prev_src, os.path.join(self.d, 'x'))
        for n in ('block', 'flywheel'):
            for ext in ('.stl', '.blend'): open(os.path.join(prev_out, 'parts', n + ext), 'w').write('previous scan')
        out = os.path.join(self.d, 'out')
        log = self.run_prep(self.strip, os.path.join(self.d, 'src.blend'), out,
                            {'PREV_SRC': prev_src, 'PREV_OUT': prev_out, 'RESCAN': 'block'})
        self.assertIn('PREP block: RESCAN', log); self.assertIn('PREP flywheel: unchanged', log)
        self.assertFalse(os.path.exists(os.path.join(out, 'parts', 'block.stl')))


class Shape(unittest.TestCase):
    """2026-12-05 strip21: the box and panel grew into the scanned block and head; clear() cuts room for them."""

    def setUp(self): self.saved = shape.WORLD_TO_SCAN, dict(shape.CLEAR_BOXES)
    def tearDown(self): shape.WORLD_TO_SCAN, shape.CLEAR_BOXES = self.saved[0], self.saved[1]

    def test_clear_empties_inside_the_box_only(self):
        shape.WORLD_TO_SCAN = lambda p: p
        shape.CLEAR_BOXES = {'t': [(2.0, 5.0, 2.0, 5.0, 2.0, 5.0)]}
        M = shape.clear(np.ones((10, 10, 10), bool), np.zeros(3), 1.0, 't')
        self.assertFalse(M[2:5, 2:5, 2:5].any())            # centres 2.5-4.5 are inside
        self.assertEqual(int(M.sum()), 1000 - 27)            # nothing else touched

    def test_clear_does_nothing_without_the_scan_frame(self):
        shape.WORLD_TO_SCAN = None
        self.assertTrue(shape.clear(np.ones((4, 4, 4), bool), np.zeros(3), 1.0, 'block').all())

    def test_every_clear_box_part_is_shaped(self):
        for n in shape.CLEAR_BOXES: self.assertIn(n, shape.SHAPES, n)


class Guard(unittest.TestCase):
    def test_only_stlout_writes_stl(self):
        """2026-12-04: a new script exported the open source surfaces straight to STL. STLs come from run.sh."""
        allowed = ('stlout.py', 'structure.py')    # structure.py: a temporary STL for the slicer, deleted after
        offenders = [os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(SCRIPTS, '*.py'))
                     if os.path.basename(f) not in allowed and re.search(r'stl_export|export_mesh\.stl', open(f).read())]
        self.assertEqual(offenders, [])

    def test_run_sh_ends_with_the_stl_check(self):
        last = [l for l in open(os.path.join(SCRIPTS, 'run.sh')).read().splitlines() if l.strip() and not l.startswith('#')][-1]
        self.assertIn('checkstl.py', last)


if __name__ == '__main__':
    r = unittest.main(argv=['tests'], exit=False, verbosity=2).result
    sys.exit(0 if r.wasSuccessful() else 1)
