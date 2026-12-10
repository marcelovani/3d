# Reshape a scanned part in voxel space, before it is meshed. Called by scan.py for the parts in SHAPES:
# the block (below) and both manifolds (air channels, further down).
#
# block (Marcelo 2026-11-21: 218 g in Cura, mostly walls and supports for detail nobody sees):
#   1. the crankcase gets a plain inside. Its inside (webs, ribs, bores) and the deck on top (the plate
#      with the bores, under the head) are hidden once the head, sump and flywheel are on. Everything closer than REACH to that inside, and more than WALL from the outside
#      (measured across, in each horizontal slice), is removed. The outside is untouched, the inside becomes
#      a smooth wall, and the crankcase is a tube open at the top and bottom that only widens going up: no
#      ceilings, so no supports inside. Parts bolted on the outside (oil filter, water pump) stay solid.
#   2. the alternator is filled solid inside its can (the original's insides were deleted in the hand
#      simplification). Its vents become shallow recesses. The pin stays.
import numpy as np

WALL = 2.0        # mm, the crankcase's new inside wall
GAP_CLOSE = 2.0   # mm, openings in the crankcase walls narrower than 2x this are bridged when finding its inside
REACH = 6.0       # mm, how far from the crankcase's inside material may go: webs and ribs up to 2x this thick
TOP_SPAN = 5.0    # mm, the crankcase's outline this far below the head carries on up through the deck
KEEP_R = 8.0      # mm, material this close to a pulley pin's axis is never hollowed
KEEP_DEPTH = 15.0 # mm, ... for this far behind the pulley
# Designed parts of the block, in engine mm (the strip files' coordinates): never hollowed, never dropped as
# loose. strip15 motor_box.py (Marcelo 2026-12-03): the floor the motor box sits on, and the 4 panels its M2
# screws go up through from below. The crankcase hollowing carved them away in v9's first scan, leaving a
# bridge (Marcelo 2026-12-04: "I was expecting to see the support to screw the motor enclosure"). Each box is
# (x0, x1, y0, y1, z0, z1), a little bigger than the part; only material the scan found inside it is kept.
# Heights measured in strip18 (OWN_GEARS put the motor, and these with it, 3 mm higher than strip15's notes).
KEEP_BOXES = [
    (939.4, 961.6, 70.0, 117.0, -42.7, -40.3),     # floor z -42.5..-40.5, wall to wall
    (934.8, 939.7, 70.0, 88.7, -45.6, -43.2),      # front panels z -45.4..-43.4, either side
    (934.8, 939.7, 98.1, 117.0, -45.6, -43.2),
    (961.3, 966.2, 70.0, 88.7, -45.6, -43.2),      # back panels, either side
    (961.3, 966.2, 98.1, 117.0, -45.6, -43.2),
]
# The floor (KEEP_BOXES[0]) prints as a bridge wall to wall: the no-ceilings rule leaves no slope under it,
# except in these bands (engine mm, x), one at each end, where the slope under it stays as a thin rib from each
# wall (Marcelo 2026-12-04, option C: the full slopes were about 4.5 g). The panels keep their small slopes.
FLOOR_RIBS = ((939.6, 940.8), (960.2, 961.4))
# Room cut out of a scanned part for the designed parts, in engine mm, (x0, x1, y0, y1, z0, z1) as KEEP_BOXES.
# strip21 (Marcelo 2026-12-05): the motor box and front panel went from 15.6 to 17 mm wide (y 84.9-101.9),
# the box top 1 mm thicker, the panel down past the axle and up past the fan housing. The block and head
# were scanned round the old ones, so each box is the new part plus 0.2 mm all round.
CLEAR_BOXES = {
    'block': [
        (929.0, 981.2, 84.7, 102.1, -40.3, -17.9),     # the box, above the floor it sits on
        (926.5, 929.2, 84.7, 102.1, -56.0, -17.9),     # the front panel (2.3 mm from strip22), down past the axle
        (936.9, 939.5, 91.0, 95.8, -43.6, -40.3),      # the middle pin's pot under the box floor
        (981.0, 986.0, 84.7, 102.1, -20.5, -17.9),     # strip25: the top panel runs on to the V end's back
        (939.3, 939.75, 85.2, 101.6, -43.0, -40.3),    # the floor's front edge rubbed the front legs
        (939.3, 941.7, 89.2, 97.6, -43.6, -40.0),      # strip27: the longer bar round the middle pin, through the motor floor
        (965.8, 968.4, 84.7, 102.1, -40.7, -40.2),     # strip27: the box's bottom runs on under the bump
        (992.0, 996.0, 79.0, 108.0, -67.0, -38.0),     # the boss behind the flywheel, whose back is now flat
    ],
    'cylinder_head': [
        (926.5, 981.2, 84.7, 102.1, -21.0, -18.25),    # the box top
        (926.5, 929.2, 84.7, 102.1, -21.0, -17.0),     # the front panel's top edge
        (929.0, 986.0, 84.7, 102.1, -20.5, -13.0),     # strip25: 17 mm wide tunnel floor, dropped in from above
        # ...and the V ends, wider further up (y 84.4 at z -12, 83.8 at -9.3), in 1 mm steps
        *[(x0, x1, 84.15 - 0.2 * k, 102.6 + 0.2 * k, -14.2 + k, (-12.0 + k if k < 3 else -8.2)) for k in range(4) for x0, x1 in ((934.8, 942.0), (979.5, 986.0))],
        (983.5, 986.0, 100.0, 103.3, -5.0, -3.0),      # a lip over the back V end, in the way going in
    ],
}
# Wall put behind a widened opening, engine mm (strip25, Marcelo 2026-12-10: "make sure we have enough thickness to
# sustain the print"). The head's inside walls are 0.6 mm skins, and CLEAR_BOXES cuts most of that off. Filled only
# where the scan had wall at the opening (within BACK_LOOK of it, along y), so the ports stay open.
# (x0, x1, y0, y1, z0, z1); y0 or y1 is the opening's side.
BACK_BOXES = {'cylinder_head': [(926.5, 987.0, 82.5, 84.7, -20.5, -12.0), (926.5, 987.0, 102.1, 104.3, -20.5, -12.0),
    *[(x0, x1, y0, y1, -12.0, -8.5) for x0, x1 in ((934.0, 943.0), (978.5, 987.0)) for y0, y1 in ((81.9, 84.7), (102.1, 104.9))]]}   # beside the V ends
