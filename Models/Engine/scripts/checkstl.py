# Check every STL of a run is a closed solid (Marcelo 2026-12-04, after STLs with holes went out: strip18's
# engine parts were exported straight from the open source surfaces instead of through scan.py).
# Reads every .stl under <out>/parts, <out>/main and <out>/plates byte for byte (not through Blender's
# importer: it drops zero-area triangles, which the scans have, and that shows as false holes), joins
# triangles at identical corners, and counts hole edges (an edge used by one triangle only). Prints one line
# per file and a verdict; exits 1 if any file has a hole, so run.sh stops loudly. Each part (parts/) is also
# checked for walls thinner than THIN (needs Blender's mathutils, so run it in Blender).
# Usage: blender -b -P scripts/checkstl.py -- <out>       (run.sh runs it last)
import sys, os, glob
import numpy as np

def triangles(path):
    b = open(path, 'rb').read()
    if b[:5] == b'solid' and b'facet' in b[:300]:                     # ASCII
        v = [list(map(float, l.split()[1:4])) for l in b.decode().splitlines() if l.strip().startswith('vertex')]
        return np.array(v, np.float32).reshape(-1, 3, 3)
    n = int.from_bytes(b[80:84], 'little')
    rec = np.frombuffer(b, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n, 84)
    return rec['v']


def holes(T):
    _, idx = np.unique(T.reshape(-1, 3), axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    e = e[e[:, 0] != e[:, 1]]                                          # a zero-length edge is no edge
    _, c = np.unique(e, axis=0, return_counts=True)
    return int((c == 1).sum()), int((c > 2).sum())


THIN = 0.3        # mm: a wall thinner than this can't print (the scan's own walls are 0.6 or more)
THIN_AREA = 0.5   # mm2 of such faces before a part counts as having a thin wall (single sliver triangles at seams don't)


def thin_area(T):
    """Area (mm2) of triangles whose wall, measured straight in from the face, is thinner than THIN.
    2026-12-04: fan_housing had a 0.02 mm strip 41 mm long, closed and printable-looking to every other check."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    T = T.astype(np.float64)
    _, idx, = np.unique(T.reshape(-1, 3), axis=0, return_inverse=True)[:2]
    verts = np.unique(T.reshape(-1, 3), axis=0)
    tree = BVHTree.FromPolygons([Vector(v) for v in verts], idx.reshape(-1, 3).tolist(), epsilon=0.0)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1) / 2
    ok = a > 1e-9; c = T.mean(1); total = 0.0
    for i in np.nonzero(ok)[0]:
        d = -n[i] / (2 * a[i])                                         # inward (STL normals point out)
        hit = tree.ray_cast(Vector(c[i] + d * 1e-4), Vector(d), THIN)
        # only a wall: the far face turned back towards this one. A ray from beside an inside corner meets the
        # next face at a slant, which is no wall at all
        if hit[0] is not None and n[hit[2]] @ d / max(np.linalg.norm(n[hit[2]]), 1e-12) > 0.7: total += a[i]
    return total


BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'checkstl_baseline.json')


def allowed_thin(name):
    """Thin-wall area a part may have: a scanned part's v9 level (scan noise, Marcelo 2026-12-04: fail only if it
    gets worse), anything else THIN_AREA."""
    import json
    base = json.load(open(BASELINE))['v9'] if os.path.exists(BASELINE) else {}
    return base[name] * 1.1 + 0.5 if name in base else THIN_AREA


def main(OUT):
    bad = []
    files = sorted(f for d in ('parts', 'main', 'plates') for f in glob.glob(os.path.join(OUT, d, '*.stl')))
    for f in files:
        T = triangles(f); n, m = holes(T)
        t = thin_area(T) if os.path.basename(os.path.dirname(f)) == 'parts' else 0.0
        print('CHECKSTL %-45s hole edges %d  shared edges %d  thinner than %.1f mm: %.1f mm2' % (
            os.path.relpath(f, OUT), n, m, THIN, t), flush=True)
        if n or t > allowed_thin(os.path.basename(f)[:-4]): bad.append(os.path.relpath(f, OUT))
    if not files: print('CHECKSTL no STLs under', OUT); sys.exit(1)
    if bad:
        print('CHECKSTL !!!!!!!! %d of %d STLs have a hole or a thin wall: %s' % (len(bad), len(files), ', '.join(bad)), flush=True)
        sys.exit(1)
    print('CHECKSTL all %d STLs closed, no thin walls' % len(files), flush=True)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else sys.argv[1])
