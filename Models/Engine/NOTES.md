# Engine model — 3D print with working flywheel and fan

Project folder: `~/Development/Projects/3d/Models/Engine/` — `NOTES.md` (this file), `scripts/` (old versions in `scripts/archive/`), `source/`, `output/`, `images/`.

Started 2026-11-13.

## Goal

Print a simplified copy of the downloaded engine model, about **10 cm long**, with a small motor inside
that turns the flywheel and, through a rubber-band belt, the fan at the front, so it looks like a running engine.

## Source model

| File                                                             | Contents                                      |
| ---------------------------------------------------------------- | --------------------------------------------- |
| `source/engine-gltf.zip` (copy of `~/Downloads/archive (2).zip`) | `scene.gltf` + `scene.bin` — **working copy** |
| `source/engine.usdz` (copy of `~/Downloads/scene.usdz`)          | Same model as USD (`scene.usdc`), not used    |

- 143 meshes, ~2.3 million triangles — far too detailed to print at 10 cm.
- Proportions (x, y, z): 0.659 × 0.584 × 0.726 model units.
- Front: fan, water-pump pulley, alternator, crank pulley, belt. Back: flywheel with ring gear.
- Parts have **no useful names** (`Mesh_0`…`Mesh_142`, materials `App…`), and some meshes were merged
  by material, so one mesh can hold several physical parts. Parts are identified by position, shape
  and a labelled contact sheet.

## Part map (from contact sheet `images/engine-parts-contact-sheet.png`)

| Part                       | Mesh     | Note                                       |
| -------------------------- | -------- | ------------------------------------------ |
| Flywheel (incl. ring gear) | Mesh_115 | Merged with small pieces elsewhere — split |
| Fan                        | Mesh_17  |                                            |
| Fan pulley (behind fan)    | Mesh_25  | Merged with other pieces — split           |
| Crank pulley (lower front) | Mesh_138 | Merged with other pieces — split           |

**The file is upside down** — rotate 180° around X (the crank axis) before any work. Plan image:
`images/engine-plan.png`.
| Belt | Mesh_3 | Removed — rubber band replaces it |
| Crankshaft | Mesh_104 | Its axis = where the 3 mm axle goes |
| Internals (pistons, rods 140, camshaft 69, timing gear 53, chain 4, valves/springs) | various | Removed — makes room for the motor |

To be confirmed by the user.

## Decisions

| #   | Decision                                                                                          | Why                                                                                              |
| --- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| 1   | Edit with Blender, scripted (headless)                                                            | Handles glTF, can fuse, remesh, decimate and export STL                                          |
| 2   | Print size ~10 cm long                                                                            | User's choice                                                                                    |
| 3   | ~~Worm gear + 130 motor crosswise~~ → **N20 geared motor (~300 rpm @ 6 V), parallel to the axle** | User wanted the motor parallel; worm only works at 90°. Gearbox is built in — no worm set to buy |
| 4   | N20 drives the axle through **one pair of printed 1:1 spur gears** (module 1, ~15T)               | Module 1 is printable; N20 output and axle are both 3 mm                                         |
| 5   | Crank axle: 3 mm steel rod through the block — flywheel at the back, crank pulley at the front    | One axle, no extra gears                                                                         |
| 6   | Rubber band as belt: crank pulley → fan pulley; fan pulley on its own short axle                  | Simple, cheap                                                                                    |
| 7   | ~~Buy the small gears~~ — no longer needed with the N20                                           | Module 1 gears print fine                                                                        |
| 8   | Reuse the existing model as the starting point                                                    | Keeps the look; only add the internal mechanism                                                  |
| 9   | Exhaust manifold (Mesh_0, 4-into-1) **hollow**, open into the hollow block                        | Air flows from inside the engine out through the pipes                                           |
| 10  | Add an **exhaust pipe** from the manifold outlet, down and back past the flywheel                 | Same bore as the manifold outlet                                                                 |

| 11 | Exhaust pipe stops just behind the flywheel (stub) | Can be extended later |

### Smoke system (idea, 2026-11-13 — open)

- Oil cap: removable, push-fit (no thread). Glycerin is poured in through it.
- 4 mm hose from the oil cap down to a **glycerin container** inside the block.
- E-cig coil (solenoid) in the container heats the glycerin → smoke.
- **Fan inside the engine** pulls outside air in, past the coil, and pushes smoke out through the hollow manifold and exhaust.
- User's idea: fan driven by the crank, geared faster than the flywheel.
- Air intake: suggested through the **air filter** on top (already a mesh).

Concerns raised:

- Coil runs ~200 °C+; PLA softens ~60 °C, PETG ~80 °C → heater must sit in a metal housing (e.g. a ready-made atomizer with wick), not directly in printed plastic.
- A bare coil without a wick tends to burn the glycerin (acrid) rather than vaporise it.
- Coil draws 2–4 A → needs a protected Li-ion cell and a switch.
- Space at 10 cm is tight for motor + worm + tank + heater + fan → consider a bigger print.
- A ready-made RC model smoke generator (heater + wick + fan in one unit) would replace the DIY coil and the crank-driven fan.

User: print size can grow as needed. E-cig atomizer keeps heat inside its own housing — acceptable fallback.

**Decision: DIY.** Ready-made units too expensive / unavailable. Use the dismantled e-cig atomizer
(cylinder ~10 mm Ø × 20 mm) in a printed holder; design our own fan.
Airflow: air filter (intake) → blower → atomizer → hollow manifold → exhaust stub.