BACK_LOOK = 1.8   # mm, either side of the box's opening face
PORT_EDGE = 0.4   # mm, kept clear round the ports
WORLD_TO_SCAN = None  # set by scan.py: engine mm -> scan mm, for KEEP_BOXES and CLEAR_BOXES
WARN_LOOSE = 0.5  # cm3, a loose piece this big or bigger is dropped with a WARNING (smaller ones quietly)


DEBUG = None      # a dict to receive intermediate grids (dev only)
def log(*a): print('SHAPE', *a, flush=True)


def sweep(reach, wall, ax):
    """Grow reach along one axis, both ways, through voxels that are not wall (a whole row at once)."""
    n = reach.shape[ax]; sh = [1] * reach.ndim; sh[ax] = n
    idx = np.arange(n, dtype=np.int16).reshape(sh)
    for flip in (False, True):
        r = np.flip(reach, ax) if flip else reach
        w = np.flip(wall, ax) if flip else wall
        last_wall = np.maximum.accumulate(np.where(w, idx, -1), axis=ax)
        last_reach = np.maximum.accumulate(np.where(r, idx, -1), axis=ax)
        new = (last_reach > last_wall) & ~w
        del last_wall, last_reach
        reach |= np.flip(new, ax) if flip else new
    return reach


def flood(seed, wall, axes):
    """Everything connected to seed without crossing wall, moving along the given axes."""
    reach = seed & ~wall
    while True:
        before = int(reach.sum())
        for ax in axes: reach = sweep(reach, wall, ax)
        if int(reach.sum()) == before: return reach


def shift_or(dst, src, ax, d):
    a = [slice(None)] * 3; b = [slice(None)] * 3
    if d > 0: a[ax] = slice(1, None); b[ax] = slice(None, -1)
    else: a[ax] = slice(None, -1); b[ax] = slice(1, None)
    dst[tuple(a)] |= src[tuple(b)]


def dil2(a, n):
    """Dilate in x and y only (each horizontal slice on its own), n voxels, alternating 4- and 8-neighbour
    steps so the result is round-ish rather than a square or a diamond."""
    a = a.copy()
    for s in range(n):
        b = a.copy()
        for ax in (0, 1):
            for d in (1, -1): shift_or(b, a, ax, d)
        if s % 2:
            for dx in (1, -1):
                t = np.zeros_like(a); shift_or(t, a, 0, dx)
                for dy in (1, -1): shift_or(b, t, 1, dy)
        a = b
    return a


def dil6(a):
    b = a.copy()
    for ax in range(3):
        for d in (1, -1): shift_or(b, a, ax, d)
    return b


def smooth(M):
    """The same 1-2-1 blur scan.py applies before meshing at 0.5."""
    f = M.astype(np.float32)
    for ax in range(3):
        a = [slice(None)] * 3; b = [slice(None)] * 3; a[ax] = slice(1, None); b[ax] = slice(None, -1)
        g = f * 2; g[tuple(a)] += f[tuple(b)]; g[tuple(b)] += f[tuple(a)]; g *= 0.25; f = g
    return f


def box(T):
    p = T.reshape(-1, 3); return p.min(0), p.max(0)


