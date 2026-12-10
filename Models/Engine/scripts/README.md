# Engine scripts

How the printable engine is made, what every script does, and how to run it. Everything in this folder works
with the current model (strip18 and later). Scripts that only run on older files are in `archive/` (see the
end). The history of decisions, and why, is in [`../NOTES.md`](../NOTES.md) (one section per version and step).

**STLs come only from `run.sh`.** The engine's own parts in any `.blend` are open surfaces; only `scan.py`
turns them into printable solids. `run.sh` ends with `checkstl.py`, which stops with a loud message if any STL
has a hole. Tests: `/Applications/Blender.app/Contents/MacOS/Blender -b -P tests/test_pipeline.py`.

All scripts run in Blender 5.3 headless (`/Applications/Blender.app/Contents/MacOS/Blender -b ...`), from
`Models/Engine`. Sizes are in mm. Output folders are git-ignored; they are rebuilt from the source.

## Quick start

```bash
# the current version (v17): strip27. First get the strip file ready (engine parts to a source; unchanged
# parts reuse v16's scans; the designed parts written as they are), then scan, plate and check. After a
# shape.py change, rescan the parts it touches with RESCAN=
PREV_SRC=source/engine-simplified-v16.blend PREV_OUT=output/v16 RESCAN=block \
  /Applications/Blender.app/Contents/MacOS/Blender -b work/strip27.blend -P scripts/strip_to_run.py -- \
  source/engine-simplified-v17.blend output/v17
LIMIT_KB=6000000 MM_PER_UNIT=1000 SRC=source/engine-simplified-v17.blend NO_FIT=1 scripts/run.sh output/v17 include_structure=true support=normal
```

`run.sh` skips parts whose `parts/<part>.stl` already exists. To rescan a part, delete its `.stl` and
`.blend` first. To redo everything, empty the output folder.

## Output

| Folder | What | Use it for |
| --- | --- | --- |
| `<out>/parts/` | `<part>.stl` and `<part>.blend`, one per part, centred | looking at or printing one part |
| `<out>/main/` | `engine.blend` (all parts in place, a collection per colour), `engine.stl`, `engine-<colour>.stl`, `contact-sheet.png` | seeing the whole engine |
| `<out>/plates/` | `plate-<colour>.stl` and `.blend`: every part of one colour turned and laid out on the 220 × 220 bed | **printing**: this is what goes to the slicer |
| `<out>/plates/` (with `include_structure=true`) | `plate-<colour>-structure-<support>.blend`, `plate-<colour>-<support>.gcode`, `structure-<support>.txt` | seeing how much filament goes into supports |
| `<out>/warnings.txt` | loose pieces the block shaping dropped, 0.5 cm³ or bigger | fixing the source there |
| `<out>/log.txt` | everything the scans printed | debugging |

Every STL and `.blend` is centred on the origin, so it turns in place in Finder's preview and in Blender, and
every `.blend` opens showing the whole object. A part's place in the engine is kept in its `.blend` as the
object property `assembled_at`.

## run.sh options

