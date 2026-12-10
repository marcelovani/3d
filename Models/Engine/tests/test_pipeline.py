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
    DESIGNED = ('motor_box', 'gear_plate', 'fan_housing_lid', 'cross_flow_fan')

    def test_every_part_has_a_print_colour(self):
        for n in colours.COLOUR: self.assertIn(colours.COLOUR[n], colours.RGBA, n)

    def test_designed_parts_are_not_scanned(self):
        for n in self.DESIGNED:
            self.assertIn(n, colours.COLOUR); self.assertNotIn(n, colours.ENGINE)

    def test_strip18_colours(self):
        for n in ('motor_box', 'gear_plate', 'fan_housing_lid'): self.assertEqual(colours.colour_of(n), 'black')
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

    def test_the_blocks_notch_goes_right_through_the_floor(self):
        """2026-12-10 strip27: the notch stopped at z -40.3 and left a 0.08 mm skin; the floor's top is at -40.22."""
        notch = [b for b in shape.CLEAR_BOXES['block'] if b[0] < 941 < b[1] and b[2] > 85 and b[3] < 102]
        self.assertEqual(len(notch), 1); self.assertGreater(notch[0][5], -40.2); self.assertLess(notch[0][4], -43.5)

    def test_clear_boxes_reach_the_panel_front(self):
        """2026-12-05 strip22: the panel moved forward to x 926.7; the boxes must clear room from there."""
        for n in ('block', 'cylinder_head'):
            self.assertLessEqual(min(b[0] for b in shape.CLEAR_BOXES[n]), 926.7, n)

    def test_thicken_backs_a_wall_but_not_a_port(self):
        """2026-12-10 strip25: widening the head's opening cut away its 0.6 mm walls; thicken() backs them first."""
        saved = shape.BACK_BOXES
        try:
            shape.WORLD_TO_SCAN = lambda p: p
            shape.BACK_BOXES = {'t': [(0.0, 20.0, 2.0, 4.0, 0.0, 20.0), (0.0, 20.0, 16.0, 18.0, 0.0, 20.0)]}
            M = np.zeros((20, 20, 20), bool); M[:, 4] = True; M[:, 15] = True      # two 1-thick walls
            M[8:12, 4, 8:12] = False                                               # a port in the first
            n = shape.thicken(M.copy(), np.zeros(3), 1.0, 't')
            self.assertTrue(n[2, 2:5, 2].all())
            self.assertTrue(n[2, 15:18, 2].all())
            self.assertFalse(n[9:11, 2:5, 9:11].any())
        finally: shape.BACK_BOXES = saved