def thicken(M, org, G, name):
    """Fill BACK_BOXES[name] behind the walls the scan found there. Call before clear()."""
    if WORLD_TO_SCAN is None: return M
    V = [org[i] + (np.arange(M.shape[i]) + 0.5) * G for i in range(3)]
    for x0, x1, y0, y1, z0, z1 in BACK_BOXES.get(name, ()):
        lo, hi = zip(*(sorted(v) for v in zip(WORLD_TO_SCAN((x0, y0, z0)), WORLD_TO_SCAN((x1, y1, z1)))))
        xi, yi, zi = (np.flatnonzero((V[d] >= lo[d]) & (V[d] <= hi[d])) for d in range(3))
        if not (len(xi) and len(yi) and len(zi)): continue
        c = sum(box_y(name)) / 2
        face = WORLD_TO_SCAN((x0, y1 if y1 <= c else y0, z0))[1]
        yf = np.flatnonzero(abs(V[1] - face) <= BACK_LOOK)
        gap = ~M[np.ix_(xi, yf, zi)].any(axis=1)                # nothing there: a port
        for _ in range(int(round(PORT_EDGE / G))):
            g = gap.copy()
            g[1:] |= gap[:-1]; g[:-1] |= gap[1:]; g[:, 1:] |= gap[:, :-1]; g[:, :-1] |= gap[:, 1:]; gap = g
        sub = M[np.ix_(xi, yi, zi)]; n0 = int(sub.sum())
        sub |= ~gap[:, None, :]; M[np.ix_(xi, yi, zi)] = sub
        log('%s: wall thickened by %.2f cm3' % (name, (int(sub.sum()) - n0) * G ** 3 / 1000))
    return M


def box_y(name):
    """The opening's two sides (y), from BACK_BOXES."""
    ys = sorted(v for b in BACK_BOXES[name] for v in b[2:4]); return ys[0], ys[-1]


def clear(M, org, G, name):
    """Empty the voxels whose centres are inside CLEAR_BOXES[name] (engine mm)."""
    if WORLD_TO_SCAN is None: return M
    X, Y, Z = (org[i] + (np.arange(M.shape[i]) + 0.5) * G for i in range(3))
    for x0, x1, y0, y1, z0, z1 in CLEAR_BOXES.get(name, ()):
        a, b = WORLD_TO_SCAN((x0, y0, z0)), WORLD_TO_SCAN((x1, y1, z1))
        i = lambda V, d: np.flatnonzero((V >= min(a[d], b[d])) & (V <= max(a[d], b[d])))
        xi, yi, zi = i(X, 0), i(Y, 1), i(Z, 2)
        if len(xi) and len(yi) and len(zi):
            n = int(M[np.ix_(xi, yi, zi)].sum()); M[np.ix_(xi, yi, zi)] = False
            log('%s: cleared %.2f cm3 for the designed parts' % (name, n * G ** 3 / 1000))
    return M