Blower: printed centrifugal (snail housing). Motor chosen: single-shaft N20 300 rpm (https://www.ebay.co.uk/itm/267082315931).
**Two-stage rubber-band step-up**: crank → intermediate pulley on its own axle (~4×) → blower (~4×) = ~16×, ~4,800 rpm at full speed.
Dual-shaft N20 (rear shaft at motor speed) was the alternative — rejected. Mount also fits a 130 motor as a fallback. Chosen for realism — more power → faster spin → more smoke flow.

Controls: one speed controller for the motor, a separate one for the burner (heater power sets how much glycerin burns).
For now battery + controllers sit **outside**; wires exit through the **bottom** of the engine. Base/compartment later.

### Layout check at 150 mm (2026-11-13) — `images/engine-layout.png`

Placeholder blocks inside the ghosted engine; everything fits with room to spare.

- Axle on the original crank line (y 83, z 52 mm), front pulley → flywheel.
- Worm wheel + worm + motor near the flywheel end; motor crosswise.
- Big pulley on the crank → blower in the upper block, front half.
- Atomizer next to the blower outlet, on the manifold side.
- Glycerin tank in the head, under the oil cap.

RC smoke unit options (rejected, kept for reference):

- CHICHIYANG 1/10, metal, split air pump + control board, 7.4–11.1 V, ~£39 — https://www.amazon.co.uk/CHICHIYANG-Simulation-Generator-Generation-Accessory/dp/B0CPQ6JN61
- MOOKEENONE 1/10, throttle-linked — https://www.amazon.co.uk/MOOKEENONE-Crawler-Generator-Simulator-Replacement/dp/B0BNDK6448
- AD-RC set incl. smoke chamber + 30 ml oil — https://www.ebay.co.uk/itm/112666123594
- 1/16 tank unit (smaller) — https://www.amazon.co.uk/NATEFEMIN-Simulation-Exhaust-Generator-Henglong/dp/B0C3BV16KX

Manifold sizes at 10 cm: ~57 mm long, pipes ~4–5 mm across → ~2.5 mm bore with 1 mm walls.
Bore must stay round and unsupported inside (supports can't be removed from a pipe).

## Motor

**Now: N20 geared motor, 6 V, ~300 rpm, 3 mm D-shaft, 12 × 10 × ~25 mm + gearbox.**

- https://www.ebay.co.uk/itm/267082315931 (GA12-N20, 300 rpm @ 6 V, 3 mm × 10 mm shaft)
- https://www.amazon.co.uk/Motor-30-3000RPM-Electric-Reduction-Motors/dp/B0DKXNB724 (choose 300 rpm)

Previously considered (dropped):

- 130/030-size DC motor: **25 mm long, 20 mm wide, 15 mm tall**
- Shaft: **2 mm diameter, 7.5 mm long** (enough for a pressed-on worm)
- Listing: https://www.ebay.co.uk/itm/397408355262

## Materials to order

Not verified by hand — check the bores before ordering: **worm 2 mm** (motor shaft), **wheel 3 mm** (axle).

| #   | Part                                                              | Link                                                                            | Note                                       |
| --- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------ |
| 1   | ~~Brass worm gear set, module 0.5, 1:25~~ (dropped — N20 instead) | https://www.ebay.co.uk/p/1494496719                                             | Reportedly 2 mm worm bore, 3 mm wheel bore |
| 2   | Brass worm gear sets, several modules/sizes (alternative)         | https://www.ebay.co.uk/itm/404552199513                                         | No 2 mm worm bore seen                     |
| 3   | Plastic gear pack, module 0.5, 200 pcs (backup)                   | https://www.amazon.co.uk/200pcs-Plastic-Single-Reduction-Electric/dp/B08GQ85R37 | Worms fit 130 motors                       |
| 4   | Plastic worm set for 130 motors, 11 pcs                           | https://www.amazon.co.uk/11pcs-K002B-Plastic-Motor-Parts/dp/B0F59XT6G4          | Needs a wheel from #3                      |
| 5   | 3 mm × 100 mm stainless rod, 5-pack (crank axle, fan axle)        | https://www.amazon.co.uk/sourcing-map-Diameter-Stainless-Steel/dp/B088PBSBTJ    | File the ends                              |
| 6   | Rubber band                                                       | —                                                                               | Belt, crank pulley → fan pulley            |

## Approach

1. **Identify parts** — labelled contact sheet of every mesh; confirm flywheel, fan, crank pulley, fan pulley. ← in progress
2. **Separate moving parts** — split merged meshes; flywheel, crank pulley, fan + pulley become their own prints.
3. **Simplify the body** — fuse the static parts into one solid (voxel remesh), drop detail finer than
   the nozzle can print, decimate to ~200k triangles.
4. **Hollow the block** — removable sump/lid for access; motor holder crosswise; worm/wheel clearance;
   3 mm axle holes through front and back; fan axle hole; wire exit.
5. **Shaft fittings** — 3 mm bores in flywheel and crank pulley; fan pulley bore for its axle; groove
   in pulleys for the rubber band.
6. **Export** — one STL per part, check in slicer, test-print the motor holder first.
7. **Adjust** when the gears arrive — measure and update holder/clearances.

## Open questions

- Confirm which meshes are the flywheel, fan, crank pulley and fan pulley (contact sheet).
- Exact gear dimensions once the parts arrive.
- Power: battery type and switch location.

## Version 1 — 2026-11-13

Folder: `output/v1/` — `preview.png`, `engine-assembly.usdz` (open with Quick Look), `engine-v1.blend`, and one STL per part.

| Part                             | File               | Notes                                                                                                                          |
| -------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------------ |
| Block (body, hollow, 3 mm walls) | `block.stl`        | Axle hole Ø3.4 front→back on crank line; Ø3.0 blind hole for fan pin; oil-filler seat Ø6.5 × 6 + Ø4.2 hose hole down to cavity |
| Sump (removable)                 | `sump.stl`         | Split at z = 36 mm; Ø8 wire hole in the floor; original floor window closed with a 3 mm plate                                  |
| Oil cap (push-fit)               | `oil_cap.stl`      | Ø6.1 peg into the Ø6.5 seat                                                                                                    |
| Flywheel                         | `flywheel.stl`     | Ø3.1 bore (press fit on 3 mm rod)                                                                                              |
| Crank pulley                     | `crank_pulley.stl` | Hub added, Ø3.1 bore                                                                                                           |
| Fan + fan pulley (one piece)     | `fan.stl`          | Ø3.4 bore (spins on a 3 mm pin)                                                                                                |

Size: 150 × 133 × 165 mm. Parts exported in their assembled positions (not yet oriented for printing).

Not in v1 yet: N20 motor mount + drive gears, blower + its pulleys, atomizer holder, glycerin tank,
air intake from the air filter, hollow manifold + exhaust stub, screws/locating pins for sump, print orientation.
Inside of the block is rough (follows the original shape) — hidden, but worth smoothing later.

## How to rebuild from scratch (any session)

Everything is scripted. Project folder: `~/Development/Projects/3d/Models/Engine/`

- `build.sh` — one command: `./build.sh` (defaults: `source/engine-gltf.zip` → `output/latest/`) (~4 min).
  Needs Blender ≥ 4.5 at `/Applications/Blender.app` (MANIFOLD boolean solver). Verified from scratch 2026-11-13.
- `scripts/` — the stages, run in order by `build.sh`:

| Stage | Script                                                              | What it does                                                                                                                                                                                                                                                                                                                                                     |
| ----- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | `build1.py` (+`common.py`)                                          | Import glTF, rotate 180° about X (file is upside down), scale so length = 150 mm, bake transforms; split loose pieces to pick moving parts (flywheel = Mesh_115 near axis; crank pulley = Mesh_25 + Mesh_17 hub on axis; fan = Mesh_17 + Mesh_138 on fan axis y56 z89); drop belt Mesh_3; keep crankshaft Mesh_104 aside; voxel-remesh body 0.3 mm, parts 0.2 mm |
| 2     | `build2.py`                                                         | Delete small loose shells; close the window in the sump floor (2D hole fill, 3 mm plate at floor height); plug rear main-seal hole; voxel grid 1 mm; **outside = seen along any of 6 axis rays**; filler (solid eroded 3) unioned in; cavity = solid eroded 4 voxels (≈3 mm walls) inside core box, connected to the centre                                      |
| 3     | `build3.py` (+`helpers.py`)                                         | Cut cavity; axle Ø3.4 along x at (y83, z52); fan pin Ø3.0 at (y56, z89); wire hole Ø8 in sump floor; oil cap (Ø17.2 cut at (90.5, 76.5), z>146) + Ø6.1 peg, seat Ø6.5 × 6, hose Ø4.2; split sump at z = 36 inside x28–146, y50–118; bores: flywheel/crank pulley Ø3.1 (crank pulley gets Ø9 hub), fan Ø3.4                                                       |
| 4     | `build4.py`                                                         | N20 drive: motor axis 16.2 mm from axle at 210° (y 69.0, z 43.9), found by searching the cavity; sleeve 12.4 × 10.4 inner, 1.6 walls, x 75–95, open at the front, lip with Ø5 hole, web fused to the side wall; clearance pocket; two 16T module-1 involute gears, 5 mm wide, x 98.5–103.5 (axle gear Ø3.1 + hub, motor gear D-bore 3.1/2.6)                     |
| —     | `export.py`                                                         | Drop loose bits, decimate, write STLs + `engine-assembly.usdz` + `engine.blend`                                                                                                                                                                                                                                                                                  |
| —     | `view.py`, `explode.py`, `section.py`, `drivesec.py`, `sumpview.py` | Preview renders used to check each step                                                                                                                                                                                                                                                                                                                          |

All coordinates are mm in the 150 mm model, x = front (fan) → back (flywheel), z up.

## Version 2 — 2026-11-13

Folder: `output/v2/` (supersedes v1 — v1's hollow missed the crankcase).
New: proper hollow through the crankcase and sump (≈3 mm walls), N20 motor sleeve in the block,
`gear_axle.stl` + `gear_motor.stl`, `drive-cutaway.png`.

Assembly order (draft): sump off → slide motor into sleeve from the front end (wires toward the front) →
press motor gear on → push 3 mm rod in from the back through the axle gear → flywheel on the back, crank pulley on the front.

### Viewing the .blend (2026-11-13)
The model is in mm but Blender treats 1 unit as 1 m, so the engine looked 150 m big and the view started inside it.
`scripts/archive/v1-v4/viewsetup.py` (called by `export.py`) sets units to mm (scale 0.001), frames the view on the engine
and sets clip end 20 000. If the view is ever empty: in the 3D view press Home (View → Frame All).

### Filament estimate (v2, 2026-11-13)
Solid volumes: block 254 cm³, sump 26, flywheel 12.7, fan 6.9, crank pulley 2.1, gears 1.1 + 0.9, oil cap 1.1 → ~305 cm³.
PLA at 1.24 g/cm³ = ~380 g if 100% solid; with normal infill (~15–20%) plus supports, roughly **250–350 g**.
A 1 kg spool is enough, including test pieces. User has no motor and not enough filament yet (2026-11-13) — printing deferred.

## Repository (2026-11-13)

Lives in `github.com/marcelovani/3d` (public) under `Models/Engine/`. Not committed (see root `.gitignore`):
`work/` and `output/` (rebuild with `./build.sh`). `source/engine-gltf.zip` is committed (CC BY 3.0, see below).

### Source licence (checked 2026-11-13)
Icosa Gallery page https://icosa.gallery/view/59QBP8GiT0q: "Internal Combustion Engine", by T-FLEX CAD ST (Free)
from Sketchfab, uploaded by Devin Marble, **CC BY 3.0**. Sharing and changing allowed with credit, licence link
and a note of changes → `source/engine-gltf.zip` is committed with `source/ATTRIBUTION.md`. The 86 MB `.usdz`
copy is not committed (unused, near GitHub's 100 MB limit).

## Version 3 — smoke system and separate parts (2026-11-13)

### Decisions (user, 2026-11-13)
| # | Decision | Why |
|---|----------|-----|
| 12 | Add-on parts printed separately: exhaust manifold, intake manifold + carburettor, air filter, alternator, oil filter (plus sump, rocker cover, oil cap, flywheel, fan, pulleys, gears) | Easier to print and assemble; **each can be a different PLA colour** |
| 13 | Parts joined with small screws: **1.5 mm starter holes**, user drills/screws | No tight printed fits needed |
| 14 | Rods: **2 mm starter holes** in pulleys, flywheel, fan, gears, plate bosses — user drills to the rod size. Exception: the long crank axle hole through the block stays full size (Ø3.4) so it runs straight; the motor gear keeps its exact D-bore | User has metal rods and drills |
| 15 | Removable **rocker cover** (split z = 127) | Top access to blower, atomizer, tank, hose |

### Smoke system layout (`scripts/archive/v1-v4/build5.py`)
- **Smoke module** = one separate part (purple in `images/v3-exploded.png`): plate + rod bosses + blower housing + duct + atomizer
  chamber. Assemble on the bench (impeller, lid plug, atomizer), lower in from the top with the rocker cover off, fix with
  2 screws through the block's -y wall at z 75 and 88 (x 63.5). The block gets a 0.4 mm clearance around it.
  (First try had it fused into the block — the impeller could not be fitted, so it was split out.)
- **Plate**: cavity cross-section at x 62–65 shrunk ~1 voxel so it drops in, z 70–127.
- **Belts** on the front side of the plate: crank inner pulley Ø28 (x 55–61, on the axle) → intermediate small Ø8;
  intermediate big Ø22 (x 49–55) → blower pulley Ø8. Ratio ≈ 3.5 × 2.75 ≈ 9.6 → ~2,900 rpm blower at 300 rpm crank.
  Intermediate rod at (y 84, z 85), blower rod at (y 80, z 118).
- **Blower**: scroll housing Ø25 inside, x 65–76 behind the plate, open at the back for the **blower_lid** (Ø9 inlet);
  **impeller** Ø22, 8 blades.
- **Blower lid**: push-in plug (no flange) x 74–76 with a Ø9 inlet; impeller blades end at x 73.4.
- **Atomizer chamber**: vertical tube ID 10.6 at (x 84, y 89), z 98–127, open at the top under the rocker cover; **chamber_cap**
  has a nipple for the glycerin hose (from the oil-cap filler) and a wire slot. Air enters at the top (duct from the housing,
  z 121–125.5), passes through the atomizer, leaves by the **outlet nipple** at the bottom (z 102, pointing +x).
- **Smoke gallery** (in the block): tube ID 4.5 along x at (y 100, z 106), x 49–132, with an **inlet nipple** pointing up at x 72.
  Join the chamber outlet nipple to it with a short piece of the 4 mm hose. Drilled into each of the 4 exhaust ports
  (found from the manifold channel: x 55, 79, 103, 127; y 104; z 110). The module is notched where the gallery passes.
- **Exhaust manifold** (separate part): hollowed by voxel erosion (0.4 mm grid, 1.2 mm walls) of the original Mesh_0;
  **exhaust stub** Ø7/Ø4 from the collector outlet (≈ x 95, y 120, z 74) down to z 58, then straight back to x 152
  (first try went down to z 30 and ran through the sump).
- **Air intake**: Ø5 hole down through the air filter, carburettor and intake into the head (path found by search, x 88, z 110).

### Add-on part boxes (`scripts/archive/v1-v4/build1.py`, islands fully inside go to the part)
air_filter (46,-4,138)–(110,57,172) · intake_manifold (38,-4,92)–(134,63,150) · alternator (12,18,36)–(58,60,90) ·
oil_filter (8,93,6)–(52,134,82) · exhaust_manifold (33,101,60)–(137,142,130).

### Stage 1 change: add-ons cut out of the fused block
Fusing the block alone (without the add-ons) dropped whole walls, because the voxel fuse leaks through the open ports.
So the block is fused **with** the add-ons and each add-on is then cut out grown by 0.4 mm (also the fitting gap).
Stage 2 counts the add-ons as walls for the inside/outside test but keeps the filler out of them.
Stage 3 cuts 0.5 mm clearance around flywheel, crank pulley and fan; stage 6 re-cuts 0.3 mm around the add-ons.

### Checks
- `scripts/archive/v1-v4/overlap.py` lists parts whose surfaces intersect. v3 final: only faces meant to touch (sump/cover split faces,
  oil cap and chamber cap seats, the two gears).
- `scripts/archive/v1-v4/explode.py` renders the coloured exploded view.

### Screw starter holes (`scripts/archive/v1-v4/build6.py`)
Sump 4, rocker cover 4 (vertical, in solid wall), exhaust 2, intake 2, oil filter 2, air filter → intake 2, smoke module 2.
Alternator: the holes did not reach into the alternator body (log warning) — drill those by hand when fitting.

### Known issues
- Some recesses on the block sides are filled flat (filler shows through where the original surface was open). Cosmetic.
- Wall check near the atomizer chamber flagged a few points closer than 2 mm to the outside (v3 first try) — pockets removed.

## Version 4: clean parts from the original (2026-11-13)

**Why:** the v3 STLs had holes and missing pieces. Three causes: the original is a display model
made of open surfaces; the v3 voxel remesh at 0.25–0.3 mm lost thin details; and the boolean
cuts plus decimation opened gaps. Decision: take each part straight from the original, make it
solid on its own, and work out the joins (axle, gears, screws, smoke system) later.

**How** (`scripts/archive/v1-v4/extract.py`, no booleans, no decimate):
1. Select the parts with the same boxes as v3 `build1.py`. The block is everything else; the belt (M3) is dropped.
2. Sample each part's surface into a voxel grid: 0.1–0.12 mm for small parts, 0.25 mm for the block.
3. Solid = every voxel that can't be seen from outside along any of the 6 axis directions.
4. Mesh it with OpenVDB (`convertToPolygons`, after a light 1-2-1 blur). The result is watertight by construction.
5. Drop loose pieces under 5% of the biggest (floating bolts, wires).
6. Block: fill it using every part's surface, so openings hidden behind the add-ons stay closed. Then remove each add-on and moving part from it, in voxel space.

**Run** (about 11 min; output/v4 is git-ignored):
```
cd Models/Engine
/Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/archive/v1-v4/extract.py -- scripts work/src/scene.gltf output/v4 [part ...]
/Applications/Blender.app/Contents/MacOS/Blender -b output/v4/engine-parts.blend -P scripts/archive/v1-v4/partviews.py -- output/v4/views
```
`work/src/scene.gltf` is unzipped from `source/engine-gltf.zip`, the same as stage 1 of build.sh.

**Parts:** block, flywheel, crank_pulley, fan, air_filter, intake_manifold, alternator, oil_filter, exhaust_manifold.

**Known issues:**
- Islands centred in an add-on box that stick out by no more than 15 mm now go to that add-on, which moved most of the carburettor off the block. One small bracket is still on top of the block.
- A few hundred to about 1,500 non-manifold edges on the block, air filter, intake and alternator, where two surfaces touch. Slicers usually repair these.
- Rocker cover and sump are still part of the block; they'll be split when we design the joins.

**Status (2026-11-14): parked.** v4 is better than v3 but still not good enough: Cura shows lots of
orphan edges. Next: Marcelo will simplify the source model himself, then we try again with a
simpler approach on the simplified source.

## Version 5: virtual scan of the simplified source (2026-11-21)

**Source:** Marcelo simplified the model by hand in Blender (`work/strip1..8.blend`). `strip7.blend` is
copied to `source/engine-simplified.blend` and is the source from here on: 28 pieces, 2.2M triangles,
already upright, all pieces in their assembled position. `strip8.blend` is the same file with the cylinder
head moved aside and the rocker cover and oil cap lifted (an exploded view); the shapes are identical.

**Approach ("virtual 3D scanner", `scripts/scan.py`)**, each piece on its own:
1. Scale so fan to flywheel (x) is 150 mm (factor 229.25), min corner at 0, orientation unchanged.
2. Sample the surface every G/2 into a voxel grid, 20,000 triangles at a time. G = piece size / 450, between
   0.08 and 0.25 mm (raised automatically if a rotated grid would pass 400M voxels).
3. A voxel is outside if a straight ray from it reaches open space without hitting the surface. Rays go in
   78 directions: the 6 axis directions plus 6 for each of 12 random rotations (seed 1). That carves
   pockets at an angle too, which v4's 6 directions could not.
4. Solid = not outside, plus the surface thickened to at least 0.6 mm (single-sided sheets and thin fins
   would otherwise print as nothing, and they caused v4's broken edges).
5. Mesh with OpenVDB after a light blur, adaptivity 0.1 (block: 3.1M -> 1.1M triangles, 157 -> 56 MB,
   still closed); drop loose crumbs under 1% of the biggest piece; count non-manifold edges and vertices
   (0 on every piece tested).

**Disk-full incident (2026-11-21):** the first full run sampled every point of a piece at once (the block
alone was 900M+ points) and kept them for all 12 rotations. Blender pushed 38 GB into macOS swap and the
disk filled up. Fixed: points are sampled in chunks straight into the grid, and the rotations use the
surface voxel centres (1.4M for the block) instead of the raw points. The block now peaks at 3.6 GB of
memory and takes about 70 s. Run long scans with a memory watchdog that kills Blender above 10 GB (see
the command below).

**Run** (output/ is git-ignored; `mkdir -p output/v5` first):
```
cd Models/Engine
(/Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/scan.py -- source/engine-simplified.blend output/v5 [meshNN ...] > output/v5/log.txt 2>&1 & B=$!; while kill -0 $B 2>/dev/null; do [ "$(ps -o rss= -p $B | tr -d ' ')" -gt 10000000 ] && kill $B; sleep 2; done)
/Applications/Blender.app/Contents/MacOS/Blender -b output/v5/scan.blend -P scripts/sheet.py -- output/v5/contact-sheet.png 4
```
Writes one STL per piece, named after the Blender object (`mesh13.stl` …), plus `scan.blend` and a contact sheet.

### v5 step 2: merge, split and name the pieces (2026-11-21)

`images/v5-source-pieces.png` numbers the 28 source pieces (biggest first). Marcelo chose:
- merge 3+10+22+20+16 into the cylinder head, with no gaps;
- merge 9+25 into the sump;
- split 4, 17, 23 and 26, which each held two separate parts.

`scripts/archive/v5/prepare.py` does it. It bakes world transforms, joins with `object.join`, and splits by k-means on
loose-island centres weighted by island size. A plain box-overlap clustering kept the alternator in one
piece, because small bolts bridge it to the water pump. It then renames everything and writes
`source/engine-parts.blend` + `.obj`. The original `engine-simplified.blend` is never changed.
```
/Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/archive/v5/prepare.py -- source/engine-simplified.blend source/engine-parts.blend
/Applications/Blender.app/Contents/MacOS/Blender -b source/engine-parts.blend -P scripts/sheet.py -- images/v5-parts.png 4 z
```
`sheet.py ... z` orders the parts from the top of the engine down: `images/v5-parts.png`.

Gaps measured (BVH nearest point, mm): 15–16 0.0, 26–72 0.0, 72–head 0.12, which the scan's 0.6 mm wall
closes on its own. **16 (mesh74) doesn't touch the head**: it is 3.6 mm away, and it sits on mesh28
(0.34 mm), which sits on the intake manifold (0.43 mm). So it was left out of the head, pending
Marcelo's decision.

Names were proposed from position: crank axis at y 87, z 52; fan axis at y 60, z 90 (mm, in the scan
frame). The table is in `prepare.py` `NAME`, still to be confirmed by Marcelo. The guesses most likely
to be wrong are the thermostat group (mesh28/74/9) and `head_front_cover` (mesh11).

### v5 step 3: second round of merges, deletes and gap fixes (2026-11-21), 21 parts

Marcelo's decisions, all in `prepare.py`:
1. thermostat cover + ring + disc + housing are now one `thermostat_housing`. It sits on the intake
   manifold, not the head (mesh74 never touched the head).
2. The names were approved.
3. `water_pump_hub` is merged into `water_pump`. `washer` and `rear_oil_seal` are deleted: both were
   paper-thin and nothing rested on them. The exhaust manifold meets the head, and the rear plate meets
   the block and the flywheel, at 0 mm either way.
4. `crank_pulley_bolt` becomes `crank_pin`, merged into `timing_cover`. The crank pulley slides onto it.
   - The pin keeps the shank, Ø3.66 mm, from where the head ended (head cut off) back 6.2 mm.
   - The timing cover has an 11 mm hole on the crank line, and the block's crank tunnel is open behind
     it, so the pin alone touched nothing. A plug, Ø12.2 mm and 2 mm deep, fills the hole and overlaps
     its rim by 0.6 mm.
   - The pulley bore is about Ø5.5, so it has about 0.9 mm clearance on the pin.

Gaps closed with `snap()`: the smaller part moves straight along the nearest-point vector until it
touches, plus 0.05 mm of overlap.

| Part moved | Onto | Moved (mm) |
| --- | --- | --- |
| thermostat top | thermostat housing | 0.39 |
| thermostat housing | intake manifold | 0.48 |
| water pump hub | water pump | 1.40 |
| oil cap | rocker cover | 0.65 |
| oil filter | timing cover | 0.14 |
| carburettor, with the air filter | intake manifold | 1.06 |

`scripts/contacts.py` lists every pair closer than 3 mm and each part's nearest neighbour.
Afterwards every static part touches at least one other. The only gap left is the crank pulley, 0.07 mm
from the timing cover, on purpose, because it spins.
```
/Applications/Blender.app/Contents/MacOS/Blender -b source/engine-parts.blend -P scripts/contacts.py
```
Open point: the earlier motor plan ran a 3 mm steel axle along the crank line to turn the crank
pulley. A solid pin there means the pulley is no longer driven by that axle.

### v5 step 4: third round of merges (2026-11-21), 14 parts

Numbers are from the 21-part sheet.
1. 6+7: `cylinder_head` now includes `head_front_cover`.
2. 4+8: `intake_manifold` now includes the carburettor.
3. 11+12: `fan` now includes `fan_pulley`.
4. 13+14+16+17+20: `block` now includes the timing cover (with the crank pin), alternator, rear plate and oil filter.
5. On hold, 5 (thermostat_housing) into the head: it sits on the intake manifold and is 2.0 mm from the head.
   Suggested putting it with the intake instead.

The timing cover (0.71 mm) and the alternator (0.47 mm) had gaps to the block. They were filled with
`bridge()` instead of `snap()`, because moving the timing cover would push it into the sump and water
pump, which stay separate. `bridge()` copies every face of the part lying within 1.6 mm of the block and
extrudes it onto the block (+0.1 mm), giving closed pads. Nothing moves, and the result is invisible from
outside.

`contacts.py` afterwards: every part touches another, except the crank pulley (0.07 mm, it spins).
The flywheel touches the block (rear plate) at 0.001 mm. It spins too, so it will need clearance when
the joins are designed.

### v5 step 5: thermostat into the intake, water pump cleaned up (2026-11-21), 13 parts

1. `thermostat_housing` is merged into `intake_manifold`: it sits on the intake (0.014 mm) and is 2 mm from the head.
2. `rehome_loose('water_pump', max_size=10)` sorts the pump's loose pieces.
   - Islands count as linked when within 0.15 mm, tested both ways. One way missed contacts: a small
     island's vertex can sit on a big island's face.
   - Bits under 10 mm move to the part they touch: a 7 mm tab with a peg and a 4 mm sliver, both
     touching the block at 0 mm.
   - Bigger pieces belong to the part. They stay, and `bridge()` fills their gap to the body, up to their
     measured gap + 0.5 mm.
   - The pump in the source is a stack of pieces with real gaps between them: body, ring, rear outlet
     housing and front flange, with gaps up to 3.6 mm. Filled, it scans as 1 solid (40 crumbs dropped).
   - Bug fixed on the way: deleting the first bit renumbered the vertices, so later bits copied and
     deleted the wrong ones. It now plans every move first, copies all bits out, then deletes once.
3. `run.sh` now reads `SRC` (default `source/engine-parts.blend`), so the scan works on the prepared parts.

Lesson: other parts may also be stacks of pieces with gaps. Check each scan's `pieces` count, which
should be 1, and fix any part that comes out in more than one piece the same way.

### v5 step 6: correction, the thermostat housing belongs to the head (2026-11-21)

Marcelo asked for 6+7+5 (head + head_front_cover + thermostat_housing). I argued it sat on the intake,
because it was 0.43 mm from the intake and 1.83 mm from the head, then snapped it 0.48 mm onto the intake
and merged it there. **He was right.** A gap that is the same all the way round can mean a spigot sitting
in a hole, and nearest distance alone doesn't show which part something is fixed to. Ask, don't argue
from one measurement.

Now: no snap onto the intake, so the housing stays where the source put it. `bridge()` fills its side
gap to the head (up to 2.33 mm, 758 faces), then it is merged into `cylinder_head`. The head test-scans
as 1 solid, 0 non-manifold edges, peak 3.7 GB. Steps 4 and 5 above, which put it in the intake, are
replaced by this.

### v5 step 7: water pump into the block, alternator pin recovered (2026-11-21), 12 parts

1. 7+10: `block` now includes `water_pump` (touching, 0.001 mm).
2. **Alternator pin.** The hand simplification deleted the alternator's insides, so the pulley had nothing
   to sit on.
   - `scripts/archive/v5/recover.py` finds islands of the original `source/engine.usdz`, which has the same
     coordinates as `engine-simplified.blend`, that lie in a region and are missing from the simplified
     file.
   - Region: a cylinder on the alternator pulley's axis (mesh120, the half with lower y), radius 15 mm,
     from the pulley's back face to 35 mm behind it.
   - `:shaft` keeps only thin pieces on the axis (radius 2.2 mm or less). They may pass through the
     pulley but not stick out in front.
   - Marcelo: "we only need the pin to be part of the alternator+block because the pulley will go onto
     the pin".
   - Result: 468 islands, 40.6 mm long, starting 4.2 mm behind the pulley's front face. Saved as
     `source/alternator-shaft.blend`, which is committed because `engine.usdz` is not.
   - Earlier tries pulled in the whole interior: 1,670 islands of rotor, windings, nut, washers and the
     original pulley's own pieces, which clashed with the separate pulley part.
   ```
   /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/archive/v5/recover.py -- source/engine.usdz source/engine-simplified.blend source/alternator-shaft.blend alternator_shaft "cyl:mesh120/pulley:15:35:shaft"
   ```
3. `attach_all(new, base)` splits the recovered object into pieces. Islands are linked when within
   0.15 mm, tested both ways; bounding boxes alone are not enough, because a ring's box contains
   everything inside it. Pieces touching the base join directly, and the rest are bridged nearest first,
   up to 5 mm. The shaft came as 3 pieces, all bridged, with gaps of 1.1 to 2.5 mm.
4. Scan memory cut: `seen()` and `blur()` no longer make full-size temporary copies (no `np.roll`, flipped
   views, in-place `not`), and the grid is handed to `to_mesh` without a second reference. The block
   (12-part version) scans to 1 solid, 0 non-manifold edges, peak 2.6 GB, down from >4 GB.
5. Test-scan finding, using closed solids (an inside test on the open-shell source is meaningless):
   - The pulley's back already overlaps the alternator front by up to about 2 mm in the original model,
     with or without the pin.
   - The pin scans to about Ø5 mm, against the pulley bore of Ø3.86 mm.
   - Both need clearance cuts when the joins are designed.

**In git (2026-11-21):** `source/engine-simplified.blend` (Marcelo's hand-simplified source, 65 MB) and
`source/alternator-shaft.blend` are committed. `source/engine-parts.blend` and `.obj` are git-ignored:
`prepare.py` rebuilds them, and the .obj is 181 MB, over GitHub's 100 MB file limit.

### v5 step 8: pulleys fit their pins (2026-11-21)

Marcelo approved: cut the fits at scan time, with a 0.3 mm gap. `scripts/fit.py` runs after the
scans; `run.sh` calls it automatically. For each (pulley, host) in `FITS`, currently `alternator_pulley`
on `block` and `crank_pulley` on `block`:
1. It finds the pulley's axis (its thinnest direction) and which end is the front: the back is the end
   where the host's own body (3.5 to 8 mm from the axis) is.
2. It measures the pin over the first 2.5 mm from its tip, because further back the host itself
   reaches into the pulley's length.
   - Alternator pin: radius 2.40 mm. Crank pin: radius 2.43 mm. Both are as scanned, thickened from
     1.95 and 1.83.
3. It opens the pulley's hole to the pin radius + 0.3 mm (`BORE_GAP`). The holes were 1.61 and 2.40.
4. It grows the pulley by 0.25 mm (`FACE_GAP`), using an OpenVDB level set of the closed mesh meshed
   at +0.25, and cuts that out of the host with the Manifold boolean. 0.25 is a little under 0.3, so the
   grown pulley never touches the pin's surface.
5. It checks the shared volume of pulley and host, from a Manifold INTERSECT. Both now share 0.000 mm³,
   and all three meshes have 0 non-manifold edges. Rerunning changes nothing.

Picture: `images/v5-alternator-pulley-fit.png`, a section through the alternator axis showing the pin
inside the opened pulley hole and the pocket in the alternator front.

Two traps found on the way:
- An STL keeps every triangle on its own. Welding it back merges surfaces that only touch (1,631
  edges with three or more faces), and the Manifold boolean then refuses the mesh. `scan.py` now also
  writes `<part>.blend` with the real topology, and `fit.py` works on those.
- A nearest-face inside/outside test is fooled at sharp corners: it reported thousands of buried
  vertices where the real shared volume was 0. Use INTERSECT volume instead.

### v5 step 9: block weight, plain crankcase inside, alternator filled (2026-11-21)

Marcelo sliced the scanned block in Cura (Ender 3 Pro, Low 0.28 mm, supports on): 218 g and a day.
With tree supports it was 183 g. An estimate from the mesh (2 walls, 4 top and bottom layers, 20% infill,
supports below anything steeper than 35°) put the 181 g as about 72 g walls, 45 g top and bottom
layers, 54 g supports and only 10 g infill. So the weight is surface, not thick walls. The block was
already hollow, and 40% of its surface was hidden once the head and sump are on. Filling the crankcase
solid would weigh more: 20% infill of 265 cm³ is more than the walls it replaces.

Decisions (Marcelo): fill the alternator solid, and give the crankcase a plain inside.

`scripts/shape.py` reshapes a part in voxel space after the scan and before meshing. `scan.py` calls it
for the parts in `SHAPES`, which is only `block` for now. For the block:
1. Find the crankcase inside. In each horizontal slice between the sump top and the head bottom, take
   the space enclosed by the block plus the surfaces of all the other parts. Bridge openings under 4 mm
   (`GAP_CLOSE` 2 mm). The flywheel counts as a solid disc, because its hub hole leads through the rear
   crank hole into the crankcase. Keep the 3D piece around the crank axis: 265 cm³.
2. Remove material that is within 6 mm of that inside (`REACH`, which takes webs and ribs up to 12 mm
   thick) and more than 2 mm from the outside (`WALL`, measured across each slice). Keep only what is in
   one piece with the inside, so no sealed hole is left. The pulley pins are never touched (8 mm round
   their axes, 15 mm deep).
3. Remove the deck too (Marcelo: "should be hollow inside the block but it is covered"). The deck is the
   plate with the 4 bores that the head sits on. The crankcase's outline from its top 5 mm (`TOP_SPAN`)
   carries on up through the deck, and the deck's holes inside it count as inside. The block is now open
   at the top like a box, with a 2 mm rim for the head. Picture: `images/v5-block-open-top.png`.
4. No ceilings inside. Built from the top down, each slice's hollow is cut back to what is empty in the
   slice above it, plus one voxel every second slice (about 27°). Going up, the hollow only stays the
   same or widens. Without this the inside followed the outside's flanges and made ledges, and supports
   went up instead of down. First version bug: it started from the deck, so the crankcase under it was
   filled almost solid (134 → 184 cm³) and Cura showed 182 g against 183.
5. Reconnect anything the hollowing cut off. The test uses the same blur the mesher uses, because a
   one-voxel bridge vanishes there.
6. Fill the alternator. Its can runs from x 21.0 to 47.3 mm, found as full turns of wall behind the
   pulley, with an inner radius of 13.3 mm. Everything inside that radius is filled (+12.4 cm³). The vents
   become shallow recesses.
7. Fill sealed holes. Filling the crankcase closed off small pockets behind the rear wall (0.76 cm³).
   They had shown up as a second shell in the mesh.

Result: 1 piece, 0 non-manifold edges, 786k triangles, both pins intact, volume 137 cm³. The estimate
went from 181 to 167 g with normal supports. Support space inside the crankcase went from 100 to 56 cm³.
Surface went from 899 to 891 cm². A hollow box this size still needs about 214 cm² of inside wall, so
little more can come from the inside. The previous scan is kept in `output/v5-prev/` for comparison.

### v5 step 10: every part scanned, coloured, assembled (2026-11-21)

Marcelo: the open-top block is OK (Cura 175 g with tree supports). Scan all the parts, and give one .blend
and STLs separated by colour. Colours, by the numbers in `images/v5-parts.png`: black 1 oil cap, 3 rocker
cover, 6 exhaust manifold, 8 alternator pulley, 10 crank pulley, 11 flywheel; red 2 air filter, 7 fan,
12 sump; grey the rest (intake manifold, head, block). They live in `scripts/colours.py`.

- `scripts/run.sh output/v5` scanned the 11 parts left (the block was kept). Every part is 1 piece
  with 0 non-manifold edges. Peak memory was 1.0 to 3.7 GB.
- The air filter was killed at 4 GB. Its lid has a few huge triangles, and sampling them at 0.06 mm made
  tens of millions of points at once. `sample()` now yields blocks of at most 4M points, and the air
  filter peaks at 2.1 GB. `MAX_VOXELS` can be set from the environment, but this didn't need it.
- `fit.py` picked the wrong end of the crank pulley as its front once the block was reshaped. It
  measured the plug (4.48 mm) instead of the pin and opened the hole to 4.78. The front is now the end
  farther from the host's middle. After rescanning the pulley: pin 2.43 mm, hole 2.73 mm. The alternator
  pulley has pin 2.40 mm and hole 2.70 mm. Both share 0.000 mm³ with the block.
- The oil cap had a 0.5 mm³ speck floating inside it, just over the 1% cut. `scan.py` now also drops
  loose pieces under 5 mm³ (`MIN_PIECE`).
- `scripts/assemble.py` (run by `run.sh`) loads each `<part>.blend`, colours the parts and saves
  `output/v5/engine.blend`, with a collection per colour and mm units. It also writes one STL per colour:
  `engine-black.stl`, `engine-red.stl` and `engine-grey.stl`. An STL can't hold a colour. The contact
  sheet is now rendered from `engine.blend`. `scan.blend` is gone.
- `prepare.py` applies the colours too, and `source/engine-parts.blend` was coloured in place with
  `blender -b source/engine-parts.blend -P scripts/colours.py`.

Picture: `images/v5-engine-colours.png`.

Postponed (Marcelo): check every touching pair for overlap, since the scan thickens surfaces, and give the
flywheel and fan clearance to spin.

## Version 6: Marcelo's strip10 source (2026-11-22)

**Source:** Marcelo fixed a few things by hand in `work/strip10.blend`, which is copied to
`source/engine-simplified-v6.blend`. It has 12 mesh pieces and 2.05M triangles, with about a million
non-manifold or open edges between them. These are the same 12 parts as v5's final list, already merged
in Blender. They keep their mesh names: 1 mesh83 oil cap, 2 mesh22.007 air filter, 3 mesh40 rocker
cover, 4 mesh70.007 intake + carburettor, 5 mesh16 cylinder head, 6 mesh0 exhaust manifold, 7 mesh17
fan, 8 mesh120 alternator pulley, 9 mesh120.001 block, 10 mesh25 crank pulley, 11 mesh115 flywheel,
12 mesh18 sump.

v6 reuses the v5 scripts as they are:
```
cd Models/Engine
/Applications/Blender.app/Contents/MacOS/Blender -b source/engine-simplified-v6.blend -P scripts/sheet.py -- images/v6-source-pieces.png 4 z
SRC=source/engine-simplified-v6.blend scripts/run.sh output/v6
```
`images/v6-source-pieces.png` numbers the pieces from the top of the engine down, for choosing merges.

### v6 step 1: names and colours, strip11 (2026-11-22)

Marcelo: name the pieces and save as `work/strip11.blend` with the colours. Red 1 oil cap, 2 air filter,
7 fan, 12 sump. Black 3 rocker cover, 4 intake + carburettor, 6 exhaust. Grey the rest: head, alternator
pulley, block, crank pulley, flywheel. These replace v5's colours in `scripts/colours.py`.
`scripts/archive/v6/name.py` renames objects and meshes to the v5 part names and gives each its colour material.
Marcelo's collections are left alone (`colours.apply(..., collections=False)`).
```
/Applications/Blender.app/Contents/MacOS/Blender -b work/strip10.blend -P scripts/archive/v6/name.py -- work/strip11.blend
cp work/strip11.blend source/engine-simplified-v6.blend
SRC=source/engine-simplified-v6.blend scripts/run.sh output/v6
```
With the v5 names, `run.sh` applies the block reshaping (`shape.py`: open top, plain crankcase, filled
alternator), the pulley fits (`fit.py`) and the colours (`assemble.py`). A first scan with the mesh names
was stopped halfway because the named scan replaces it. Picture: `images/v6-strip11-colours.png`.

### v6 step 2: STLs centred (2026-11-22)

Marcelo: Finder's preview pans the STLs instead of turning them. Each STL kept its position in the
assembled engine, up to 150 mm from the origin, and the preview turns about the origin.
`scripts/stlout.py` exports an STL with the middle of its bounding box at the origin. `scan.py`,
`fit.py` and `assemble.py` use it. The `.blend` files keep the assembled positions, which `fit.py` and
`assemble.py` work from. `scripts/restl.py` re-exports a finished scan's STLs centred from its
`engine.blend`, keeping the colour grouping that scan was made with:
```
/Applications/Blender.app/Contents/MacOS/Blender -b output/v5/engine.blend -P scripts/restl.py
```
Done for `output/v5`: all 15 STLs now have their middle at 0,0,0. Cura places a model on the bed
itself, so this changes nothing there.

### v6 step 3: scan of the named parts, pins missing (2026-11-22)

`SRC=source/engine-simplified-v6.blend scripts/run.sh output/v6` scanned all 12 parts. Each is 1 piece
with 0 non-manifold edges, peaking at 1.1 to 1.7 GB. The block reshaping ran: crankcase inside 252 cm³,
block 154 → 132 cm³, alternator filled at radius 8.7 mm. The STLs were then centred with `restl.py`.

The pulley fits are wrong: they found "pins" of 4.47 and 4.50 mm and opened both holes to about 9.6 mm.
strip10 was built from v5's merged parts (its pulleys match v5's vertex for vertex), but its block no
longer has the two pins. In v5, `prepare.py` added them: the alternator shaft recovered from the original
(`attach_all`), and the crank bolt turned into a pin with a plug (`pin_from_bolt`). Nothing sits on either
pulley axis in front of the block now. Asked Marcelo whether to put them back.

`prepare.py`'s helpers moved to `scripts/archive/v5/parts.py` (with `bake()` and an `O` that follows the open
file), so v6 can use them. Rerunning v5's `prepare.py` gives the same 12 parts, vertex for vertex.

### v6 step 4: holes for metal pins instead of printed pins (2026-11-22)

Marcelo removed the pins on purpose: he'll put metal pins in holes after printing. So v6 has no printed
pins, and `fit.py` must not run. `NO_FIT=1 scripts/run.sh ...` skips it. Block and pulleys were
rescanned without it.

`shape.py` had closed the crank hole: the hole leads into the crankcase, so it counted as inside and was
filled. The pulley axes are now left exactly as scanned, with no fill and no hollowing within 8 mm of each
axis, 15 mm deep. Holes after the scan, which shrinks them by about 1 mm:
- alternator: pulley bore 3.2 mm; block hole 2.9 mm, 6 mm deep;
- crank: pulley bore 4.8 mm; block counterbore 9 mm, then hole 2.7 mm, 12 mm deep.
They are to be drilled to the metal pins' size once Marcelo gives it.

### v6 step 5: print plates (2026-11-22)

Marcelo: put each colour's parts on the bed together, turned to save supports. `scripts/plates.py`
works from `engine.blend`:
```
/Applications/Blender.app/Contents/MacOS/Blender -b output/v6/engine.blend -P scripts/plates.py
```
- Orientation: 26 candidates per part, every face, edge and corner direction of a cube pointing down. Each
  is scored by the volume under faces steeper than 35°, Cura's Creality support angle at 0.28 mm. Rays
  run down to the part or the bed, sampled at up to 30k overhang faces. The least support wins, and within
  5% of it the lower print wins.
- Layout: biggest first, the lowest-left free spot on a 1 mm grid, either way round, 6 mm apart, inside
  8 mm margins of the 220 x 220 mm bed. Whatever doesn't fit goes on another plate. (Shelf packing left
  the crank pulley off the grey plate.)
- Output: `output/v6/plate-black.stl` (rocker cover, intake, exhaust), `plate-red.stl` (sump, fan, air
  filter, oil cap), `plate-grey.stl` (block, head, flywheel, both pulleys). Also `plates.blend`, with the
  three beds side by side. Picture: `images/v6-plates.png`.

Chosen (support space in cm³, best and worst way): block upright 154 (799), head upright 22 (253), sump
upright 97 (281), rocker cover tilted 45° 34 (203), intake on its side 26 (83), exhaust tilted 45° 14
(47), air filter lid down 10 (47). The fan, flywheel, both pulleys and the oil cap lie flat, each 4 or less.

## Version 7: Marcelo's new strip11 (2026-12-02)

Marcelo re-saved `work/strip11.blend` with a better-quality head (`cylinder_head.001`, 56k triangles)
and the middle cleaned out. It was copied to `source/engine-simplified-v7.blend`, with the head renamed
to `cylinder_head`; strip11 itself is unchanged. Then:
```
NO_FIT=1 SRC=source/engine-simplified-v7.blend scripts/run.sh output/v7
/Applications/Blender.app/Contents/MacOS/Blender -b output/v7/engine.blend -P scripts/plates.py
```
All 12 parts are 1 piece with 0 non-manifold edges, peaking at 1.0 to 1.9 GB. The plates come out the
same as v6: black (rocker cover, intake, exhaust), red (sump, fan, air filter, oil cap), grey (block,
head, flywheel, both pulleys). The pin holes are still as scanned, waiting for the metal pin size.

### v7: part .blend files open properly (2026-12-02)

Marcelo: the exported .blend files don't open. The per-part files (`block.blend` etc.) were written with
`bpy.data.libraries.write`, which stores the object as data only, so Blender opened an empty scene.
`scripts/partblends.py` resaves each as a normal file, with the part in the scene, in its colour and in
mm. `run.sh` runs it last. Done for `output/v7` and `output/v6`. `engine.blend` and `plates.blend` were
already fine.
Then (same day) Marcelo: the parts swing around when orbited in Blender. `partblends.py` now also centres
each part on the origin and keeps its place in the engine in the object property `assembled_at`.
`scripts/blendio.py` `load_part()` puts it back, and `fit.py` and `assemble.py` load parts through it.
Checked: re-assembling v7 puts the block in exactly the same place as before.

### Output folders (2026-12-02)

Marcelo: save into folders, everything centred. `run.sh <out>` now writes:
- `<out>/parts/`: each part's `.stl` and `.blend`, centred on the origin (scan, fit and `partblends.py` work here);
- `<out>/main/`: `engine.blend` with every part assembled, the engine centred on the origin;
  `engine.stl` (the same, one STL); `engine-<colour>.stl`; `contact-sheet.png` (`assemble.py`, `sheet.py`);
- `<out>/plates/`: `plate-<colour>.stl` and `plate-<colour>.blend` (`plates.py`, now run by `run.sh`). Each
  part is turned for the least support and packed on the bed, and the group is centred on the bed. The
  bed's centre is the origin, so the parts sit on z = 0.
`restl.py` is gone (never committed); every STL is now written centred in the first place. v7 was
re-exported this way without rescanning: the part files were moved into `parts/`, and `run.sh` skips
parts whose STL is already there.
Then: every saved .blend opens looking at the whole of its objects. `blendio.frame_view()` sets each 3D
view's centre to their middle and backs off to 2.8x their radius, with clipping to match. `partblends.py`,
`assemble.py` and `plates.py` call it before saving. v7 was re-exported.

### v7: slits in the block walls (2026-12-02)

Marcelo saw holes in the block's side walls that the source doesn't have. A plain scan
(`NO_SHAPE=1`, new switch in `scan.py`) has none, so it was `shape.py`. The 2 mm wall was only measured
across each horizontal slice, so where air sat right above or below a wall (under the top rail, over the
lower ledge) the hollowing cut straight through it. The wall is now also kept 2 mm up and down. The
crankcase's open top (its outline from the head line up) and its bottom opening count as solid for this,
so the top and bottom still open. Result: no slits, open top and bottom, block 139 cm³ (was 132). v7's
block was replaced and `main/` and `plates/` rebuilt.

## Full v7 rerun (2026-12-02)

- Reran everything from scratch: `SRC=source/engine-simplified-v7.blend NO_FIT=1 scripts/run.sh output/v7`.
- Bug found: `run.sh` used `P` for both the parts folder and the Blender process ID, so after the first part every
  part was saved into a folder named after a process ID. Fixed (the process ID is now `PID`), parts moved back,
  main and plates rebuilt. All 12 parts, 3 plates.
- Triangles inside the block (Marcelo's screenshot): not in the source or the plain scan, only in the shaped block.
  Cause: the reconnect step in `shape.py` puts back everything removed within REACH (6 mm) of tiny loose bits
  (0.1 cm3), which comes back as 6 mm pyramids (4.8 cm3).
- Fix (Marcelo: "all loose bits should be ignored", and warn loudly when a big one goes, since that means the
  source needs fixing): `shape.py` now drops every loose piece and never reconnects. A piece of 0.5 cm3 or more
  (`WARN_LOOSE`) is logged as `WARNING loose piece dropped: <cm3> at x.. y.. z.. mm`. `run.sh` prints those
  under the part, collects them in `<out>/warnings.txt`, and repeats them in a `!!!!!!!! WARNINGS` banner after
  the scans. v7 block: 0.21 cm3 of small bits dropped, no warnings, 139.0 cm3. Triangles gone (rendered).

## Print structure preview (2026-12-02)

Marcelo wanted to see in Blender how much filament goes into supports, to make design decisions that use
less. Blender can't slice, but Cura's slicer runs from the command line (we used it before, see
`Printer/Ender/klipper-ender3-guide.md`, _Slicing without the Cura app_).

- New `scripts/structure.py`, run by `run.sh ... include_structure=true`. It slices each plate with
  CuraEngine and reads the support and skirt lines back from the G-code (Cura labels them `;TYPE:SUPPORT`,
  `;TYPE:SKIRT`). It saves `plates/plate-<colour>-structure-<support>.blend` with `support <g> g` (orange) and
  `skirt <g> g` (blue), plus `structure-<support>.txt` and the G-code.
- Marcelo: keep the plates as they are for printing; the preview is a separate file. Support type is
  configurable (`support=normal|tree|none`). Tree was hard to remove last time, so the default is normal.
- `run.sh` now takes `key=value` options anywhere on its line.
- Everything about running the scripts is now in `scripts/README.md` (Marcelo: document what we do and
  what the scripts do, so it is easy to find later). `CLAUDE.md` points there.
- v7, normal supports, everywhere, 0.28 mm:

| Plate | Parts | Support | Skirt | Total | Support share | Time |
| --- | --- | --- | --- | --- | --- | --- |
| black | 70.6 g | 31.5 g | 0.9 g | 103.0 g | 31% | 7.9 h |
| grey | 209.7 g | 124.7 g | 1.4 g | 335.9 g | 37% | 24.5 h |
| red | 60.7 g | 40.3 g | 0.8 g | 101.7 g | 40% | 7.0 h |

- v7, tree supports (same settings otherwise):

| Plate | Parts | Support | Skirt | Total | Support share | Time |
| --- | --- | --- | --- | --- | --- | --- |
| black | 70.6 g | 26.4 g | 0.9 g | 97.9 g | 27% | 9.0 h |
| grey | 209.7 g | 126.6 g | 1.9 g | 338.1 g | 37% | 27.3 h |
| red | 60.7 g | 29.3 g | 0.9 g | 91.0 g | 32% | 8.4 h |

- Tree saves only 11 g over the three plates (258 g of support with normal, 247 g with tree), and nothing
  on the grey plate. It is also slower. Preview files are named by support type, so both can be compared.
- Most of the grey plate's support stands around the block's outside, under the side bosses and ribs
  (rendered from the front-left).

## Manifold air channels (2026-12-02)

Marcelo: the manifolds must be hollow so air (and later smoke) flows, and supports must not block them.

- Checked the v7 exhaust manifold scan with 12 cross-sections: most pipe sections are solid. The scanner
  counts space it can't see from outside as solid, and inside a bent pipe it can't see far. Only small
  pockets are left (10–143 mm² per slice).
- Options were: (a) the script cuts a teardrop channel that needs no support, (b) split the manifold and
  glue, (c) supports from the bed only, (d) a Cura support blocker inside the channel.
- Cura's support angle on the Ender 3 Pro profile is 35° from vertical (`atan(line width / 2 / layer height)`
  in `creality_base.def.json`: 0.4 / 2 / 0.28).
- Decisions (Marcelo): both manifolds (intake and exhaust); channel 5 mm. **Review the channel size if the
  model is scaled down later.**
- `images/v7-manifold-channel.png`: what (a) looks like in cross-section. Marcelo chose (a).
- Found: the source manifolds already have real pipe insides. A flood fill from outside through the part's
  own surface reaches them (exhaust 3.5 cm3: all 4 pipes, collector and outlet; intake 7.2 cm3: runners,
  plenum, carburettor body). The scan filled them only because it can't see round bends. So the channels
  follow the real pipes, about 6 mm inside, instead of a drawn 5 mm path.
- Done in `shape.py` (`manifold`): flood to find the inside, walls grown inward 0.4 mm, pointed roofs (30°
  from vertical) in a grid turned to the print direction, closed-off pockets kept solid. v7: exhaust
  channel 2.3 cm3 (part 12.1 cm3), intake 3.3 cm3 (part 28.9 cm3).
- `plates.py` now always prints parts in `shape.PRINT_DOWN` that way up (the manifolds: plates.py's own
  v7 choices), so the pointed roofs end up on top.
- Bugs on the way: (1) trimming roofs slice by slice from the top removed every closed roof, because a
  closed pipe has nothing open above it. Fixed by letting a roof start on each slice's middle line (ridge).
  (2) A 2 mm flat strip left for bridging still got support, so it went.
- Support left inside, measured on the sliced black plate: exhaust 0 g, intake 0.01 g (about 4 cm of
  line) with a strict check, at most 0.07 g and 0.13 g with a loose one. A first count said much more,
  but it included support in the gaps between pipes. Marcelo: a wire can clear that, so no support blocker
  for now. If a printed pipe turns out blocked, the channel can be saved as a Cura support blocker
  (anti-overhang mesh) and used when slicing.
- Black plate with channels, normal supports: parts 68.3 g, support 34.1 g, 8.1 h.

### v7: Marcelo's re-saved strip11, intake cut (2026-12-02)

Marcelo cut the intake manifold in `work/strip11.blend` with a Boolean (cylinder) and re-saved it. The
modifier is applied; the cutter `Cylinder` was still in the file. `source/engine-simplified-v7.blend` was
remade from it: `Cylinder` deleted, `cylinder_head.001` renamed to `cylinder_head`. The old source is kept
as `work/engine-simplified-v7-before-2026-12-02.blend`. Then `output/v7` was emptied and everything rerun:
```
SRC=source/engine-simplified-v7.blend NO_FIT=1 scripts/run.sh output/v7 include_structure=true support=normal
SUPPORT=tree /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/structure.py -- output/v7
```
All 12 parts are 1 piece with 0 non-manifold edges, and there are no warnings. The black plate parts went
from 68.3 to 68.9 g, with support (normal) going from 34.1 to 33.2 g. The red plate support went from 40.3
to 37.7 g. The grey plate is unchanged.
`run.sh` printed "log.txt: No such file" on a fresh output folder (harmless); it now creates the log first.

### strip12: 15 cm and a DC motor (2026-12-02)

Marcelo: copy strip11 to `work/strip12.blend`, show it in cm, and scale it so the longest side is 15 cm (the
printed size). Done: units Metric / Centimeters, everything scaled by 0.2255 and the scale applied, so it
is now 14.75 x 13.18 x 15.0 cm. Then Marcelo added a `130 DC motor` (35 x 16 x 20 mm) inside the block,
with its shaft parallel to the crank and pointing to the front.

Measured in strip12: the crank pulley and flywheel share one axis, so one rod can carry both. The motor
shaft is 18.3 mm from that axis. Gear drive ideas are drawn to scale in `images/strip12-gear-drive-ideas.png`:
one pair (e.g. 12 + 60 teeth, module 0.5, 5:1), two pairs on a middle pin (9:1), or a worm. Waiting for
the sizes of Marcelo's nylon gears (teeth, outside diameter, bore, thickness) and the motor shaft diameter.
Decision (Marcelo): two pairs on a middle pin. Design it once the gear sizes are measured.

### strip12: gear drive parts (2026-12-02)

Marcelo: design the gear drive as a file to import into strip12. `scripts/archive/strip12-17/gear_drive.py` makes it from
strip12's own positions: a 3 mm rod on the crank axis from the pulley to the flywheel, a 2 mm middle pin,
and four gears (motor 10T -> middle 30T in one plane, middle 10T -> crank 30T in the plane in front, 9:1).
The gears are placeholders at module 0.5, 3 mm thick: the middle pin then sits 10 mm from both shafts.
Output: `work/gear-drive.blend` (collection `gear_drive`) and `work/gear-drive.obj`, already in place.
Picture: `images/strip12-gear-drive.png`. Still to come once the gears are measured: their real sizes, and
something in the block to hold the middle pin.

### strip13: gears placed (2026-12-02)

Marcelo imported the gear drive into strip12 as the collection `Gears` (with the motor) and asked for them
to be put where the motor drives the crank, in a copy. He had moved the motor up to 6 mm above the crank
axis, where the rod would go through it. A one-off check went
round the crank at 16 and 19.5 mm: below it the motor cuts into the sump, and only straight above (75-105
degrees) is it clear of the block. So the motor stays at his x and y, 18.3 mm above the crank axis
(y 101.7, z -44.3 mm), shaft tip x 955.9 pointing to the front. Gear centres check out at 10.0 mm apart
for both pairs, as module 0.5 10T + 30T needs. Only clash: the rod through the block walls (they need
holes). Saved `work/strip13.blend`; strip12 untouched. Picture: `images/strip13-gears-placed.png`.
Marcelo's own `Axel` cylinder is still there, on the same axis as `crank_rod_3_mm`.

### strip13: engine down to 10 cm (2026-12-02)

Marcelo: delete `Axel`, scale the engine (collection `Collection`) from 15 to 10 cm, keep the motor and
gears their real size, save as strip13. The engine was scaled by 0.667 about its middle and the scale
applied: 98.4 x 87.9 x 100 mm. The strip13 before this is `work/strip13-before-10cm.blend`.
The motor then fits only straight above the crank, tip at x 925-945 mm (checked round the crank at 15
degree steps). With the gears, only 19.8 mm from the crank axis is clear: nearer, the middle 30T cuts into
the block. `place_gears.py` now takes the motor as distance and angle from the crank (MOTOR_DIST 19.8,
MOTOR_ANGLE 90, MOTOR_TIP_X 935, PIN_SIDE 0) and was rerun on strip13. Only clash: the rod through the
block walls. With module 0.5 10T + 30T pairs, 20 mm is the most the two pairs reach, so this has no
margin: the real gear sizes decide whether it still fits.
The crank rod is now cut to the engine's length too (100 mm, from 4 mm before the pulley to 4 mm past the flywheel); it was still 146 mm. Picture: `images/strip13-gears-placed.png`.

### strip14: 8 holes in the head (2026-12-03)

Marcelo made `cylinder_head` and `hole1`..`hole8` (cylinders, 4.7 mm across, 18.5 mm long) in strip13 and
asked for the holes cut with a Boolean difference, saved as strip14.
- The head has 3,930 open edges and sheets inside it, so a Boolean on the whole head failed: Exact left
  holes 1, 3, 4 and 5 blocked by a sheet, Float blocked 6 of 8, Manifold returned nothing, and Exact with
  hole tolerant + self intersection went over 4 GB and was killed.
- A 0.15 mm voxel remesh first made it watertight and all 8 cut, but the remesh lost the thin walls (the
  head came out as a lattice with gaps). Thrown away.
- What worked, `scripts/archive/strip12-17/cut_holes.py`: cut each hole from a small patch of the head (every face whose
  box reaches within 2 mm of the hole, so big faces crossing it are included), with all 8 holes as the
  cutter (cutting one hole alone could refill a neighbour sharing a big face), Exact hole tolerant, then
  Float, then plain Exact, weld the patch back, and retry holes still blocked. Hole 7 needed the retry.
- Check: 12 rays along each hole, inside its radius, hit nothing, for all 8. Faces 49,167 -> 48,881. The
  hole objects are kept, hidden. Picture: `images/strip14-head-holes.png`.

## Version 8: strip14 at 10 cm (2026-12-03)

Marcelo: regenerate the STLs as v8 from strip14. `source/engine-simplified-v8.blend` is strip14 without the
`Gears` collection (motor, 4 gears, rod, pin: bought, not printed) and the `Cylinder` cutter. `scan.py`
stretched every source to 150 mm fan to flywheel (`LENGTH`); it now takes `MM_PER_UNIT=1000` to keep the
source's own size, since strip14 is already at print size.
```
MM_PER_UNIT=1000 SRC=source/engine-simplified-v8.blend NO_FIT=1 scripts/run.sh output/v8 include_structure=true support=normal
SUPPORT=tree /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/structure.py -- output/v8
```
All 12 parts are 1 piece with 0 non-manifold edges, no warnings, peaks 0.8 to 2.1 GB. Engine 98.9 x 88.4 x
100.4 mm. Plates (parts / support normal / support tree): black 22.0 / 12.8 / 11.4 g, grey 74.3 / 47.8 /
47.3 g, red 18.4 / 12.7 / 11.1 g; about 3, 10 and 2-4 h.
The manifold channels shrank with the scale: intake channel 4.1 -> 1.0 cm3, exhaust 2.3 -> 0.6 cm3, so
roughly 3.5 mm across instead of 5-6 mm (`CH_WALL_ADD` is still 0.4 mm). Not reviewed further yet.
Not in v8 yet: holes in the block walls for the crank rod, and room in the block for the motor and gears.

### v8: how wide the manifold channels are (2026-12-03)

Marcelo: air flow matters, how big is the cavity? `shape.py` now logs each manifold's channel bore: the
widest round hole that fits in it, found by peeling the channel one voxel at a time. Measured by rescanning:
| | v7 (150 mm) | v8 (10 cm) |
|---|---|---|
| intake | 7.9 mm | 4.9 mm |
| exhaust | 5.7 mm | 3.5 mm |
The pointed roofs make each channel taller than this where it is horizontal. `CH_WALL_ADD` (0.4 mm, each
side) takes 0.8 mm off every bore. An OpenVDB closing on the finished STLs was tried first and gave wrong
numbers (v7 intake 3.3 mm): a 2 mm closing can't fill a 5 mm pipe.
Decision (Marcelo, 2026-12-03): leave the channels as they are for now (no hollowing to a set wall thickness).

### v8: Marcelo's head changes (2026-12-03)

Marcelo updated `cylinder_head` in strip14 (49k -> 50k faces). Nothing else changed. The v8 source was
remade from strip14 without the `Gears` and `Unused` collections and `Cylinder`; only the head was
rescanned (1 piece, 0 non-manifold edges), then the engine, plates and both support previews were rebuilt.
Grey plate: parts 74.3 -> 78.4 g, support (normal) 47.8 -> 47.4 g. The other plates are unchanged.

### strip15: gearbox walls, design drawing (2026-12-03)

Marcelo: walls to hold the gears and the motor. One in front of the gears, part of the block; one behind
them, removable, carrying the motor holder. Draw it first. In strip14 the gears sit at x 923.1-929.6 mm
(crank 30T + middle 10T in front, middle 30T + motor 10T behind), the motor body from x 934 to 961, and
the block's own front plate ends at x 916.8. The inside of the block was measured at both wall places
(rays left and right from the rod axis, every 0.25 mm up). Drawing: `images/strip15-gearbox-walls.png`.
- Wall A: x 920-922.5, fills the inside of the block, joined to it; rod hole 3.4, pin hole 2.0 (tight),
  two posts (3.5 mm, M2 screw holes) reaching back to wall B at y 82.5 and 105, z -48.
- Wall B: x 930.2-932.7, the block's inside at that place less 0.3 mm all round; rod 3.4, pin 2.0, motor
  boss 6.6, two M2 screw holes, and a sleeve for the motor (1.2 mm wall) behind it.
- Assembly from below with the sump off: the block only widens downwards, so B and the motor slide up
  into place together; two M2 screws into A's posts hold B and set the gear gap (0.6 mm each side).
Waiting for Marcelo's OK on the drawing before building strip15.

### strip15: motor box instead of a removable wall (2026-12-03)

Marcelo: the motor, its 10T and the middle 30T/10T go in their own box, assembled outside and pushed into
the block, where the middle 10T meets the crank 30T on the rod. Checked the way in: from below the rod
and crank gear are in the way; from the top (head off) the block is open 19.7 mm wide (y 83.4-103.1) from
x 928 to 964, but block ribs at x 918-926 cover the front gear layer from above. So the crank 30T moves
5 mm back (x 928-931) and the whole box sits in the open zone: front plate x 926-927.5, gear layers
928-931 and 931.5-934.5, back plate 935-936.5, motor 939-966 in a sleeve, box 18.4 mm wide. It drops in
from the top onto two ledges on the block walls (x 940-962), which set the gear mesh; the head holds it
down. Drawing: `images/strip15-motor-box.png`. Waiting for Marcelo's OK.

### strip15: first build, and the deck in the way (2026-12-03)

`scripts/archive/strip12-17/motor_box.py` builds strip15 from strip14: gears moved to x 928-931 / 931.5-934.5, motor tip at
931, pin 926-937; the box (front plate, bar, back plate with pin and 6.6 mm boss holes, top and bottom
plates with lips, pads under the head) and two wedge ledges per side joined to the block (x 943-953.5 and
957.5-964, flat top at z -43.7, 45 degrees underneath). Found and fixed on the way: a block shelf at x
924-925.9 (front plate moved to 926), and the block only 84.6-102.0 wide near the top, so the box has no
side walls.
In place the box touches only the ledges. Lifted out, it hits the top deck: the head-bolt holes along the
slot have bosses reaching in to y 85.2 and 101.1, and the motor itself is 85.4-101.4. So the motor can't
pass the deck by 0.3 mm on one side. Picture: `images/strip15-deck-clash.png`. Asked Marcelo.
Marcelo: shave the bosses. `motor_box.py` now cuts the deck (z -23 to -17) to the box's width + 0.1 mm over
its length, as a patch welded back like `cut_holes.py`. Then the middle 30T still caught near the top: with
the pin 1.4 mm to the side it stuck out 1 mm past the box. The motor now sits exactly 20 mm above the rod
(10 + 10, MODULE 0.5), so the pin is in line and the 30T is no wider than the motor (motor up 0.2 mm, to
z -32.4). Checks: in place the box touches only the ledges; the box, motor, both middle gears, the motor
10T and the pin all lift straight out without touching the block. Picture: `images/strip15-motor-box-3d.png`.
Marcelo: catches back and front, and the box must click onto the block so it doesn't move back and forth.
- Front: the motor's face already sits against the back plate. Back: a catch on the top and bottom plates
  just behind the motor body (it ends at x 964.1; the last 2 mm is its rear boss), a ramp the motor rides
  over going in and a square face that stops it coming back out. First placed at 966.1 behind the boss by
  mistake: the body was measured and the catch moved to 964.25.
- Box to block: a key (2 x 0.7 mm) under the sleeve over each of the 4 ledges drops into a notch in the
  ledge, 0.05 mm gap each side. The ledges now reach in to y 88.5 and 98.3 to make room. Checked: slid
  0.2 mm either way, the keys hit the ledges; lifted, they come out clear; the head keeps them down.
Pictures: `images/strip15-motor-box-3d.png`, `images/strip15-motor-catch.png`.

### strip15: screwed down instead (2026-12-03, drawing)

Marcelo: the box won't stay in; screw it. A flat 2 mm floor across the block for the box to sit on
(instead of the 4 ledges), two block panels near the front leaving room for the front of the box, and two
box panels screwed to them; screwing from below (sump off) is simpler; 4 screws then. Drawing with sizes:
`images/strip15-screw-panels.png`. The box can't have anything wider than itself (the top opening is 17.0,
the box 16.8), so the block panels reach in under box panels inside the box's width.
- Floor: x 939.5-961.5, wall to wall (26.5), z -45.5 to -43.5; the sleeve sits on it.
- Block panels: x 935-939.5 and 961.5-966, from the walls to y 88.5 and 98.3 (9.8 gap), z -46.9 to -44.9.
- Box panels: same x, y 85.0-88.5 and 98.3-101.8, z -44.9 to -43.5.
- 4 x M2 x 4 mm from below at x 937.25 / 963.75, y 86.75 / 100.05: 2.4 mm holes in the block, 1.6 mm pilot
  holes in the box (1.4 mm panel + 1 mm sleeve floor). The ledges and keys go. Waiting for Marcelo's check.
Built (Marcelo: yes). `motor_box.py`: the keys and ledges are gone; the floor (x 939.6-961.4, 0.1 mm short
of the panels at each end so the box panels don't rub on it going in) and the 4 block panels follow the
block's inside wall along x, 0.6 mm into it; 2.4 mm holes in the block panels, 1.6 mm pilots in the box
stopping 0.1 mm under the motor. Checks: in place the box touches only the floor and panels; the box and
everything in it lifts straight out; straight up each screw line, the first thing hit is the top of its
pilot hole (z -42.6), so all 4 line up. Picture from below: `images/strip15-screws-from-below.png`.
Marcelo: the box's front plate should go lower and cover the crank 30T, so that gear can't move forward.
The front plate now has two legs down to z -58 (the gear goes to -60.4, the rod is at -52.4), either side
of a 3.5 mm slot open at the bottom, so it slides down over the rod as the box goes in. 0.4 mm between the
plate and the gear. Checks: the plate touches nothing in the block, the box still lifts straight out, and
the screw holes still line up.
Marcelo: not so long, down to the axle at most. The front plate now stops 0.3 mm above the rod (z -50.6),
one piece 12 mm wide (y 88-100), no slot; it covers the top of the crank 30T. Checks as before all pass.

### strip16: smoke generator, concept (2026-12-03)

Marcelo: copy strip15 to strip16; on the cylinder head, a copy of the motor with a small fan to blow air out
of the exhaust manifold; glycerine dropped in through the oil cap; an e-cig heating element to make smoke.
`work/strip16.blend` is a plain copy of strip15. Sections of strip16 show the head and rocker cover are one
hollow chamber (x 914-988, y 82-104, z -19 to 13), the oil cap on top at x 950.5-962.6, and the exhaust
manifold (now named `exhaust_manifold.001`) on 4 ports at x 934.5, 950.5, 966.4, 982.3, z -14.7, about 4 mm.
Concept drawing: `images/strip16-smoke-concept.png`. Air in at the front of the head; fan on the motor
pushes it through the chamber; the only way out is an e-cig coil head standing in a glycerine tank under
the oil cap (fill through the cap); the vapour goes over and down a duct beside the tank to a smoke box on
the exhaust side wall, through holes into ports 3 and 4 (ports 1 and 2 stay closed), out of the exhaust.
Heat: the coil runs about 200 C, PLA softens at 60 C, so the coil keeps its metal case and the tank and
smoke box want PETG or ABS. Waiting for Marcelo's OK and the e-cig coil and fan sizes.
Marcelo, better idea: no second motor. Tap the existing motor through gears (same ratio or faster, a
turbo), suck air from the intake manifold and blow the smoke out of the exhaust manifold, through a
housing that joins the two like a wind tunnel; design the housing and the fan.
The intake ports (4, oval, about 4.7 x 2.5) are on the head's y 78-80 side at x 931.8, 947.4, 963.4, 979.5,
z -13; the exhaust ports on the y 104-106 side at x 935-982, z -15. Concept: `images/strip16-turbo-concept.png`.
A cross-flow fan (a drum about 11 mm across and 48 mm long, like an air conditioner's) along the head on a
shaft at z -5.4, y 93.4; a housing inside the head, x 930-986: inlet duct from the intake ports, a scroll
round the fan, an outlet over the coil to the exhaust ports; glycerine tank above under the oil cap with a
wick to the coil. Drive in the gear layer x 931.5-934.5: motor 10T (z -32.4) -> idler A 22T (z -24.4, on the
motor box) -> idler B 22T (z -13.4, on the housing) -> fan 10T (z -5.4): 1:1, motor speed; an 8T fan gear
would give 1.25:1. Idler A goes up through a slot in the head floor. Idlers A and B mesh across the motor
box and the head, so that joint needs play. Waiting for Marcelo.
Marcelo: yes cross-flow; 1:1 for now, may need faster later; gears across the joint; coil sizes later, assume
for now. Built with `scripts/archive/strip12-17/turbo.py` (strip15 -> strip16, collection `Turbo`):
- Drive: idler A 22T (z -24.4) on a 2 mm pin in the motor box, idler B 22T (z -13.4) on a 2 mm pin pressed
  into the housing's front wall, fan 10T (z -5.4) on a 2 mm steel fan shaft running in both housing end walls.
  The motor box's bar over the gears (z -28.3..-26.3) was in idler A's way: removed; the front plate now goes
  up to z -21.3 to hold idler A's pin. Slot in the head floor x 931-935, y 86.9-99.9 for the idlers.
- Housing: x 935-985.8, sits on the head floor (z -17.8) 0.3 mm off the leaning side walls, back wall 0.3 mm
  off the chamber's back; top at z 1.8. Inside: the fan cavity (r 6), an inlet duct open to the intake side
  and an outlet duct open to the exhaust side (z -16.6..-7), a 4.8 mm wall under the fan between them so the
  air has to go through the drum. Back top corners notched round the head-bolt bosses.
- Fan: drum 11 mm across, 45.5 mm long, 12 blades 0.8 mm thick leaning forward, 2 end + 3 middle discs.
- Tank: x 946-967, y 84-102, z 1.8-5.6 (the rocker cover's roof is only z 6.1-8.5), open on top under the
  oil cap. Wick hole (2.2 mm) from the tank down to the coil.
- Coil (assumed, not measured): bare coil 3.5 x 6 mm along x in the outlet duct at x 956, y 100.6, z -9;
  two 1.2 mm wire holes through the housing floor. Wires not routed further yet.
Checks: no clashes; the box with idler A still lifts straight out. Picture: `images/strip16-turbo-3d.png`.
Marcelo: delete the stray head triangle (x 977.2, y 75-93.5, z -13, left by the strip14 hole cut): done in
turbo.py. Block port 1: intake and exhaust port 1 sat in front of the housing, by the gears, bypassing the
fan. Two 1.2 mm plates on the housing, x 928.6-935.5, z -17.8 to -8, along each wall (0.3 mm off it, clear of
the idlers) close them; rays from the gear area into all of port 1 hit the plates first. No clashes.
Marcelo: a gap between the motor box and the air tunnel; make it slot in. The gap (3.1 mm) was the head floor
plus 1 mm under it. Marcelo: no floor at all (not just over the box). turbo.py now cuts the whole head floor
out between the inside walls (x 915.9-986.1, y 85.3-101.45; the strips under the walls stay as the rim the
head sits on) and deletes the lid the cut leaves. The housing has a foot over the box (x 935-966) down to the
box top (z -21.3) with pockets for the box's two pads (0.1 mm round them), so it can't slide and idlers A and
B are held by parts that touch. Behind the box (x 966-986) the housing's bottom stays at z -17.8, unsupported.
Coil wire holes moved behind the box (x 968 and 970) so the wires don't hit the box. Also deletes the `Unused`
collection and its objects (deleting the collection in Blender had left Cube and Cylinder.001 behind).
Checks: no clashes; box + idler A still lift straight out. Saved Marcelo's file first as
`work/strip16-before-floor.blend` (it matched the old build apart from the two objects).
Marcelo: how do we make sure the air goes one way? The housing was symmetric (mirror-image ducts, a flat wall
centred under the fan), which mostly stirs the air. Marcelo: motor direction is up to me; the air must go
intake -> exhaust. Rebuilt as a proper cross-flow fan housing (turbo.py, SCROLL/TONGUE constants):
- The fan turns so its top moves from the intake side to the exhaust side (seen from the pulley end the fan
  turns anticlockwise; through the 3 meshes the motor and crank turn clockwise, like a real engine).
- Scroll over the top: 0.6 mm off the drum at the inlet edge (165 deg), 1.0 at the top, opening to 3.0 mm
  where it meets the outlet (-10 deg); the blades carry the air along it to the outlet.
- Tongue under the drum at -75 deg, 0.6 mm off it, faces sloping to the floor at y 91 and 97.5: the air
  can't come back round to the inlet.
- Blades now lean forward in that direction (tips 0.45 rad ahead of the roots; they leaned the other way).
- Inlet opening up to z -6.0, outlet up to the scroll's end (z -6.9); housing top now z 2.4.
- Tank moved up onto the housing (z 2.4-6.2), narrowed to y 85-101 for the rocker cover, with a notch at
  x 958.6-960.1 for a rib inside the rocker cover.
If the smoke comes out of the intake, the motor is turning the wrong way: swap its two wires.
Checks: no clashes. Pictures: `images/strip16-airflow.png` (cut across, with the air path),
`images/strip16-turbo-3d.png`. Previous file kept as `work/strip16-before-scroll.blend`.

### strip16: Marcelo's measurements (2026-12-03)

From [images/measure-guide.png](images/measure-guide.png).

- Motor: body 25 long, 15 wide, 20 high. Shaft 2 mm, sticks out 9. Front boss 6 across, 2 high. Rear boss 9.8 across, 2 high, terminals flush. No mounting holes, so the box has to clamp it.
- Gears, 6 of them, numbered from the bottom of his pile:

  | Gear | Teeth | Outside | Thick | Bore | Hub |
  | ---- | ----- | ------- | ----- | ---- | --- |
  | 1 | 38 | 19.8 | 1.56 | 1.8 | 4.7 |
  | 2 | 38 + 8T joined on | 19.8 | 1.52 | 2.0 | 4.9 (the 8T) |
  | 3 | 8, on the motor | 5.0 | 5.0 | 2.0 | none |
  | 4 | 32 | 16.8 | 1.52 | 1.8 | 4.6 |
  | 5 | 34 | 17.8 | 1.5 | 1.7 | 4.8 |
  | 6 | 11 | 6.7 | 5.9 | 1.5 | none |

  Teeth counted from his photos, one per gear. Every outside fits module 0.5: (teeth + 2) x 0.5. Gear 6's
  thickness and bore were swapped in his list (confirmed).

- Shafts and pins: none yet, to buy. Bores are 1.7-2.0, so 2 mm rod for everything (the crank rod drops from 3 to 2).
- E-cig coil: 4.5 across, 15 long (the placeholder was 3.5 x 6). Runs on its own battery.
- Printer: Ender 3 Pro, 0.4 mm nozzle, 0.2 mm layers, PLA.
- Not needed yet: wick, leads, screw lengths.

### strip16: do Marcelo's gears fit? (2026-12-03)

All six are module 0.5, so they mesh with each other. But the room is too small for the big ones:
[images/strip16-gear-room.png](images/strip16-gear-room.png) is the engine cut across at x 929.5, 933 and 936
(the gear planes). Inside the motor box the gears get 16.8 mm (y 85-101.8); the upper block walls are about
18.5 mm apart, 22 mm at the bosses near z -40. Gears 1 and 2 (38T, 19.8), 5 (34T, 17.8) and 4 (32T, 16.8)
don't fit. Gear 3 (motor 8T) and gear 6 (11T) do. The current design's biggest gear is 30T (16 mm).

Drawing for Marcelo: [images/strip16-gear-fit.png](images/strip16-gear-fit.png), the block cut at x 933 with his
gears (left) and the current design (right). His crank pair needs gear 2 beside the line, where it cuts the
block's bosses; his fan idlers cut the block and head walls.

### strip16: housing screwed to the motor box (2026-12-03)

Marcelo: screw the air tunnel to the motor box from below. The box's top plate gets a tab out the back
(x 964-980, y 86-100.4, z -23.3 to -21.3) and the housing's foot comes down onto it over the same area, so the
back 14 mm of the housing is now supported too. Two M2 x 6 screws at x 975, y 89 and 97.8: 2.2 holes in the
tab, 1.6 pilots 4 mm up into the housing. The rear foot is narrower than the box because the block's deck lips
sit at y 85.6 and 100.8 (the first try cut into them). Coil wire holes moved to y 99.3 and go on through the
foot and tab. No clashes; box + idler A still lift out. Old file kept as work/strip16-before-screws.blend.

### strip16: taller tank, up into the oil neck (2026-12-03)

Marcelo: the tank taller, a few mm short of the oil cap's neck, under the oil hole. The rocker cover's roof is
only z ~7 over the housing (top 2.4), so the tank body stays z 2.4-6.2 but now has a closed top (0.8 mm) and a
round chimney (8.4 across, 1 mm walls, centre x 956.2 y 89) rising into the neck to z 9.6, just under the cap's
plug (z 10.1). Fill it through the oil cap. A square chimney cut into the neck: the neck is round inside, about
9.8 across. No clashes. Picture: [images/strip16-tank.png](images/strip16-tank.png).

### strip16: Marcelo's real gears, fan 7 mm lower (2026-12-03)

Marcelo: lower the fan so his gears drive it, and buy 30T+10T gears for the crank. All module 0.5, y 93.4:
- crank: motor 8T (his gear 3) -> bought 30T+10T on the middle pin (z -41.9, was -42.4) -> its 10T -> his gear 4,
  32T, on the crank rod. 9.5 + 10.5 = 20 mm, straight down. 12:1. Crank rod now 2 mm (gear 4's bore 1.8).
- fan: motor 8T -> a second bought 30T+10T as idler (z -22.9, pin in the motor box front plate) -> his gear 6,
  11T, on a 1.5 mm fan shaft (its bore). Fan at z -12.65 (was -5.4), 0.73 x motor speed.
- One idler means the fan turns with the motor, so the motor and crank now turn anticlockwise from the pulley.
- Fan lower lines it up with the ports (intake z -13, exhaust z -15). Housing top drops to z -4.85, so the tank
  body is now z -4.85 to 6.2. Housing floor at the sides z -17.2; under the fan a trough (y 87.4-99.4) down to
  -19.6 for the tongue. Outlet opening up to z -11.5.
- Screw tab moved down to z -26.3..-24.3 (a web at x 965-968 joins it to the box top) so the pilots get 4 mm
  under the trough. The block's deck has fillets in its back corners (x 982.6 on, z -19.6): the foot stops at
  982.4 below them, and a floor piece closes the trough's end above them.
- His gears 1, 2 (38T) and 5 (34T) are not used. The bought gear's sizes are assumed (30T 1.5 thick, 10T 3.85
  long, 2 mm bore): measure when it comes.
- Coil left out: the measured one (4.5 x 15) has no room beside the fan. To decide.
- No clashes. Drawing: [images/strip16-real-gears.png](images/strip16-real-gears.png). Old file kept as
  work/strip16-before-real-gears.blend.

### strip16: only Marcelo's own gears, motor 3 mm up (2026-12-04)

Marcelo: no buying gears yet; use his own. The 30T+10T layout above is dropped (kept as
work/strip16-bought-gears.blend). Now, all module 0.5, y 93.4, two layers (back x 933-934.5, front 929.4-931):
- crank: motor gear 3 (8T, z -29.4) -> gear 2's 38T (z -40.9), gear 2's 8T -> gear 1 (38T) on the crank rod.
  11.5 + 11.5 apart, so the motor moved up 3 mm: `OWN_GEARS=1` in motor_box.py (motor 15 wide as measured, box
  y 85.6-101.2 to clear the head's rim, which its top -18.3 now reaches; pads 0.5 mm into the housing).
  22.6:1. Gear 2 clears the block's side lumps by 0.1 mm (his gear is 19.8, so 0.2).
- fan: gear 3 -> gear 4 (32T, z -19.4, pin in the box's raised front plate) -> gear 6 (11T) on the 1.5 mm fan
  shaft at z -8.65. Gear 4 is wider than the chamber where the head sits on the block: the head's rim and wall
  foot are notched each side at x 932.4-934.9, and the port-1 plates are cut round it.
- Gear 5 unused. No trough now (fan higher); housing top back to z -0.85 with the step at -4; tank z -0.85-6.2.
- Screw tab at z -24.3..-22.3, pilots 4 mm into the housing floor.
- Build: `OWN_GEARS=1 blender -b work/strip14.blend -P scripts/archive/strip12-17/motor_box.py -- work/strip15-own.blend`, then
  rename exhaust_manifold to exhaust_manifold.001, put motor_box in 'Gears' and unhide everything (Marcelo's
  hand edits in strip15), then turbo.py on strip15-own. No clashes.
- Picture: [images/strip16-own-gears-3d.png](images/strip16-own-gears-3d.png).

### strip16: straight top plate, coil in (2026-12-04)

- Marcelo: the step down behind the box (the screw tab and its web) was in the way of the motor sliding in
  from the back. The box's top plate now just carries on straight back to x 981, same 1 mm thickness, at
  z -19.3..-18.3, above the motor's path. Two M2 x 4 screws at x 973 go up through it into 4 mm posts on the
  housing floor (pilots to z -15.4, under the fan). Their heads sit in the motor's path, so the motor goes in
  before the housing is screwed on.
- Coil (measured 4.5 x 15), Marcelo: standing up, top in the tank. No room beside the fan, so the fan is 7.5 mm
  shorter (x 938-975.5) and the coil stands behind its end at x 979.5, y 97 (off the shaft), z -12 to 3: the top
  3 mm through the tank's floor, the rest in the housing, where the air the fan pushes round its end carries
  the vapour back in. Wires down through the floor and the plate at y 95.6 and 98.4. The tank now runs back to
  x 983 over it, notched for two more rocker-cover ribs at x 974.5.
- No clashes. Old file kept as work/strip16-before-straight-tab.blend. Picture updated:
  [images/strip16-own-gears-3d.png](images/strip16-own-gears-3d.png).

### strip16: front latch, square front plate (2026-12-04)

- Marcelo: one screw line at the back is not enough; hook the front first, then screw the back. A T-rail on the
  box's top at the front (x 937.5-943, stem y 93.4-95, cap y 92.4-96, 0.8 + 0.8 high), under the fan's tongue,
  where the housing is solid. The housing's T-slot (0.2 mm clearance) is open at its front face and stops 0.6
  past the rail. Assembly: housing down 8.5 mm behind its place (clear of the rail), slide it forward onto the
  rail (gear 6 slides into mesh with gear 4 sideways), then the two M2 screws at the back. Slide path checked
  every 0.5 mm, 0-9.5: no clashes. The box's two pads are gone (OWN_GEARS): the rail locates the housing.
- Marcelo: the front plate's L (wider below, over the old crank 30T) is now one rectangle, y 87.4-99.4, all
  the way up past gear 4's pin. It is part of the motor box, not the block.
- Picture now has a 4th view with the air tunnel hidden, to show the coil:
  [images/strip16-own-gears-3d.png](images/strip16-own-gears-3d.png). Old file: work/strip16-before-rail.blend.

### strip16: coil beside the fan (2026-12-04)

Marcelo didn't like the coil standing behind the fan. Now the fan moves 3 mm towards the intake side
(FAN_DY; gear 6 sits round gear 4 at 10.75, fan centre y 90.4 z -9.08) and goes back to full length
(x 938-983.5). The coil lies along x on the exhaust side, x 951.5-966.5, y 99.7, z -13, in the air the fan
blows out to the exhaust ports (10.1 mm from the fan's axis, 2.35 from the drum's edge). A 2 mm wick at x 959
runs from the tank's floor down onto it; its wires go down behind the motor box at x 967.8/969.4. The tongue,
its feet and the front T-rail move with the fan. The intake-side gap between the drum and the wall is now
about 1.2 mm; air still comes in under the drum. No clashes; slide-on path still clear.
Old file: work/strip16-coil-behind.blend. Picture: [images/strip16-own-gears-3d.png](images/strip16-own-gears-3d.png).

Saved as work/strip17.blend for Marcelo to open (same as the last strip16 build); turbo.py now writes strip17.

### strip17: feed tube instead of a wick (2026-12-04)

Marcelo: a loose cotton wick will not stay straight; use a thin hose. `feed_tube`: 2 mm outside, 1 mm bore
(silicone or PTFE), from 1 mm inside the tank floor down onto the coil. Liquid runs down by gravity into the
coil's own cotton. No clashes. The wick version is kept as work/strip17-wick.blend.

### strip17: hose socket, coil cradles, lid (2026-12-04)

- Marcelo: the hose needs something in the tank to connect to. A boss on the tank floor (4 across, 3 high) with
  a 1.9 hole through it and the floor: the 2 mm hose pushes up into it, tight, its top flush with the boss.
- The coil was floating: two U-cradles on the housing floor at x 954 and 964 (stopping 1.2 past the coil's
  middle on the wall side, clear of the head's exhaust wall) hold it.
- Marcelo: a lid so the fan can go in. The housing is split at the fan's axis (z -9.08) into `fan_housing` and
  `fan_housing_lid`. The fan shaft drops into the half-holes in the end walls and is trapped when the lid goes
  on. The halves only meet at the two end walls and a strip along the exhaust side, so the lid presses on with
  six 1.4 mm pins into 1.45 holes there. The tank sits on the lid and the rocker cover holds it all down.
- No clashes. Picture, with the lid and tank lifted: [images/strip17-lid.png](images/strip17-lid.png).
  Old file: work/strip17-before-lid.blend.

### strip17: tank in the lid, gear 4 held (2026-12-04)

- Marcelo: the tank is part of the lid now, an open box (no top, no chimney) for cotton. The hose connector is
  under it: the lid's tube hole is tight (1.9) for its top 3 mm, then a 1 mm hole through the tank floor.
- Marcelo: gear 4 had nothing holding it. True: the front plate's extension up to gear 4's pin was never added
  (a comment had swallowed the boolean line since the own-gears change), so the pin only touched the back
  plate's top edge (0.1 mm). Fixed: the front plate goes up to z -17.2, and the back plate rises round the pin to
  -17.4 (y 91.2-95.6); the housing has a matching notch, open at its front face so it still slides onto the rail.
  Slide path rechecked, no clashes.
- Picture: [images/strip17-lid.png](images/strip17-lid.png) (4th view: the box and its gears alone).
  Old file: work/strip17-sep-tank.blend.

### strip17: lid screwed down (2026-12-04)

Marcelo: the fan spins fast and pushes on the gears; two screws at the front and two at the back of the lid.
Four M2 x 12 screws go down through the lid's end walls (2.2 clearance) into the bottom half (1.6 pilots, to
z -13.4): front at x 937.25, y 86.3 / 100.4; back at x 983.9, y 87.6 / 98.0 (clear of the head-bolt bosses).
The end walls were too thin (2.5 and 1.8), so the cavity now runs x 939.5-982 (walls 4.5 and 3.8) and the fan
is x 940-981.5 (4 mm shorter); the tank ends at x 981. First try put the front screws in blocks beside the
gears: too thin round the holes, dropped. The end-wall pins went (the screws are there); the two along the
exhaust side stay. No clashes; slide path clear. Picture: [images/strip17-lid.png](images/strip17-lid.png).
Old file: work/strip17-before-lid-screws.blend.

### strip17: front plate closer, gear 4 spacer, no screw objects (2026-12-04)

- Marcelo: too much room between the gears and the front plate. With OWN_GEARS the front plate is now x
  927.7-929.3 (was 926-927.6), 0.1 mm off gear 2's 8T and gear 1, so they can't slide forward. Gear 4 sits in the
  back layer (x 933-934.5), so a printed spacer tube (4 outside, 2.1 bore, `gear_4_spacer`) fills the 3.7 mm
  from the plate to it ("extra bore").
- Marcelo: no screws modelled on this enclosure (they aren't anywhere else); only their holes stay.
- No clashes; slide path clear. Old file: work/strip17-before-front-plate.blend.

### strip17: exhaust-side strip gone (2026-12-04)

Marcelo: the thin strip along the exhaust side of the bottom half (under the lid's edge, over the coil) is not
needed; left open, the lid covers it. Cut x 939.5-982, y 97.5 on, z -10.8 up to the split; the two pins that
went into it are gone too, so the lid is held by its four end-wall screws. No clashes.

### strip17: bigger front rails (2026-12-04)

Marcelo: keep the slide-on latch (a screw inside had nothing to bite: the box top is 1 mm with the motor
under it, the back plate 2 mm), but bigger and stronger. The single rail under the tongue could not grow
(the tongue leaves ~1.6 mm of height), so now two T-rails stand under the housing's solid front wall, on the
back plate and the start of the box top (x 935.2-938.7), one each side of the back plate's raise round gear 4's
pin: stem 1.6 wide, cap 3.2 wide (0.8 mm hooks), each 1.5 high (was 0.4 mm hooks, 0.8 high). The housing goes
down 4.5 mm behind its place and slides forward onto them. Slots clear the front lid-screw pilots. No clashes;
slide path clear. Picture: [images/strip17-rails.png](images/strip17-rails.png). Old: work/strip17-small-rail.blend.

The two tiny holes under the housing and in the box's back plate (x 967.8 and 969.4, y 99): the coil's wires.

### strip17: motor stop, no wire holes (2026-12-04)

- Marcelo: what stops the motor sliding forward? Nothing did: only its shaft goes through the back plate, and
  its face was 4.4 mm behind it (x 941.43). With OWN_GEARS motor_box.py now fills that with a stop wall
  (x 937-941.33, the full sleeve) with a 6.6 hole for the motor's front boss. Backwards the catches at the back
  still hold it. Picture: [images/strip17-motor-stop.png](images/strip17-motor-stop.png).
- Marcelo: no coil wire holes, he'll drill them. No clashes. Old file: work/strip17-before-stop.blend.

### strip17: front plate as its own part (2026-12-04)

Marcelo: the wall holding the gears should be as wide as the motor box and screwed to it, so the box is built
with all its gears outside the engine, dropped into the block, then the air tunnel goes on. (It was already part
of the motor box, not the block, but one piece with it.) Now `gear_plate` (made by turbo.py; motor_box.py with
OWN_GEARS leaves the front plate and the bar out): x 927.7-929.3, y 85.6-101.2, z -50.6 to -17.2, holes for the
middle pin and gear 4's pin, and two 2.2 holes for M2 screws into two pillars (3 across, 1.6 pilot) that come
forward from the back plate at y 87 and 99.8, z -29.4, where no gear passes. Box with plate and gears lifts out
of the block clear; no clashes. Picture: [images/strip17-gear-plate.png](images/strip17-gear-plate.png).
Old file: work/strip17-before-gear-plate.blend.

## Gear centre distances (2026-12-04)

![](images/strip17-gear-centres.png)

Measured from strip17, front plate hidden, to check against the real gears. A gear 3 → gear 2 11.50,
B gear 2 → gear 1 11.50, C gear 3 → gear 4 10.00, D gear 4 → gear 6 10.50 (3.00 sideways, 10.06 up; was 10.75 with 11T),
E gear 3 → gear 1 23.00. All match (teeth + teeth) / 4 for module 0.5.

Marcelo measured A at 10.5 mm while E matched 23; that can't both be true (A + B at most 22), so he is
measuring again. Guide: [images/strip17-measure-gears.png](images/strip17-measure-gears.png) — outside
diameters first, then pin edge to pin edge minus half of each pin. Teeth counted from his photos by a radial
scan of the outline: gears 1, 2, 4, 5 = 38, 38, 32, 34 (as counted by eye); gears 3 and 6 too small and
blurry for the scan, 8 and 11 by eye.

## Gear 6 is 10T (2026-12-04)

Calipers, outside diameter (expected (teeth + 2) × 0.5): gear 1 19.83 (20), gear 2 19.82 (20) and its small
gear 4.95 (5), gear 3 4.94 (5), gear 4 16.81 (17), gear 5 17.82 (18), gear 6 5.9 (6.0 for 10T, 6.5 for 11T).
All read about 1% under, so all are module 0.5. Gear 6 is 10T: counted by Marcelo, by Codex and on the photo.
Pin to pin: A, B 13.5, C 12, D 12.5, E 25 — A 10.5 earlier was a misreading. D fits 11T, but by hand
0.25 mm is within the play; the diameter decides.

turbo.py: `G6 = 10`. Gear 6 sits round gear 4 at 10.5 (was 10.75): fan z -9.34 (was -9.08), 0.26 lower;
fan 0.80 x motor (was 0.73). The screw posts under the fan reached into the blades, so POST_TOP now follows
the fan (FAN_Z - FAN_R - 0.5 = -15.34). Use M2 x 3 screws there: an M2 x 4 would poke 0.2 out of the post top.
No clashes, lift test free. Backup: work/strip17-gear6-11T.blend. Pictures redrawn:
[images/strip17-gear-centres.png](images/strip17-gear-centres.png),
[images/strip17-measure-gears.png](images/strip17-measure-gears.png).

Slide check after the change: gear 6's teeth sat on gear 4's (tooth phase only; turned 9-18 deg they clear).
gear() takes a `turn`; gear 6 is built turned 13.5 deg. Slide path clear at every 0.5 mm.

## strip18: pin pots, spacer joined, print colours (2026-12-04)

Marcelo re-saved strip17 with the parts grouped by plate: 'Gear box' (motor_box, gear_plate, gear_4_spacer) with
'Not printed GB' inside it, and 'Air tunnel' (fan_housing, fan_housing_lid, cross_flow_fan) with 'Not printed
Air'. [scripts/strip18.py](scripts/strip18.py) runs on that file:

- The gear plate's two pin holes no longer go through. Each pin sits in a pot: a 4 mm cup standing 2.0 out of
  the plate's front face, closed by 0.6 at the front, a 2.0 hole 3.0 deep open on the gear side only.
  4.2 mm of room in front of it at the tightest point (block wall below gear 4's pin).
- gear_4_spacer is joined into gear_plate (one part); its 2.1 bore carries on from the pot.
- The two pins now start at the pot floors (x 926.31) and still end in the back plate (x 937).
- Colours: motor_box, fan_housing, fan_housing_lid, gear_plate black; cross_flow_fan red.
- No clashes; the gear plate lifts straight up out of the block.

`blender -b work/strip17.blend -P scripts/strip18.py -- work/strip18.blend`

![](images/strip18-gear-plate-pots.png)

## strip18 STLs (2026-12-04)

[scripts/export_strip.py](scripts/export_strip.py) writes every printed part of work/strip18.blend (all
meshes outside the 'Not printed' collections) as its own centred STL, in a folder per colour:
`output/strip18/black/` (motor_box, gear_plate, fan_housing, fan_housing_lid, rocker_cover, intake_manifold,
exhaust_manifold), `red/` (cross_flow_fan, sump, fan, air_filter, oil_cap), `grey/` (block, cylinder_head,
flywheel, crank_pulley, alternator_pulley). Engine parts keep the v6-v8 plate colours.

Mistake, fixed the same day: the first export also wrote the engine's own parts straight from strip18. Those
are the hand-simplified source surfaces (open, block 49,858 open edges), not solids; the printable versions
come from `scripts/run.sh`, which scans each source into a closed solid. Marcelo saw the holes. Now:
- export_strip.py writes closed meshes only, and lists the rest as skipped.
- 10 engine parts are unchanged since v8 (same vertices and faces in source/engine-simplified-v8.blend and
  strip18), so output/strip18 has their v8 STLs (output/v8/parts).
- block and cylinder_head changed after v8 (motor box room, head floor cut, notches): not in output/strip18
  until they are rescanned.

`blender -b work/strip18.blend -P scripts/export_strip.py -- output/strip18`

## Scripts in one folder, STL check, tests (2026-12-04)

Marcelo: why use things from the v5 folder? Every script should be in `scripts/` and work with the current
model (strip18 on); archive the old ones. Done with `git mv` (history kept):
- `scripts/`: the run.sh pipeline (was `scripts/v5/`), `strip18.py`, `strip_to_run.py`, `checkstl.py`, README.
- `scripts/archive/v1-v4/` (top-level scripts, `build.sh` from the project root, v4), `archive/v5/`
  (`prepare.py`, `parts.py`, `recover.py`), `archive/v6/` (`name.py`), `archive/strip12-17/` (`gear_drive`,
  `place_gears`, `cut_holes`, `motor_box`, `turbo`). Paths in this file updated to match.
- `export_strip.py` deleted (it wrote the open source surfaces as STLs).

Against the STL mistake: `checkstl.py` ends `run.sh` (reads each STL byte for byte; Blender's importer drops the
scans' zero-area triangles: the head has 3,491, the sump 376, and that looked like 11 and 2 holes), a rule in
`CLAUDE.md`, and `tests/test_pipeline.py` (Blender, seconds): STL check, centred export, colours,
`strip_to_run.py`, and that only `stlout.py` writes STLs.

### v9: strip18 through run.sh (2026-12-04)

```
PREV_SRC=source/engine-simplified-v8.blend PREV_OUT=output/v8 /Applications/Blender.app/Contents/MacOS/Blender \
  -b work/strip18.blend -P scripts/strip_to_run.py -- source/engine-simplified-v9.blend output/v9
MM_PER_UNIT=1000 SRC=source/engine-simplified-v9.blend NO_FIT=1 scripts/run.sh output/v9 include_structure=true support=normal
```
10 engine parts unchanged since v8 (v8 scans reused), block and head rescanned (1 piece each, 0 non-manifold
edges), the 5 designed parts as they are. `colours.py` gives them colours (motor box, gear plate, fan housing
and lid black; cross-flow fan red). All 24 STLs closed. The designed parts don't touch the scanned block or
head, and the motor box and gear plate lift straight out of the block. Plates: black 35.6 g + 17.1 support,
5.0 h; red 20.4 + 14.2, 2.7 h; grey 76.1 + 48.9, 10.4 h. The first run's assembly failed: the designed parts'
`.blend` objects were named `motor_box.001` etc. (the strip file still held the name); fixed in
`strip_to_run.py`, with a test.

### v9 fixes: parts in place, block floor kept, thin walls (2026-12-04)

Marcelo found three problems in v9's first STLs:
- engine.stl spread apart: `exhaust_manifold` hangs off an empty in the strip files; strip_to_run.py deleted
  the empty, the exhaust moved 1.2 m, and scan.py's frame (the source's min corner) moved with it, so the two
  parts scanned for v9 (block, head) sat 1.2 m from the rest. Parts are now baked in place before anything is
  deleted, and compared through their parents. Test: `test_parented_part_keeps_its_place`.
- the block had no floor or screw panels for the motor box: shape.py's crankcase hollowing carved them away
  (a bridge was left). `shape.KEEP_BOXES` protects them (heights measured in strip18: floor z -42.5..-40.5,
  panels -45.4..-43.4, 3 mm higher than strip15's notes because of OWN_GEARS). Picture:
  [images/v9-block-floor-panels.png](images/v9-block-floor-panels.png). Under the floor the hollowing keeps
  sloped walls so it prints without supports. Decision (Marcelo): keep the slopes.
- fan_housing: a 0.02 mm strip (strip19.py).

checkstl.py now also measures wall thickness. It found more in the designed parts, fixed in strip20.py
(Marcelo: remove the motor box side walls, they can't be thicker than 0.4; yes to the rest). Gear 6 in his
re-saved strip17 was from before the 13.5 deg turn; strip20 turns it. stlout.py now updates the view layer
first (a new object's STL wasn't centred; found by a test). strip_to_run.py compares meshes within 1 micron.
Still flagged by checkstl: small thin areas in the scanned engine parts (pulleys 0.2 mm2 to intake 92 mm2).

v9 done (2026-12-04): rebuilt from strip20. All 24 STLs closed, designed parts with no wall under 0.3 mm.
Scanned parts keep small thin spots from the scan (pinch points, mostly inside the intake's channels and along
the head's inside rim); Marcelo: hold them to their v9 level (`scripts/checkstl_baseline.json`) and fail only
if they get worse. Plates: black 35.5 g + 15.8 support, 4.9 h; red 20.4 + 14.2, 2.7 h; grey 82.0 + 47.7,
10.7 h. 17 tests pass.

### v9: motor box floor as a bridge on two ribs (2026-12-04)

Marcelo: the slopes under the floor are a lot of material. Option C: `shape.FLOOR_RIBS` — the floor prints as a
bridge wall to wall (no slope under it) except two 1.2 mm bands at its front and back edges (x 939.6-940.8 and
960.2-961.4), where the slope stays as a thin rib from each wall. Grey plate 82.0 -> 77.1 g of parts. All 24
STLs pass. Picture from below: [images/v9-block-floor-ribs.png](images/v9-block-floor-ribs.png).

### First test print: motor box and gear plate (2026-12-04)

`plates.py` takes `PLATE_ONLY` and `PLATE_TAG` for a plate of chosen parts, `structure.py` `PLATE_TAG` to slice
only it (scripts/README.md). plate-gearbox: both on their long edge, 4.7 g + 1.8 g support, 39 min, 2.24 m.
Uploaded to the printer as `v9-gearbox-test.gcode`. Before it, the filament was changed to black through
Moonraker: 200 C, +5, -250 mm out; then +200 mm in (last 20 slowly).
Marcelo: would turning them over save support? No: plates.py's ranking (now printed for a PLATE_ONLY plate)
has lying on the other side equal (motor box 0.7 cm3), on end 2.7, upside down 10.4. Supports from the bed
only (`SUPPORT_WHERE=buildplate`) save 0.5 g: 1.3 g support, 36 min. That one went to the printer as
`v9-gearbox-test.gcode` (Marcelo: yes, it's a fit test). Before it he used Mainsail's Extrude button, which
pushed too much too fast; after an emergency stop Klipper needs `FIRMWARE_RESTART` (`/printer/firmware_restart`).

## strip21: the gearbox after the first print (2026-12-05)

Marcelo's feedback on the test print (motor box and gear plate), `scripts/strip21.py` on strip20:
- 0. Gears rebuilt with their real hubs: gear 1 4 mm (1 + 1.75 + 1.25), gear 2 5.7, gear 3 4.93, gear 4 1.5 +
  1 mm hub (assumed on the front). Gear plate thinned to 1.3 mm (x 927.7-929.0) for the hubs; gear 4's spacer
  kept on it, cut back to x 932.35.
- 1-2. Motor box top 2 mm (z -20.3..-18.3), 17 wide end to end (y 84.9-101.9), tab included; floor and back
  plate 17 too. The model motor now overlaps the top by 0.9: the real one sits 1 mm lower.
- 3. Front pillars d 4.5 (4.6 touched the side and left open edges), at y 87.2 / 99.6.
- 4. Gear 4's pin hole to x 938.5; the middle pin gets a pot under the floor, hole to 938.6. Pins lengthened.
- 6-9. Gear plate 17 wide, down to z -55.5 with an upside-down U on the crank rod, up past the fan housing
  with an L leg over the lid (x 926.7-941, z -1.42..0.6) and a 3rd screw, M2 x 8 at (937.35, 93.4), into a
  1.6 pilot in the lid.
- The block and head are scans, so `shape.CLEAR_BOXES` empties the new room in them when they're scanned;
  `strip_to_run.py` takes `RESCAN=block,cylinder_head`, since a shape.py change doesn't change the mesh.
- Open edges: the EXACT solver left 98 on the motor box (touching and coincident faces). Fixed with `use_self`
  on the motor box only (it gave the fan housing 3) and the pin holes cut at 2.05 over the old 2.0 ones.
  All four designed parts: 0 open edges, nothing under 0.3 mm, no clashes. 21 tests pass.

### v10: strip21 through run.sh (2026-12-05)

Built as in scripts/README.md's Quick start, with `RESCAN=block,cylinder_head`. `CLEAR_BOXES` emptied 0.33 cm3
of the block and 0.18 of the head. All 24 STLs closed, designed parts with no wall under 0.3 mm. Overlap
check (points inside both): the block only touches the motor box (0.11 mm at most); block/gear plate and
head/lid under 0.3 mm3, as in v9. Plates: black 37.4 g + 16.5 support, 5.1 h; red 20.4 + 14.2, 2.7 h; grey
76.5 + 50.3, 10.5 h. Gearbox test plate (motor box + gear plate, supports from the bed): 6.5 g + 2.0 support,
0.8 h. Marcelo: add the lid, to try the 3rd screw: 12.7 g + 3.0 support, 1.4 h,
`output/v10/plates/plate-gearbox-normal.gcode`, uploaded to the printer (http://ender.local) as
`v10-gearbox-test.gcode`, not started.

## v10 test print (gearbox plate), 2026-12-05
- Bed raised to 70 °C mid-print: the first lines weren't sticking in a cold room. Slicer default left at 60 for now.
- Findings: the motor didn't fit (box top 1 mm too thick); the front panel cracked along its layer lines while
  removing supports (it printed standing on its 17 mm edge); the riser and L looked like separate pieces; the lid
  printed open side down and support filled the air tunnel (pry or cut it out).

## strip22, 2026-12-05
- Motor box top 0.5 mm thicker than strip20 instead of 1: cut z -20.3..-19.8 over x 941.3-967 only. A first try
  started at x 937 and left a hidden 0.5 mm slot inside the solid back plate (x 935.5-941); found by sampling.
- Front panel 2.3 mm (x 926.7-929.0), holes recut; riser and L full width (y 84.9-101.9) with two ribs inside the L,
  0.2 mm clear of the housing lip. Checks: no thin walls, no open edges, no clashes.
- plates.py PLATE_DOWN: the lid prints open side up, the gear plate flat on its front face (Marcelo chose flat over tilted). shape.py CLEAR_BOXES fronts moved to x 926.5. 25 tests pass.

## strip23, 2026-12-05
- Test plate of the air tunnel and front panel only (Marcelo keeps the v10 motor box). From the v11 plate he
  asked to drop the e-cig coil holder (two cradles on the housing floor) and the lid's two front rails
  (x 928.6-935, stuck out 6.4 mm, no use). Both cut; checks clean. Built as v12, plate-tunnel.
- Sent to the printer as v12-tunnel-test.gcode (bed 60 °C as sliced, about 1.3 h).

## v12 tunnel test print, strip24, 2026-12-05
Marcelo on the v12 tunnel print: not perfect but OK.
- The two T-slots under the housing filled with support that was hard to clear. Now one dovetail rail on the
  motor box's raise (x 935.2-938.7, centre y 93.4, 1.2 high, 4.3 wide at the foot, 6.8 at the top) and a slot
  0.2 bigger with 45 deg sides and a flat 7.4 mm roof (a narrower first try left a 0.2 mm sliver over the raise pocket): no support needed. Old rails and slots removed.
- Both end walls of the housing broke: layer lines ran along them. Each wall is 2 mm thicker inwards, in the
  housing and the lid (front 935-941.5, back 980-985.8). The print direction is still to decide.
- Fan was too detailed to print and clear: now 5 blades 1 mm thick on a hub (see below), 2 end discs and a middle
  one, 4 mm shorter (x 942-979.5).
- Coil: its surface is 1.4 mm from the lid and 1.95 mm from the floor; it will soften PLA. Marcelo: leave it for
  now (a metal sleeve could block the outlets), fix later.
- Mistake: thickening the walls by union-ing shifted slab copies left hundreds of open edges (copies face to face).
  extend_wall now stretches one slab; test WallStretch added. Checks clean, no clashes, 26 tests pass.
- Marcelo on the first v13 fan: missing one side, nothing to hold a 2 mm rod. Mistake: the hub and discs went
  into one mesh, overlapping, and the union kept only the blades. Rebuilt piece by piece: 4.4 mm hub, discs 1.2
  thick each end and 1.0 in the middle, a 6 mm boss 3 mm long inside each end, 5 blades, a 2.1 bore for the rod.
  The rod holes in the housing and lid end walls are now 2.3. The boss meeting the disc face left a 3-edge
  sliver: merging vertices within 0.0005 mm closes it. Test FanSolid added; 27 tests pass.
- Gear 6's bore is now 2.0 and the shaft object a 2 mm rod, fan_shaft_2_mm (both were 1.5; Marcelo).
- Motor box top: v10's motor didn't fit (top 1 mm too thick) and strip22 took off only 0.5. The other 0.5 is off
  now: over the motor (x 941.3-967) the top is 1.0 (z -19.3..-18.3); the back plate unchanged. Test MotorBoxTop.
- Glycerine tank (Marcelo: simpler, walls follow the tunnel's, no cuts): long walls moved out to y 83.1 / 102.8,
  0.3 inside the lid's top edges because the rocker cover's skirt is at 82.7 / 103.1. The rim notches cleared the
  rocker cover's ribs (down to z 5.2), so the rim is now flat at 5.0 instead of 6.2 with notches. The corner steps
  at the back end (x 983.3-985.8) were kept: filling them cut into the cylinder head. Feed hole closed with a
  0.6 mm plug; Marcelo drills it. Test TankSimple.
- Built as v13 (all 24 STLs clean). Test plate plate-tunnel: motor_box (needed for the new rail), fan_housing,
  lid, fan: 15.5 g + 6.1 g support, about 1.8 h.
- Tank redone (Marcelo, same day): a plain box. He drew it himself (source/tank-lid-marcelo.blend); his mesh broke
  booleans, so strip24 rebuilds his shape from boxes. Four flat 1 mm walls, rim at 5.0, long sides flat top to
  bottom at y 83.1 / 102.9 (his near side at 104.04 ran into the rocker cover's skirt). One floor inside: the air
  tunnel's top panel, z -1.54, at least 1.2 thick. The back end's corner notches filled down to the lid's bottom
  (-4.6); the cylinder head's bosses under it (up to -3.4) cut down to -4.7 for that. A 0.06 mm sliver of floor
  beside the fill closed by starting the fill at x 982.4. Feed hole still plugged (0.6 mm), he drills it.
- The tank showed uncoloured, not black: boolean boxes have no material, so their faces went into an empty slot.
  strip24 now moves faces in empty slots to the part's colour and drops the slots (motor_box, gear_plate,
  fan_housing, block, intake_manifold, feed_tube and gear 6 had them too). Tests: TankSimple checks floor, walls
  and slots; test_no_part_has_an_empty_material_slot. 30 tests pass.
- Built as v14 (v13 kept; all 24 STLs clean). Test plate plate-tunnel: 15.3 g + 4.6 g support, about 1.7 h.

### strip25: tunnel and motor box in one piece (2026-12-10)

Marcelo: the tunnel's floor broke on the v14 test print; merge it into the motor box, then shave under the coil.
`scripts/strip25.py` (strip24 -> strip25): fan_housing joined into motor_box, latch and old screw holes filled,
floor widened from 15.7 to 17 mm (x 935-981), 2.1 thick, 1.5 under the coil (x 949-969).
Then, from his numbered picture: panel to x 985.8 (the V end's back), front wings off, the wall the motor touches
6.3 -> 2 mm with 6.3 left only as a ring (radius 10.6) round the boss hole. Longer legs: running them along
the bottom panel hits the block's floor the box sits on, so each pair is joined into a bar instead (his yes). Marcelo: keep the V ends, widen the opening, keep enough
wall. So shape.py: more CLEAR_BOXES for head and block, and BACK_BOXES / thicken(), which first fills behind the
head's 0.6 mm walls (ports left open). Lifted 0.5-40 mm the piece touches neither head nor block. The wall left where
it was cut is 1.4 mm or more. Built as v15: 23 STLs, all closed. Head and block need printing from v15; the lid is unchanged.
Watch out: strip_to_run.py copies unchanged parts from PREV_OUT, so it put v14's block and head back in v15 and the
new piece no longer fitted (the test caught it). After it, delete output/v15/parts/{block,cylinder_head}.* and run run.sh.

### v15: less support to pull off (2026-12-10)

Marcelo said yes to five simplifications, and the leftover screw cups on the motor box are shaved off. All in
shape.py (see scripts/README.md): legs and vaults under the block's motor floor, slopes outside block and head,
pointed side holes, the sump solid and flat on top, flat backs on the flywheel and alternator pulley. Support: grey plate
50.1 -> 45.1 g, red plate 13.7 -> 3.1 g (but the solid sump adds about 18 g of plastic). Print block, head, sump,
flywheel and alternator pulley from this v15.
Mistakes: the slopes made the alternator, pump and oil filter lumpy, so none in front of x 917 now. The flywheel's
grid went over 4 GB and run.sh killed it, leaving it out of v15 unnoticed (np.ascontiguousarray fixes it, test added).
Found: the oil filter hangs 10 mm below the block's bottom rail, so the whole block stands on 10 mm of support.
The first vault reached under the motor box's leg bars and held it 0.5 mm high (test caught it): VAULT is now x 940-961.
Marcelo: yes, cut the oil filter level with the rail (BLOCK_BOTTOM). Grey plate support 45.1 -> 32.7 g, 10.0 h; 38 tests pass.
Then Marcelo asked for the sump open (hollow) again, for the space inside: the sump filling is removed from shape.py.
Motor box sliced and uploaded to the printer as v15-motor-box.gcode, not started (0.8 h, 9.1 g). Mistake: structure.py's bed
check read every 50th vertex, so it refused the tunnel plate and left the morning's old G-code there. Now it reads them all.
Motor box printed, looks OK (Marcelo). The other black parts (rocker cover, both manifolds, lid, gear plate) are plate-black-rest,
uploaded as v15-black.gcode, not started (4.3 h, 47.5 g).
Print of v15-black.gcode started, then stopped by Marcelo while heating (nothing printed): no reprints of parts already printed.
New plate plate-black-left: rocker cover and both manifolds (3.4 h, 35.3 g), sliced, not uploaded. Gear plate left out
(same as the v12 print). Tunnel lid left out until Marcelo says if a v14 one was printed (the v12 lid is an older shape).
Marcelo uses the lid printed last week, so no lid. plate-black-left uploaded as v15-black-2.gcode and started (2026-12-10).

### strip26: the motor slides in (2026-12-10)

The v15 box printed, but the motor didn't go in: the tunnel floor's underside was 1 mm lower behind the motor (way in 18.8 mm,
motor 20). Mistake: checked only with the motor in place. Sizes drawn in [images/strip25-motor-fit.png](images/strip25-motor-fit.png).
Marcelo: same height end to end (20.2 mm), bump behind the motor 3 times higher (1.08). `scripts/strip26.py`; built as v16
(23 STLs closed, 40 tests, new one MotorSlidesIn). plate-tunnel 8.2 g, 0.8 h, sliced, not uploaded. Open: Marcelo's E of 20 mm
(model 23), and the bump starts 22.7 mm behind the motor's wall, where the model motor's body ends.

### Gears 3 and 6 swapped: drawing only (2026-12-10)

Marcelo's motor body is 25 mm (model 22.7). Gear 6 didn't fit by the fan, about 1 mm too close to gear 4, so Marcelo swapped
gears 3 and 6. Proposed sizes in [images/motor-box-gears-3.png](images/motor-box-gears-3.png), for Marcelo to check;
the model isn't changed. A 12.0, B 11.5, C 10.5, D 10.0, E 23.5: motor up 0.5, gear 4 pin up 1.0, fan up 0.48, crank and gear 2
pin stay. Bump moves behind the 25 mm body. Found: the front plate's fan rod hole is 1.7 mm, missed when the rod went to 2 mm.
Why gear 6 was 1 mm out is still unknown.
Marcelo's corrections, now in the drawing: gears 1 and 4 have 2 mm holes; total lengths gear 1 4.1, gear 2 5.7-5.8, gear 4 4.0,
gear on the motor 4.9. So the cup in front of gear 4 goes 3.4 -> 1.7. No printed holes in 10, 11, 24, 25, 35 (Marcelo drills;
the pin holes stay). Front leg bar (11) 4.4 -> 9.4 long so pin 17 goes 7.5 deep (was 3.6); the block's motor floor
(x 940-961, z -42.5 to -40.5) is in the way and needs a notch. Marcelo's centres: A 11.5, B 11, D 10, E 22 (A + B is 22.5).

### Gears 3 and 6 swapped: built as strip27 / v17 (2026-12-10)

The motor gear (old gear 6) has 10 teeth and is 5.9 mm, taken as both its width and its length, so the model has room for
both: the front plate has a 0.3 mm deep, 7.2 mm wide pocket in front of it. The picture is now cut from the built model.
`scripts/strip27.py`; source v17, output/v17: 23 STLs closed, 42 tests pass (new class GearsSwapped). Plate v17-gears (motor
box, gear plate, fan housing lid): 19.7 g, 1.6 h, sliced, not uploaded. Finding: the EXACT boolean left up to 998 open edges
in motor_box after moving points; the MANIFOLD solver leaves none.
Gear names from here on (Marcelo, 2026-12-10) go by place: **gear 3 is on the motor** (10 teeth, 5.9 mm), **gear 6 is on the
fan** (8 teeth, 5.0 mm). Notes above this line use the old names. The drawing shows only the new sizes, no "was".
Then (Marcelo, 2026-12-10): bar 11 is 6.5 long and solid (x 935.3-941.5); holes 16, 17 and 47 are 2 mm deep, Marcelo drills the
rest. **The block has never been printed**, so its notch for bar 11 needs no hand cutting. Mistake: the notch in `shape.py`
stopped at z -40.3 and left a 0.08 mm skin, because the floor's top is at -40.22; it now goes to -40.0, with a test.
plate-v17-gears (enclosure, front panel, fan cover; no block) uploaded as v17-gears.gcode, 19.5 g, 1.6 h, and started (2026-12-10).