class Strip25(unittest.TestCase):
    """2026-12-10: the tunnel's floor broke, so tunnel and motor box are one piece."""

    def test_one_closed_motor_box_and_no_fan_housing(self):
        f = os.path.join(ROOT, 'work', 'strip25.blend')
        if not os.path.exists(f): self.skipTest('no work/strip25.blend')
        with bpy.data.libraries.load(f) as (src, dst):
            self.assertNotIn('fan_housing', src.objects); dst.objects = ['motor_box']
        o = dst.objects[0]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        self.assertEqual([e for e in bm.edges if len(e.link_faces) != 2], [])
        self.assertAlmostEqual(max(v.co.x for v in bm.verts) * 1000, 985.8, 1)
        bm.free(); bpy.data.objects.remove(o)

    def test_it_drops_into_the_printed_head_and_block(self):
        """The head's opening was 0.3 mm too narrow a side; later its new backing left a ledge in the way."""
        e = os.path.join(ROOT, 'output', 'v17', 'main', 'engine.blend')
        if not os.path.exists(e): self.skipTest('no output/v17')
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        names = ['motor_box', 'cylinder_head', 'block']
        with bpy.data.libraries.load(e) as (src, dst): dst.objects = list(names)
        P = {}
        for n, o in zip(names, dst.objects):
            P[n] = ([o.matrix_basis @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
            bpy.data.objects.remove(o)
        T = {n: BVHTree.FromPolygons(*P[n]) for n in names[1:]}
        size = max(v.x for v in P['motor_box'][0]) - min(v.x for v in P['motor_box'][0])
        mm = size / 56.8                                # the piece is 56.8 mm long
        for dz in (0.5, 1, 2, 4, 8, 15, 25, 40):        # at 0 its legs sit on the block
            m = BVHTree.FromPolygons([v + Vector((0, 0, dz * mm)) for v in P['motor_box'][0]], P['motor_box'][1])
            for n in T: self.assertEqual(len(T[n].overlap(m)), 0, (n, dz))


class MotorSlidesIn(unittest.TestCase):
    """2026-12-10: the v15 box was checked only with the motor in place; from the back the way in was 18.8 mm for a 20 mm motor."""
    def test_way_in_is_as_tall_as_the_motor_space(self):
        f = os.path.join(ROOT, 'work', 'strip26.blend')
        if not os.path.exists(f): self.skipTest('no work/strip26.blend')
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        with bpy.data.libraries.load(f) as (src, dst): dst.objects = ['motor_box']
        o = dst.objects[0]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); t = BVHTree.FromBMesh(bm)
        self.assertEqual([e for e in bm.edges if len(e.link_faces) != 2], [])
        hit = lambda x, y, d: t.ray_cast(Vector((x / 1000, y / 1000, -0.0294)), Vector((0, 0, d)))[0]
        for y in (85.9, 89, 93.4, 97, 100.9):               # the motor is 15 wide
            for x in (941.6, 950, 960, 966.5, 968, 975, 981, 985.5):
                self.assertAlmostEqual(hit(x, y, 1).z * 1000, -19.3, 2, (x, y))
        self.assertAlmostEqual(hit(950, 93.4, -1).z * 1000, -39.5, 2)
        self.assertAlmostEqual(hit(964.5, 93.4, -1).z * 1000, -38.42, 2)      # the bump, 3 times higher
        bm.free(); bpy.data.objects.remove(o)


class GearsSwapped(unittest.TestCase):
    """2026-12-10 strip27: the 10T gear on the motor, the 8T on the fan. The plate's fan rod hole had stayed 1.7 for a 2 mm rod."""
    def setUp(self):
        f = os.path.join(ROOT, 'work', 'strip27.blend')
        if not os.path.exists(f): self.skipTest('no work/strip27.blend')
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        with bpy.data.libraries.load(f) as (src, dst): dst.objects = ['motor_box', 'gear_plate', 'fan_housing_lid']
        self.V = Vector; self.T = {}
        for o in dst.objects:
            bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_basis)
            self.assertEqual([e for e in bm.edges if len(e.link_faces) != 2], [], o.name)
            self.T[o.name] = BVHTree.FromBMesh(bm); bm.free(); bpy.data.objects.remove(o)

    def reach(self, part, at, d):
        return (self.T[part].ray_cast(self.V(at) / 1000, self.V(d))[3] or 9) * 1000

    def test_motor_slides_in(self):
        for y in (85.9, 93.4, 100.9):
            for x in (941.6, 950, 966.5, 975, 985.5): self.assertAlmostEqual(self.reach('motor_box', (x, y, -28.9), (0, 0, 1)), 10.1, 2, (x, y))
        self.assertAlmostEqual(self.reach('motor_box', (950, 93.4, -28.9), (0, 0, -1)), 10.1, 2)
        self.assertGreater(self.reach('motor_box', (941.4, 93.4, -38.5), (1, 0, 0)), 25.0)         # floor to bump: 25 mm body

    def test_pins_and_rods_line_up(self):
        for part, x, z, y, r in (('motor_box', 936, -18.4, 93.4, 1.0), ('gear_plate', 929.5, -18.4, 93.4, 1.0), ('motor_box', 936, -40.9, 93.4, 1.0),
                                 ('gear_plate', 928, -40.9, 93.4, 1.0), ('motor_box', 938, -28.9, 93.4, 3.2), ('gear_plate', 928.2, -8.86, 90.4, 1.1)):
            for d in ((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                self.assertAlmostEqual(self.reach(part, (x, y, z), d), r + 0.1 * (r > 3) + 0.05 * (r < 3), delta=0.07, msg=(part, x, z, d))
        for z in (-18.4, -40.9): self.assertAlmostEqual(self.reach('motor_box', (934, 93.4, z), (1, 0, 0)), 3.0, 2)   # 2 mm deep, Marcelo drills
        self.assertAlmostEqual(self.reach('gear_plate', (931.7, 93.4, -18.4), (-1, 0, 0)), 3.0, 2)
        for x in (935.6, 936.5, 937.5, 939, 941.3):                                                # bar 11 is solid, 6.5 long
            self.assertAlmostEqual(self.reach('motor_box', (x, 93.4, -50), (0, 0, 1)), 6.6, 2, x)
        self.assertAlmostEqual(self.reach('motor_box', (950, 93.4, -42), (-1, 0, 0)), 8.5, 2)
        for x, y in ((937.25, 86.75), (963.75, 100.05)): self.assertAlmostEqual(self.reach('motor_box', (x, y, -50), (0, 0, 1)), 6.6, 1)   # no holes


class LessSupport(unittest.TestCase):
    """2026-12-10: shapes that print without support (shape.py's vault, slopes, flat_back)."""

    def setUp(self): self.saved = shape.WORLD_TO_SCAN; shape.WORLD_TO_SCAN = lambda p: p
    def tearDown(self): shape.WORLD_TO_SCAN = self.saved

    def test_slopes_fill_under_a_ledge_only_where_free(self):
        M = np.zeros((20, 5, 30), bool); M[:4] = True; M[:10, :, 20:] = True      # a wall with a ledge
        free = np.ones(M.shape, bool); n = shape.slopes(M, free, np.zeros(M.shape, bool))
        self.assertTrue(n[5, 2, 18]); self.assertFalse(n[9, 2, 10])
        self.assertTrue((n | ~M).all()); self.assertFalse(n[10:].any())
        self.assertTrue((shape.slopes(M, free & False, np.zeros(M.shape, bool)) == M).all())

    def test_sump_stays_open(self):
        """Filling it solid was tried and Marcelo wants the space inside."""
        self.assertNotIn('sump', shape.SHAPES)

    def test_block_has_nothing_below_its_bottom_rail(self):
        """The oil filter hung 10 mm lower, so the whole block stood on 10 mm of support."""
        M = np.ones((4, 4, 20), bool)
        n = shape.flat_bottom(M, np.array([0.0, 0.0, shape.BLOCK_BOTTOM - 10]), 1.0)
        self.assertFalse(n[:, :, :10].any()); self.assertTrue(n[:, :, 10:].all())

    def test_flywheel_back_is_flat_and_stays_in_one_block_of_memory(self):
        """Its turned grid meshed at over 4 GB and run.sh killed the scan, so v15 had no flywheel."""
        M = np.zeros((12, 80, 80), bool); M[4:8] = True; M[0:4, 40, 60] = True     # a disc with a bolt end
        n = shape.flat_back(M, np.array([shape.FLYWHEEL_BACK - 4, 0.0, 0.0]), 1.0, 'flywheel')
        self.assertTrue(n.flags['C_CONTIGUOUS']); self.assertFalse(n[:4].any()); self.assertTrue(n[4, 40, 40])

    def test_every_printed_part_is_in_v15(self):
        d = os.path.join(ROOT, 'output', 'v15', 'parts')
        if not os.path.isdir(d): self.skipTest('no output/v15')
        for n in colours.ENGINE: self.assertTrue(os.path.exists(os.path.join(d, n + '.stl')), n)


class StructureBedCheck(unittest.TestCase):
    """2026-12-10: the bed check read every 50th vertex, so it said a small part (motor_box) didn't stand on the bed."""
    def test_it_looks_at_every_vertex(self):
        line = re.search(r'lo_z = .*', open(os.path.join(SCRIPTS, 'structure.py')).read()).group(0)
        self.assertNotIn('50', line)


class PlateDown(unittest.TestCase):
    """2026-12-05 v10 print: the lid printed open side down and support filled the air tunnel."""

    def plate_down(self):
        import ast
        tree = ast.parse(open(os.path.join(SCRIPTS, 'plates.py')).read())
        return next(ast.literal_eval(n.value) for n in tree.body
                    if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'PLATE_DOWN')

    def test_lid_prints_open_side_up(self):
        self.assertEqual(self.plate_down().get('fan_housing_lid'), (0, 0, 1))

    def test_panel_prints_flat_on_its_front(self):
        """v10: the panel stood on its edge and cracked along its layer lines."""
        self.assertEqual(self.plate_down().get('gear_plate'), (-1, 0, 0))

    def test_lid_is_not_in_shape_print_down(self):
        """shape.py shapes channels by PRINT_DOWN; a printing choice must not change the lid's shape."""
        self.assertNotIn('fan_housing_lid', shape.PRINT_DOWN)


class WallStretch(unittest.TestCase):
    """2026-12-05 strip24: thickening a wall by union-ing shifted copies of a slab left the housing open (copies
    touched face to face). strip24's extend_wall stretches one slab instead; on a hollow box it stays closed."""

    def test_stretched_wall_is_closed(self):
        import ast
        with open(os.path.join(SCRIPTS, 'strip24.py')) as f: src = f.read()
        tree = ast.parse(src)
        names = ('mesh_obj', 'cuboid', 'boolean', 'extend_wall')
        code = '\n'.join(ast.get_source_segment(src, n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names)
        g = {'bpy': bpy, 'bmesh': bmesh, 'Matrix': Matrix, 'MM': 0.001}; exec(code, g)
        box = g['cuboid'](0, 20, 0, 10, 0, 10); box.name = 'hollow'
        g['boolean'](box, g['cuboid'](3, 17, 2, 8, 2, 12), 'DIFFERENCE')      # walls 3 thick at x 0-3 and 17-20
        yz = (-1, 11, -1, 11); g['extend_wall'](box, 2.5, 3.0, 5.0, yz); g['extend_wall'](box, 17.0, 17.5, 15.0, yz)
        bm = bmesh.new(); bm.from_mesh(box.data)
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        self.assertEqual(sum(1 for e in bm.edges if not e.is_manifold), 0)
        t = BVHTree.FromBMesh(bm)
        hits = []; p = Vector((-0.001, 0.005, 0.006))
        while True:
            h = t.ray_cast(p, Vector((1, 0, 0)), 1.0)
            if not h[0]: break
            hits.append(round(h[0].x / 0.001, 3)); p = h[0] + Vector((1e-6, 0, 0))
        self.assertEqual(hits, [0.0, 5.0, 15.0, 20.0])      # walls now 5 thick
        bm.free(); bpy.data.objects.remove(box)


class FanSolid(unittest.TestCase):
    """2026-12-05: the fan's hub and discs went into one mesh and the union kept only the blades: no end disc, nothing to hold the rod."""
    def test_fan_has_both_discs_and_a_bore(self):
        f = os.path.join(ROOT, 'work', 'strip24.blend')
        if not os.path.exists(f): self.skipTest('no work/strip24.blend')
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        with bpy.data.libraries.load(f) as (src, dst): dst.objects = ['cross_flow_fan']
        o = dst.objects[0]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        self.assertEqual(sum(1 for e in bm.edges if not e.is_manifold), 0)
        t = BVHTree.FromBMesh(bm)
        def hits(y, z):
            out = []; p = Vector((0.930, y, z))
            while True:
                h = t.ray_cast(p, Vector((1, 0, 0)), 1.0)
                if not h[0]: return out
                out.append(round(h[0].x / 0.001, 1)); p = h[0] + Vector((1e-6, 0, 0))
        rim = hits(0.0904, -0.00934 + 0.0050)          # radius 5: end discs and the middle one
        self.assertEqual((rim[0], rim[-1]), (942.0, 979.5)); self.assertGreaterEqual(len(rim), 6)
        self.assertEqual(hits(0.0904, -0.00934), [])    # the bore is open all the way through
        bm.free(); bpy.data.objects.remove(o)


class MotorBoxTop(unittest.TestCase):
    """2026-12-05: v10's motor didn't fit, the top 1 mm too thick; strip22 took off only half. Over the motor it is 1.0."""
    def test_top_is_1_mm_over_the_motor(self):
        f = os.path.join(ROOT, 'work', 'strip24.blend')
        if not os.path.exists(f): self.skipTest('no work/strip24.blend')
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        with bpy.data.libraries.load(f) as (src, dst): dst.objects = ['motor_box']
        o = dst.objects[0]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); t = BVHTree.FromBMesh(bm)
        for x in (0.942, 0.950, 0.966):
            p = Vector((x, 0.0934, -0.030)); h = []
            while True:
                r = t.ray_cast(p, Vector((0, 0, 1)), 1.0)
                if not r[0]: break
                h.append(round(r[0].z / 0.001, 2)); p = r[0] + Vector((0, 0, 1e-6))
            self.assertEqual(h, [-19.3, -18.3])
        bm.free(); bpy.data.objects.remove(o)


class TankSimple(unittest.TestCase):
    """2026-12-05: the glycerine tank's rim had notches and a feed hole; Marcelo wants it flat and closed (he drills the hole)."""
    def test_rim_flat_and_floor_closed(self):
        f = os.path.join(ROOT, 'work', 'strip24.blend')
        if not os.path.exists(f): self.skipTest('no work/strip24.blend')
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        with bpy.data.libraries.load(f) as (src, dst): dst.objects = ['fan_housing_lid']
        o = dst.objects[0]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); t = BVHTree.FromBMesh(bm)
        def top(x, y):
            r = t.ray_cast(Vector((x / 1000, y / 1000, 0.02)), Vector((0, 0, -1)), 0.05)
            return round(r[0].z * 1000, 2) if r[0] else None
        for x in (946.5, 954, 959, 974.5, 980.5):
            for y in (83.6, 102.3): self.assertEqual(top(x, y), 5.0)
        self.assertIsNotNone(top(959, 99.7))
        # 2026-12-05: inside had several levels; Marcelo wants one floor, the tunnel panel, at least 1.2 thick
        for x in (950, 965, 979, 983.0, 984.5):
            for y in (87.0, 93, 98.0):
                if (x, y) == (959, 99.7): continue
                z = top(x, y); self.assertEqual(z, -1.54, (x, y))
                r = t.ray_cast(Vector((x / 1000, y / 1000, -0.001545)), Vector((0, 0, -1)), 0.05)
                self.assertGreaterEqual(-1.54 - r[0].z * 1000, 1.19, (x, y))
        # outside walls flat top to bottom: the back end has no notches
        for z in (-4.0, -2.5, 0, 4.5):
            r = t.ray_cast(Vector((0.990, 0.093, z / 1000)), Vector((-1, 0, 0)), 0.02)
            self.assertAlmostEqual(r[0].x * 1000, 985.8, 2, z)
        # 2026-12-05: the tank's faces sat in an empty material slot and showed uncoloured instead of black
        self.assertEqual([s.material.name.split('.')[0] if s.material else None for s in o.material_slots], ['print_black'])
        self.assertEqual({p.material_index for p in o.data.polygons}, {0})
        bm.free(); bpy.data.objects.remove(o)

    def test_no_part_has_an_empty_material_slot(self):
        f = os.path.join(ROOT, 'work', 'strip24.blend')
        if not os.path.exists(f): self.skipTest('no work/strip24.blend')
        with bpy.data.libraries.load(f) as (src, dst): dst.objects = list(src.objects)
        bad = [o.name for o in dst.objects if o and o.type == 'MESH' and any(sl.material is None for sl in o.material_slots)]
        for o in dst.objects:
            if o: bpy.data.objects.remove(o)
        self.assertEqual(bad, [])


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