def block(M, org, G, TR, surface):
    shape = M.shape
    X, Y, Z = (org[i] + (np.arange(shape[i]) + 0.5) * G for i in range(3))
    ix = lambda i, v: int(np.clip(np.floor((v - org[i]) / G), 0, shape[i] - 1))
    vox = lambda n: n * G ** 3 / 1000                     # voxel count -> cm3

    # --- 1. the crankcase
    # walls: the block, plus the surface of every other part (they close it when the engine is assembled)
    O = np.zeros(shape, bool)
    for n, T in TR.items():
        if n != 'block': O |= surface(T)
    O = dil6(O)                                            # so their shells are watertight at this voxel size
    # the flywheel's hub hole leads through the rear crank hole into the crankcase: count the flywheel as solid
    flo, fhi = box(TR['flywheel']); assert np.argmin(fhi - flo) == 0, 'flywheel axis expected along x'
    fy, fz, fr = (flo[1] + fhi[1]) / 2, (flo[2] + fhi[2]) / 2, (fhi[1] - flo[1]) / 2
    O[ix(0, flo[0]):ix(0, fhi[0]) + 1] |= (np.hypot(Y[:, None] - fy, Z[None, :] - fz) < fr)[None]
    # the slab between the sump (below) and the head (above)
    k0, k1 = ix(2, box(TR['sump'])[1][2]), ix(2, box(TR['cylinder_head'])[0][2]) + 1
    sl = (slice(None), slice(None), slice(k0, k1))
    wall = M[sl] | O[sl]; del O
    border = np.zeros_like(wall); border[0] = border[-1] = True; border[:, 0] = border[:, -1] = True
    n = max(1, int(round(GAP_CLOSE / G)))
    reach = flood(border, dil2(wall, n), (0, 1)); del border
    cav = ~wall & ~dil2(reach, n); del reach, wall          # enclosed in its slice, small gaps bridged
    # keep only the crankcase: the enclosed space around the crankshaft's axis
    clo, chi = box(TR['crank_pulley']); cy, cz = (clo[1] + chi[1]) / 2, (clo[2] + chi[2]) / 2
    seed = np.zeros_like(cav)
    seed[:, abs(Y - cy) < 1.0, :] = True
    seed &= (abs(Z[k0:k1] - cz) < 1.0)[None, None, :]
    C = flood(seed & cav, ~cav, (0, 1, 2)); del seed, cav
    log('crankcase inside found: %.1f cm3, z %.1f..%.1f mm' % (vox(C.sum()), Z[k0], Z[k1 - 1]))
    if DEBUG is not None: DEBUG.update(C=C.copy(), k0=k0)
    # the deck goes too (Marcelo 2026-11-21: "should be hollow inside the block but it is covered"), so
    # the block is open at the top like a box. Above the slab, the crankcase's outline from its top
    # TOP_SPAN mm (U) carries on up, and the deck's holes inside U (bores, bolt holes) count as inside.
    k2 = shape[2]; kU = max(k0, k1 - int(round(TOP_SPAN / G)))
    U = C[:, :, kU - k0:].any(axis=2)
    top = M[:, :, kU:k2]
    border = np.zeros_like(top); border[0] = border[-1] = True; border[:, 0] = border[:, -1] = True
    holes = ~top & ~dil2(flood(border, dil2(top, n), (0, 1)), n); del border, top
    Cx = np.zeros(shape[:2] + (k2 - k0,), bool); Cx[:, :, :k1 - k0] = C; del C
    Cx[:, :, kU - k0:] |= holes & U[:, :, None]; del holes
    # the pulley axes stay exactly as scanned: no fill and no hollowing there. The crank pulley's hole
    # leads into the crankcase, so it counted as inside and was filled shut (v6, 2026-11-22: Marcelo puts
    # metal pins in those holes after printing).
    keep = np.zeros_like(Cx)
    for p in ('crank_pulley', 'alternator_pulley'):
        plo, phi = box(TR[p]); py, pz = (plo[1] + phi[1]) / 2, (plo[2] + phi[2]) / 2
        keep[:ix(0, phi[0] + KEEP_DEPTH)] |= (np.hypot(Y[:, None] - py, Z[None, k0:k2] - pz) < KEEP_R)[None]
    if WORLD_TO_SCAN is not None:                          # the designed parts: neither inside nor hollowed
        for x0, x1, y0, y1, z0, z1 in KEEP_BOXES:
            a = WORLD_TO_SCAN((x0, y0, z0)); b = WORLD_TO_SCAN((x1, y1, z1))
            inb = ((X >= a[0]) & (X <= b[0]))[:, None, None] & ((Y >= a[1]) & (Y <= b[1]))[None, :, None] \
                & ((Z[k0:k2] >= a[2]) & (Z[k0:k2] <= b[2]))[None, None, :]
            keep |= inb & M[:, :, k0:k2]
        log('designed parts kept: %d boxes, %.2f cm3' % (len(KEEP_BOXES), vox(int((keep & M[:, :, k0:k2]).sum()))))
    Cx &= ~keep
    near = Cx.copy(); near[:, :, kU - k0:] |= U[:, :, None]
    sl = (slice(None), slice(None), slice(k0, k2))
    F = M[sl] | Cx
    # what goes: near the inside (within REACH of it) and more than WALL from the outside, in one piece
    # with the crankcase (so it opens at the top and bottom and never leaves a sealed hole)
    nt = max(1, int(round(WALL / G)))
    E = ~dil2(~F, nt) & dil2(near, max(1, int(round(REACH / G)))); del near
    # ...and WALL from the outside up and down too. Measured only across each slice, it cut slits through
    # the side walls where air is right above or below them (under the top rail, over the lower ledge;
    # Marcelo 2026-12-02). Only the crankcase's own openings may be cut through: above the slab its outline
    # (U) and below it its bottom slice count as solid here.
    Fm = F.copy(); Fm[:, :, kU - k0:] |= U[:, :, None]       # the open top: the deck goes, so air there doesn't count
    Fz = np.concatenate([np.repeat(Cx[:, :, :1] | F[:, :, :1], nt, axis=2), Fm,
                         np.repeat(U[:, :, None], nt, axis=2)], axis=2); del Fm
    for d in range(1, nt + 1):
        E &= Fz[:, :, nt + d:nt + d + F.shape[2]] & Fz[:, :, nt - d:nt - d + F.shape[2]]
    del Fz
    H = flood(E & Cx, ~E, (0, 1, 2)); del E, Cx
    H &= ~keep; del keep                                  # never hollow around the pulley axes
    # no ceilings inside (printed upright, a ceiling needs supports): going up, the hollow may only stay
    # or widen. Built from the top down: each slice's hollow is cut back to the one above it, plus one
    # voxel every second slice (about 27 degrees from vertical, inside Cura's 35 degree support angle).
    bridge = np.zeros_like(H)                              # the designed floor: no slope under it (bar the ribs)
    if WORLD_TO_SCAN is not None:
        x0, x1, y0, y1, z0, z1 = KEEP_BOXES[0]
        a = WORLD_TO_SCAN((x0, y0, z0)); b = WORLD_TO_SCAN((x1, y1, z1))
        bx = (X >= a[0]) & (X <= b[0])
        for r0, r1 in FLOOR_RIBS:
            ra, rb = WORLD_TO_SCAN((r0, 0, 0))[0], WORLD_TO_SCAN((r1, 0, 0))[0]
            bx &= ~((X >= ra) & (X <= rb))
        bridge = bx[:, None, None] & ((Y >= a[1]) & (Y <= b[1]))[None, :, None] \
            & ((Z[k0:k2] >= a[2]) & (Z[k0:k2] <= b[2]))[None, None, :] & F
    up = np.ones(shape[:2], bool)                          # open above the top
    for k in range(H.shape[2] - 1, -1, -1):
        H[:, :, k] &= dil2(up[:, :, None], 1)[:, :, 0] if k % 2 else up
        up = H[:, :, k] | ~F[:, :, k] | bridge[:, :, k]     # empty in the result: hollowed, never solid, or bridged
    del bridge
    if DEBUG is not None: DEBUG['H'] = H.copy()
    F &= ~H
    log('crankcase hollowed: removed %.1f cm3, block %.1f -> %.1f cm3' % (
        vox(H.sum()), vox(M.sum()), vox(M.sum() - M[sl].sum() + F.sum())))
    M[sl] = F; del F
    # loose bits: hollowing can cut off a piece that was held on only through the inside. Every loose piece
    # is dropped, never reconnected (putting material back grew 6 mm pyramids inside the crankcase;
    # Marcelo 2026-12-02). A piece of WARN_LOOSE or more means the source probably needs fixing there, so
    # it is reported as a WARNING with its size and place, and run.sh shows it.
    clo, chi = box(TR['crank_pulley'])
    anchor = np.zeros(shape, bool)                         # the crank pin: never hollowed, part of the block
    anchor[:ix(0, chi[0] + KEEP_DEPTH)] = (np.hypot(Y[:, None] - cy, Z[None, :] - cz) < KEEP_R)[None]
    Mm = smooth(M) >= 0.5
    if WORLD_TO_SCAN is not None:                          # the designed parts are part of the block, not loose bits
        for x0, x1, y0, y1, z0, z1 in KEEP_BOXES:
            a = WORLD_TO_SCAN((x0, y0, z0)); b = WORLD_TO_SCAN((x1, y1, z1))
            anchor[ix(0, a[0]):ix(0, b[0]) + 1, ix(1, a[1]):ix(1, b[1]) + 1, ix(2, a[2]):ix(2, b[2]) + 1] = True                                  # what the mesh will keep (thin bridges vanish)
    todo = Mm & ~flood(anchor & Mm, ~Mm, (0, 1, 2)); del Mm, anchor, H
    small = 0
    while todo.any():
        seed = np.zeros(shape, bool); seed[tuple(np.argwhere(todo)[0])] = True
        piece = flood(seed, ~todo, (0, 1, 2)); todo &= ~piece
        M &= ~dil6(piece)                                  # with the thin edge the blur would have hidden
        v = vox(piece.sum())
        if v < WARN_LOOSE: small += v; continue
        w = np.argwhere(piece); lo, hi = w.min(0), w.max(0)
        log('WARNING loose piece dropped: %.2f cm3 at x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f mm (check the source there)'
            % (v, X[lo[0]], X[hi[0]], Y[lo[1]], Y[hi[1]], Z[lo[2]], Z[hi[2]]))
    del todo
    if small: log('dropped small loose bits: %.2f cm3' % small)

    # --- 2. the alternator, solid inside its can
    plo, phi = box(TR['alternator_pulley']); py, pz = (plo[1] + phi[1]) / 2, (plo[2] + phi[2]) / 2
    R = np.hypot(Y[:, None] - py, Z[None, :] - pz)
    th = ((np.arctan2(Z[None, :] - pz, Y[:, None] - py) + np.pi) / (2 * np.pi) * 72).astype(int) % 72
    ring = (R > 3.5) & (R < 30)                            # off the pin, within reach of the can
    inner = {}                                             # x index -> (angles with a wall, median wall radius)
    for i in range(ix(0, phi[0]), shape[0]):
        rr = np.full(72, np.inf); s = M[i] & ring
        np.minimum.at(rr, th[s], R[s])
        f = np.isfinite(rr); inner[i] = (int(f.sum()), float(np.median(rr[f])) if f.any() else 0.0)
    i0 = min(i for i, (na, _) in inner.items() if na >= 66)  # the can: full turns of wall behind the pulley
    i1 = i0
    while i1 + 1 in inner and inner[i1 + 1][0] >= 66: i1 += 1
    r_fill = float(np.median([r for i, (na, r) in inner.items() if i0 <= i <= i1 and r > 8]))
    before = int(M[i0:i1 + 1].sum())
    M[i0:i1 + 1] |= (R < r_fill)[None]
    log('alternator filled: x %.1f..%.1f mm, radius %.1f mm, +%.1f cm3' % (X[i0], X[i1], r_fill, vox(M[i0:i1 + 1].sum() - before)))

    # --- 3. no sealed holes: filling the crankcase closes off small pockets behind its rear wall, which
    # would print as hidden walls inside the solid (and show as an extra shell in the mesh)
    edge = np.zeros(shape, bool); edge[[0, -1]] = True; edge[:, [0, -1]] = True; edge[:, :, [0, -1]] = True
    void = ~M & ~flood(edge, M, (0, 1, 2)); del edge
    M |= void
    log('sealed holes filled: %.2f cm3' % vox(void.sum()))
    return flat_bottom(clear(slope(vault(M, org, G), org, G, TR, surface, 'block'), org, G, 'block'), org, G)