| Option | Default | What it does |
| --- | --- | --- |
| first word | `output/v5` | output folder |
| part names | all | scan only these parts |
| `include_structure=true` | `false` | after the plates, run `structure.py` |
| `support=normal\|tree\|none` | `normal` | support type for the structure slice. Tree saved only 11 g on v7, is slower and was hard to remove |
| `support_where=everywhere\|buildplate` | `everywhere` | `buildplate`: supports only from the bed, never standing on the part |
| `layer=0.28` | `0.28` | layer height of the structure slice, mm (Cura's Low profile) |
| `SRC=` (environment) | `source/engine-parts.blend` | the source `.blend` |
| `MM_PER_UNIT=1000` (environment) | off | keep the source's own size (1 Blender unit = 1 m). Without it, every part is stretched so the engine is 150 mm fan to flywheel |
| `NO_FIT=1` (environment) | off | skip `fit.py` (v6 and later have holes for metal pins) |
| `NO_SHAPE=1` (environment) | off | scan the block plainly, without `shape.py` (to compare) |
| `LIMIT_KB=` (environment) | `4000000` | kill a scan above this memory (4 GB) |
| `CURA_SET="k=v k=v"` (environment) | none | more CuraEngine settings for the structure slice |

## The pipeline, in the order run.sh runs it

1. **`scan.py`**: a virtual 3D scanner, one Blender process per part. A voxel is outside when a ray
   from it reaches open space in any of 78 directions, and everything else is solid. Thin sheets are thickened
   to 0.6 mm, OpenVDB makes a closed mesh, and loose specks are dropped. Writes `parts/<part>.stl` and `.blend`.
2. **`shape.py`** (called by `scan.py` for the block, head, flywheel, alternator pulley and both manifolds), in voxels before meshing:
   - the crankcase gets a plain inside 2 mm thick. It's open at the top and bottom and only widens going up,
     so it needs no supports inside;
   - walls are measured across and up and down, so no slits are cut through them;
   - the pulley pin axes are kept solid;
   - every loose piece the hollowing cuts off is dropped. One of 0.5 cm³ or more prints a `WARNING` with
     its size and place: the source probably needs fixing there;
   - the alternator is filled solid inside its can, and sealed holes are filled;
   - `KEEP_BOXES` (engine mm): designed parts inside the crankcase that are never hollowed and never dropped as
     loose: the motor box's floor and its 4 screw panels. Add a box for anything designed inside the block.
   - `CLEAR_BOXES` (engine mm, per part, block and cylinder_head): room emptied for the designed parts, last
     thing before meshing: the motor box, front panel and the middle pin's pot (strip21). A change here
     changes the scan, not the mesh, so run `strip_to_run.py` with `RESCAN=` those parts.

   To need less support (2026-12-10; every slope is `CH_ANGLE` from vertical, for the way `PRINT_DOWN` says):
   - block: `vault()` puts three legs and little vaults under the motor floor;
   - block: `flat_bottom()` cuts the oil filter level with the bottom rail;
   - block and head: `slope()` slopes the undersides outside and points the side holes, behind x `SLOPE_FROM`;
   - `flat_back()` flattens the back of the flywheel and the alternator pulley.

   And both manifolds (air in through the intake, smoke out through the exhaust), so their pipes are open:
   - the pipe insides are found by flooding in from outside through the part's own surface. The scan
     fills them, because from inside a bent pipe no straight ray gets out;
   - the pipe walls grow inward by `CH_WALL_ADD` (0.4 mm), so they print. Channels are about 5–6 mm on v7;
   - every roof inside a channel is made pointed, no steeper than `CH_ANGLE` (30°) from vertical, for the
     way the part prints (`PRINT_DOWN`). Cura's support angle on this printer is 35°, so a round pipe becomes a
     teardrop and needs no support inside (`images/v7-manifold-channel.png`). On v7 at most about 0.1 g of
     support is left inside, which a wire can clear;
   - pockets that don't reach the outside stay solid.
   - **Review `CH_WALL_ADD` if the model is scaled down.**
3. **`fit.py`** (skipped with `NO_FIT=1`): opens each pulley's hole to its pin and cuts a pocket for it in the
   host part.
4. **`partblends.py`**: resaves each part `.blend` so it opens with the part showing, centred and coloured.
5. **`assemble.py`**: `main/engine.blend` and the engine STLs.
6. **`sheet.py`**: `main/contact-sheet.png`, every part numbered with where it sits.
7. **`plates.py`**: the print plates. Each part is turned to need the least support (26 directions tested,
   faces steeper than 35° counted), turned flat to its smallest footprint, and packed on the bed by colour.
   Parts in `shape.PRINT_DOWN` (the manifolds) always print the way their channels were shaped for.
   Parts in `PLATE_DOWN` (in plates.py) print the way given there: the lid open side up, the gear plate
   flat on its front face (v10 print findings).
8. **`structure.py`** (only with `include_structure=true`): slices each plate with Cura's own engine and draws
   what it prints besides the parts. See below.
9. **`checkstl.py`**: reads every STL byte for byte and counts hole edges (an edge of one triangle only), and for
   each part the area of walls thinner than 0.3 mm (a ray straight in from each triangle meeting a face turned
   back towards it). A hole, or thin wall over the limit: a loud `CHECKSTL !!!!!!!!` line and exit 1. The limit is 0.5 mm² for
   designed parts; for scanned parts it is their v9 level (`checkstl_baseline.json`: scan pinch points, mostly
   inside the intake's channels), so they fail only if they get worse. Not Blender's STL importer: it drops the zero-area
   triangles the scans have, which looks like holes.

## A test plate of chosen parts

To print a few parts on their own (2026-12-04: the motor box and gear plate, to try the gears), from a finished run:
```bash
PLATE_ONLY=motor_box,gear_plate PLATE_TAG=gearbox /Applications/Blender.app/Contents/MacOS/Blender -b output/v9/main/engine.blend -P scripts/plates.py
PLATE_TAG=gearbox SUPPORT=normal /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/structure.py -- output/v9
```
Writes `plates/plate-gearbox.stl`, `.blend`, `-structure-normal.blend` and `-normal.gcode`; the colour plates are untouched.

## Print structure preview (`structure.py`)

To see how much filament goes into supports, and to make design decisions that use less.

1. Each `plates/plate-<colour>.blend` is exported as it sits on the bed and sliced by CuraEngine, the slicer
   inside the Cura app (`/Applications/UltiMaker Cura.app/Contents/Frameworks/CuraEngine`), with the
   Creality Ender-3 Pro definition: 0.28 mm layers, nozzle 200 °C, bed 60 °C, skirt, and supports as chosen.
2. The G-code is read back. Cura labels every line with what it is (`;TYPE:SUPPORT`, `;TYPE:SKIRT`, ...).
3. `plate-<colour>-structure-<support>.blend` has the plate's parts plus two objects: **`support <g> g`** (orange) and
   **`skirt <g> g`** (blue), each drawn as the printed lines. Hide them with the eye icon to compare.
4. `structure-<support>.txt` lists grams per plate (parts, support, skirt), the support share and the print time.
5. The G-code is kept as `plate-<colour>-<support>.gcode`. It can be printed: the cool-down at the end that
   makes Klipper stop is already removed (see `Printer/Ender/klipper-ender3-guide.md`).

The plates themselves (`plate-<colour>.stl` and `.blend`) are never changed by this.

Grams come from the filament length in the G-code (1.75 mm PLA at 1.24 g/cm³). The slice uses CuraEngine's
defaults for everything not listed above, so the numbers can differ a little from the Cura app with its
profile.

## Other scripts

| Script | What it does |
| --- | --- |
| `strip_to_run.py` | gets a strip file ready for `run.sh`: the engine's own parts (`colours.ENGINE`) to a source `.blend`; with `PREV_SRC`/`PREV_OUT`, parts whose mesh is unchanged reuse that scan, except those named in `RESCAN` (comma-separated); every other closed part outside the `Not printed` collections (motor box, gear plate, fan housing and lid, cross-flow fan) written to `<out>/parts` as it is, in the scan's frame (mm, the source's min corner at 0), never scanned. See Quick start |
| `strip18.py` | strip18: run on Marcelo's re-saved strip17 (parts grouped by plate). Closes the gear plate's pin holes into pots (2 mm out of the front face, open on the gear side only), joins gear_4_spacer into the gear plate, starts the pins at the pot floors, and sets print colours (motor_box, fan housing and lid, gear plate black; fan red). Prints clashes and lifts the gear plate. `blender -b work/strip17.blend -P scripts/strip18.py -- work/strip18.blend`. The next change is `strip19.py`, on strip18 |
| `strip19.py` | strip19, on strip18: removes a 0.02 mm strip left along the fan housing's exhaust side (the strip cut now follows the fan's height). `blender -b work/strip18.blend -P scripts/strip19.py -- work/strip19.blend` |
| `strip20.py` | strip20, on strip19: thin walls in the designed parts. Motor box: side walls beside the motor (0.2 mm, can't be thicker) removed, gear 4's pin hole stops at the pin, pilot holes 0.6 under the floor's top. Fan housing: rail slots end 0.2 past the rails (0.6 wall to the fan), port-plate fins gone, coil cradle lips 0.8 mm. Gear 6 turned 13.5 deg. Checks thin walls, clashes. `blender -b work/strip19.blend -P scripts/strip20.py -- work/strip20.blend`. |
| `strip21.py` | strip21, on strip20: the gearbox after the first print. Gears with their real hubs (1: 1+1.75+1.25, 2: 5.7, 3: 4.93, 4: 1.5 + 1 hub). Motor box: 17 wide, top 1 mm thicker, pillars d 4.5, gear 4's pin hole deeper, middle pin's pot under the floor. Front panel: 17 wide, 1.3 thick, down past the crank rod with an upside-down U on it, up past the fan housing with an L over the lid for a 3rd screw (pilot in the lid). Motor box booleans use `use_self` (touching faces left open edges). Checks thin walls, open edges, clashes. `blender -b work/strip20.blend -P scripts/strip21.py -- work/strip21.blend` |
| `strip22.py` | strip22, on strip21: after the v10 print. Motor box top 0.5 mm thicker than strip20 (not 1), over the motor space only. Front panel 2.3 mm thick, holes recut; riser and L one full-width piece with two ribs in the L, 0.2 mm clear of the housing lip. Checks thin walls, open edges, clashes. `blender -b work/strip21.blend -P scripts/strip22.py -- work/strip22.blend` |
| `strip23.py` | strip23, on strip22: the coil holder in the fan housing (two cradles) cut away, and the lid's two rails sticking 6.4 mm out in front cut off. `blender -b work/strip22.blend -P scripts/strip23.py -- work/strip23.blend`. |
| `strip24.py` | strip24, on strip23: one dovetail latch instead of the two T-rails (prints without support), the housing's and lid's end walls 2 mm thicker inwards, a shorter, simpler fan (5 blades, 3 discs, a boss each end, 2.1 bore for a 2 mm rod; rod holes 2.3; gear 6 bored 2.0, the shaft now fan_shaft_2_mm), the motor box top 1.0 over the motor (the other 0.5 off), a plain-box glycerine tank (Marcelo's shape: flat walls, rim at 5.0, one floor on the tunnel panel, no notches, feed hole closed; cylinder head bosses under its back end cut to -4.7), faces in empty material slots moved to the part's colour. `blender -b work/strip23.blend -P scripts/strip24.py -- work/strip24.blend`. The next change is `strip25.py`, on strip24 |
| `strip25.py` | strip24 -> strip25: air tunnel and motor box joined as one piece (motor_box), floor shaved under the coil, panel to the V end's back, front wings off, motor wall 2 mm with a ring round the boss hole, legs joined into two bars. `blender -b work/strip24.blend -P scripts/strip25.py -- work/strip25.blend` |
| `strip26.py` | strip25 -> strip26: motor_box only. Flat underside over the motor from end to end (the motor could not slide in from the back), bump behind the motor 3 times higher. `blender -b work/strip25.blend -P scripts/strip26.py -- work/strip26.blend` |
| `strip27.py` | strip26 -> strip27: gears 3 and 6 swapped (10T on the motor, 8T on the fan): motor up 0.5, gear 4's pin up 1.0, fan and lid up 0.48, bump moved back for the 25 mm motor, bar 11 solid and 6.5 long, pin holes 16, 17 and 47 only 2 mm deep, drill-yourself holes filled. The block needs a rescan for its notch (shape.py). `blender -b work/strip26.blend -P scripts/strip27.py -- work/strip27.blend` |
| `checkstl.py` | every STL of a run closed? (run by `run.sh`; also `blender -b -P scripts/checkstl.py -- <out>`) |
| `contacts.py` | lists which parts touch which, and which have a gap |
| `colours.py` | the print colour of each part, applied as materials and collections. Edit `COLOUR` to change one. `ENGINE` is the scanned parts; the designed ones are added after it |
| `stlout.py` | writes an STL centred on its own middle. The only script that writes STLs (a test checks it) |
| `blendio.py` | loads a part back to its place in the engine (`load_part`), and sets the view a `.blend` opens with (`frame_view`) |

## Tests

`tests/test_pipeline.py`, run in Blender from `Models/Engine`, a few seconds:
`/Applications/Blender.app/Contents/MacOS/Blender -b -P tests/test_pipeline.py`. Small made-up meshes: the STL
check, centred STLs, colours, `strip_to_run.py` (engine parts to the source, designed parts written closed and
under their own name, unchanged parts reused unless in `RESCAN`), `shape.clear()` (`CLEAR_BOXES`), and that no script but `stlout.py` writes STLs. Run them after
changing any script here.

## Archive (`archive/`): scripts that only run on older files

| Folder | What |
| --- | --- |
| `archive/v1-v4/` | v1-v4: `build.sh` (from the downloaded model, `build1-6.py`, `export.py`) and the view/section helpers; v4's `extract.py`, `partviews.py` |
| `archive/v5/` | v5's source preparation: `prepare.py` (merge, split, rename into `source/engine-parts.blend`), its helpers `parts.py`, `recover.py` (pieces deleted in the hand simplification, from `source/engine.usdz`) |
| `archive/v6/` | `name.py`: names Marcelo's strip10 pieces and colours them, saving strip11 |
| `archive/strip12-17/` | the steps that built strip13-17, each on the strip before it: `gear_drive.py` (strip12 gear drive), `place_gears.py` (strip13), `cut_holes.py` (strip14 head holes), `motor_box.py` (strip15 motor box; `OWN_GEARS=1` for Marcelo's gears), `turbo.py` (strip16-17: smoke fan, housing and lid, his gears, gear plate, rails; gear 6 10T). Usage lines are at the top of each |

## Sources

| File | Version |
| --- | --- |
| `source/engine-parts.blend` | v5 |
| `source/engine-simplified-v6.blend` | v6 (copy of strip11, first version) |
| `source/engine-simplified-v7.blend` | v7 (Marcelo's strip11, better quality, middle removed) |
| `source/engine-simplified-v8.blend` | v8 (strip14: 10 cm, head with 8 holes; the motor, gears, rod and pin and the `Cylinder` cutter left out) |
| `source/engine-simplified-v9.blend` | v9 (strip18's engine parts, made by `strip_to_run.py`; the designed parts are not in it) |
| `source/engine-simplified-v10.blend` | v10 (strip21's engine parts, as v9) |