# --- manifolds: air channels (Marcelo 2026-12-02) ---------------------------------------------------
# Air comes in through the intake and smoke goes out through the exhaust, so both need open pipes. The
# source has them, but the scan fills them: from inside a bent pipe no straight ray gets out. So:
#   1. the inside is found by flooding from outside through the part's own surface: whatever the flood
#      reaches but the scan called solid is the inside of the pipes (and the plenum and carburettor body).
#   2. the pipe walls are thickened inward by CH_WALL_ADD, so they print (source walls are thin).
#   3. no supports inside: printed the way PRINT_DOWN says, every roof inside is made pointed, no steeper
#      than CH_ANGLE from vertical (Cura's support angle on this printer is 35), so a round pipe becomes
#      a teardrop inside its circle. Done in a grid turned so up is +z, slice by slice from the top: a
#      slice's channel stays where it is under the channel (or open air) above, grown by the slope, or on
#      its own middle line (ridge), where a roof starts as a line one voxel wide.
#   4. only channel connected to the outside is kept; pockets left closed off stay solid.
# Channel sizes follow the source pipes (about 6 mm inside on v7). Review CH_WALL_ADD if the model is
# scaled down (Marcelo: "we may scale the model down at some point").
CH_WALL_ADD = 0.4   # mm, pipe walls thickened inward by this
CH_ANGLE = 30.0     # degrees from vertical, steepest roof inside a channel (35 in Cura, 5 to spare)
# print direction of each part: the direction that points down onto the bed. plates.py uses the same, so
# the pointed roofs end up on top. (These were plates.py's own choices for v7 before the channels.)
PRINT_DOWN = {'exhaust_manifold': (0.0, 0.70710678, 0.70710678), 'intake_manifold': (0.0, 1.0, 0.0),
    # shaped to print without support this way up (simplifying, below)
    'block': (0.0, 0.0, -1.0), 'cylinder_head': (0.0, 0.0, -1.0),
    'flywheel': (-1.0, 0.0, 0.0), 'alternator_pulley': (1.0, 0.0, 0.0)}


def ero2(a, n):
    return ~dil2(~a, n)


def ridge(h):
    """The middle line of each slice's hollow (h is [x, y, 1]): voxels at least as deep inside it as their
    8 neighbours. A closed roof has nothing open above it, so it can only start from a line like this."""
    d = np.zeros(h.shape, np.int16); e = h.copy()
    while e.any(): d += e; e = ero2(e, 1) & e
    m = d.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            xs = slice(max(dx, 0), d.shape[0] + min(dx, 0)); xd = slice(max(-dx, 0), d.shape[0] + min(-dx, 0))
            ys = slice(max(dy, 0), d.shape[1] + min(dy, 0)); yd = slice(max(-dy, 0), d.shape[1] + min(-dy, 0))
            np.maximum(m[xd, yd], d[xs, ys], out=m[xd, yd])
    return h & (d >= m)


def turn_to_up(down):
    """Rotation matrix taking the print's down direction to -z (so up is +z)."""
    d = np.array(down, float); d /= np.linalg.norm(d); t = np.array([0.0, 0.0, -1.0])
    v = np.cross(d, t); c = float(d @ t)
    if np.linalg.norm(v) < 1e-9: return np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def manifold(M, org, G, TR, surface, name):
    shape = M.shape; vox = lambda n: n * G ** 3 / 1000
    # 1. the inside: reached by a flood from outside, but solid to the scan
    W = dil6(surface(TR[name]))
    edge = np.zeros(shape, bool); edge[[0, -1]] = True; edge[:, [0, -1]] = True; edge[:, :, [0, -1]] = True
    E = M & flood(edge, W, (0, 1, 2)); del W, edge
    # 2. thicker walls: the source's walls grow into the inside
    C = E.copy(); Wsrc = M & ~E
    for _ in range(max(1, int(round(CH_WALL_ADD / G)))): Wsrc = dil6(Wsrc)
    C &= ~Wsrc; del Wsrc
    log('%s: inside found %.1f cm3, after thicker walls %.1f cm3' % (name, vox(E.sum()), vox(C.sum()))); del E
    # 3. pointed roofs, in a grid turned so the print's up is +z
    R = turn_to_up(PRINT_DOWN[name])
    idx = np.argwhere(M); c0 = org + (idx.min(0) + 0.5) * G; c1 = org + (idx.max(0) + 0.5) * G; del idx
    corners = np.array([[x, y, z] for x in (c0[0], c1[0]) for y in (c0[1], c1[1]) for z in (c0[2], c1[2])])
    rc = corners @ R.T; ro = rc.min(0) - 2 * G; rs = tuple(np.ceil((rc.max(0) - ro) / G).astype(int) + 4)
    def back(k):
        """original-grid index of every voxel in slice k of the turned grid, and which are in range"""
        i, j = np.meshgrid(np.arange(rs[0]), np.arange(rs[1]), indexing='ij')
        P = np.stack([ro[0] + (i + 0.5) * G, ro[1] + (j + 0.5) * G, np.full(i.shape, ro[2] + (k + 0.5) * G)], -1)
        ii = np.floor((P @ R - org) / G).astype(np.int32)    # P @ R = R^T p, back to the scan frame
        ok = np.all((ii >= 0) & (ii < shape), -1)
        return ii, ok
    Cr = np.zeros(rs, bool); Ar = np.ones(rs, bool)          # channel, and open air, in the turned grid
    for k in range(rs[2]):
        ii, ok = back(k); a, b, cc = ii[..., 0][ok], ii[..., 1][ok], ii[..., 2][ok]
        Cr[..., k][ok] = C[a, b, cc]; Ar[..., k][ok] = ~M[a, b, cc]
    before = int(Cr.sum())
    slope = np.tan(np.radians(CH_ANGLE))
    for k in range(rs[2] - 2, -1, -1):                       # top down: each slice's roof from the one above
        h = Cr[..., k:k + 1]
        if not h.any(): continue
        steps = int(np.floor((k + 1) * slope)) - int(np.floor(k * slope))   # grow 0 or 1 voxel this slice
        above = Cr[..., k + 1:k + 2] | Ar[..., k + 1:k + 2]
        allowed = dil2(above, steps) if steps else above
        Cr[..., k:k + 1] = h & (allowed | ridge(h))
    log('%s: pointed roofs (up = %s) took %.1f cm3 back' % (name, tuple(round(-x, 2) for x in PRINT_DOWN[name]), vox(before - int(Cr.sum()))))
    del Ar
    # back to the scan grid: a channel voxel stays only if its place in the turned grid is still channel
    pts = np.argwhere(C); keep = np.zeros(len(pts), bool)
    for a in range(0, len(pts), 2_000_000):
        P = org + (pts[a:a + 2_000_000] + 0.5) * G
        jj = np.floor((P @ R.T - ro) / G).astype(np.int32)
        ok = np.all((jj >= 0) & (jj < rs), 1)
        kk = np.zeros(len(P), bool); kk[ok] = Cr[jj[ok, 0], jj[ok, 1], jj[ok, 2]]; keep[a:a + 2_000_000] = kk
    del Cr
    C[:] = False; C[tuple(pts[keep].T)] = True; del pts, keep
    # 4. only channel that reaches the outside
    air = ~M
    C = flood(C & dil6(air), ~C, (0, 1, 2)); del air
    M &= ~C
    log('%s: channel %.1f cm3, part %.1f cm3' % (name, vox(C.sum()), vox(M.sum())))
    channel_width(C, G, name)
    return M


def channel_width(C, G, name):
    """Log the pipe's bore: the widest round hole that fits in the channel (2 x how many one-voxel peels its
    deepest voxel survives x G). Review it when the model is scaled (Marcelo 2026-12-03)."""
    E = C.copy(); k = 0
    while E.any() and k < 250:
        k += 1; E = ~dil6(~E)
    log('%s: channel bore about %.1f mm' % (name, 2 * k * G))


# --- less support to pull off (Marcelo 2026-12-10: "have less annoying structures that are hard to remove") ---
# Slopes are CH_ANGLE from vertical, as the manifolds' roofs.
VAULT = (940.0, 961.0, 93.4, -42.5, -61.5)   # engine mm: the motor floor's x0, x1, middle y, underside, lowest z (ends inside the motor box's leg bars)
VAULT_RIBS = 3     # legs under the motor floor, joined by little vaults between them
VAULT_LEG_Y = 19.0 # mm, how far either side of the middle the legs may reach (they stop at the walls)
SLOPE_REACH = 2.5  # mm, slopes under outside bosses and ribs go no further than this from a wall
SLOPE_FROM = 917.0 # engine mm, x: no outside slopes in front of this
HOLE_WIDE = 3.2    # mm, side holes up to twice this wide get a pointed top instead of being filled
BLOCK_BOTTOM = -62.1   # engine mm: the block's bottom rail; the oil filter, 10 mm lower, is cut here
FLYWHEEL_BACK = 992.1; PULLEY_BACK = 910.6       # engine mm, x: the flat backs (bolt ends past them go)
# parts dropped in through the top of the block and head: no slopes in their way
DROP_IN = ('motor_box', 'gear_', 'fan', 'feed_tube', '130 DC motor', 'cross_flow_fan', 'e-cig_coil', 'middle_pin', 'crank_rod')


def centres(M, org, G):
    """The voxel centres along x, y and z, in engine mm."""
    o = np.asarray(WORLD_TO_SCAN((0, 0, 0)))
    return [org[i] + (np.arange(M.shape[i]) + 0.5) * G - o[i] for i in range(3)]


def vault(M, org, G):
    """Legs and slopes under the motor floor in the block, instead of 30 mm of support."""
    if WORLD_TO_SCAN is None: return M
    X, Y, Z = centres(M, org, G); x0, x1, yc, ztop, zlow = VAULT; t = np.tan(np.radians(CH_ANGLE))
    d = (ztop - Z) * t                                       # how far an opening may have widened by each height
    gap = (x1 - x0) / (VAULT_RIBS - 1)
    mid = np.min([abs(X - (x0 + (i + 0.5) * gap)) for i in range(VAULT_RIBS - 1)], axis=0)   # from a gap's middle
    half = gap / 2 - 1.0                                     # legs 2 mm thick (1 mm at the ends)
    solid = ~((abs(Y - yc)[:, None] < d)[None] | (mid[:, None, None] < np.minimum(d, half)))
    a = ((X >= x0) & (X <= x1))[:, None, None] & (abs(Y - yc) <= VAULT_LEG_Y)[None, :, None] & ((Z < ztop + 0.3) & (Z > zlow))[None, None]
    # only inside the crankcase: between its walls in each slice
    n0 = int(M.sum()); mid_y = int(np.argmin(abs(Y - yc)))
    inside_l = ~np.maximum.accumulate(M[:, :mid_y][:, ::-1], axis=1)[:, ::-1]
    inside_r = ~np.maximum.accumulate(M[:, mid_y:], axis=1)
    inside = np.concatenate([inside_l & M[:, :mid_y].any(1, keepdims=True), inside_r & M[:, mid_y:].any(1, keepdims=True)], axis=1)
    M |= a & solid & inside
    log('block: %.2f cm3 of slopes under the motor floor' % ((int(M.sum()) - n0) * G ** 3 / 1000))
    return M


def slope(M, org, G, TR, surface, name):
    """Slopes under whatever sticks out of the walls, and pointed tops in side holes. Printed with +z up."""
    if WORLD_TO_SCAN is None: return M
    n0 = int(M.sum()); other = np.zeros(M.shape, bool); drop = np.zeros(M.shape[:2], bool)
    for n, T in TR.items():
        if n == name: continue
        s = surface(T); other |= s
        if n.startswith(DROP_IN): drop |= s.any(2)
    other = dil6(dil6(other))
    edge = np.zeros(M.shape, bool); edge[[0, -1]] = True; edge[:, [0, -1]] = True; edge[:, :, [0, -1]] = True
    free = flood(edge, M | other, (0, 1, 2)) & ~drop[:, :, None]; del other, edge   # not inside another part
    b2 = np.zeros(M.shape, bool); b2[[0, -1]] = True; b2[:, [0, -1]] = True
    n = int(round(HOLE_WIDE / G))
    hole = ~M & ~dil2(flood(b2, dil2(M, n), (0, 1)), n); del b2
    free &= dil2(M, int(round(SLOPE_REACH / G)))
    free[centres(M, org, G)[0] < SLOPE_FROM] = False         # alternator, pump, filter and spouts went lumpy
    M = slopes(M, free, hole)
    log('%s: %.2f cm3 of slopes outside' % (name, (int(M.sum()) - n0) * G ** 3 / 1000))
    return M


def slopes(M, free, hole):
    """Fill the voxels of free that are further under solid than CH_ANGLE allows. hole's middle lines stay open."""
    t = np.tan(np.radians(CH_ANGLE)); M = M.copy()
    for k in range(M.shape[2] - 2, -1, -1):
        if not free[:, :, k].any(): continue
        steps = int(np.floor((k + 1) * t)) - int(np.floor(k * t))
        open_ = ~M[:, :, k + 1:k + 2]
        if steps: open_ = dil2(open_, steps)
        h = hole[:, :, k:k + 1]
        if h.any(): open_ = open_ | ridge(h)
        M[:, :, k] |= free[:, :, k] & ~open_[:, :, 0]
    return M


def flat_bottom(M, org, G):
    """The oil filter cut off level with the block's bottom rail, so the block prints standing on the rail."""
    if WORLD_TO_SCAN is None: return M
    low = centres(M, org, G)[2] < BLOCK_BOTTOM
    log('block: %.2f cm3 cut off below its bottom rail' % (int(M[:, :, low].sum()) * G ** 3 / 1000))
    M[:, :, low] = False
    return M


def flat_back(M, org, G, name):
    """The back (the side on the bed) flat: bolt ends past it cut off, the hub dish filled, the rim sloped."""
    if WORLD_TO_SCAN is None: return M
    X = centres(M, org, G)[0]
    if name == 'alternator_pulley':
        M[X > PULLEY_BACK] = False; return M
    M[X < FLYWHEEL_BACK] = False; i0 = int(np.flatnonzero(X >= FLYWHEEL_BACK)[0])
    yy, zz = np.nonzero(M.any(0)); cy, cz = (yy.min() + yy.max()) / 2, (zz.min() + zz.max()) / 2
    R = np.hypot(np.arange(M.shape[1])[:, None] - cy, np.arange(M.shape[2])[None] - cz) * G
    first = M.argmax(0); has = M.any(0)
    for j, k in np.argwhere(has & (R < 14)): M[i0:first[j, k], j, k] = True
    T = np.moveaxis(M, 0, 2)                                 # the bed side first: +x is up
    free = np.zeros(T.shape, bool); free[:, :, i0:] = True
    return np.ascontiguousarray(np.moveaxis(slopes(T, free & (R > 18)[:, :, None], np.zeros(T.shape, bool)), 2, 0))


SHAPES = {'block': block,
          'cylinder_head': lambda M, org, G, TR, surface: clear(slope(thicken(M, org, G, 'cylinder_head'), org, G, TR, surface, 'cylinder_head'), org, G, 'cylinder_head'),
          'flywheel': lambda M, org, G, TR, surface: flat_back(M, org, G, 'flywheel'),
          'alternator_pulley': lambda M, org, G, TR, surface: flat_back(M, org, G, 'alternator_pulley'),
          'exhaust_manifold': lambda M, org, G, TR, surface: manifold(M, org, G, TR, surface, 'exhaust_manifold'),
          'intake_manifold': lambda M, org, G, TR, surface: manifold(M, org, G, TR, surface, 'intake_manifold')}
