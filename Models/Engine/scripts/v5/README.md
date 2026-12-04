# Engine scripts (v5 onwards)

How the printable engine is made from a source `.blend`, what every script does, and how to run it.
The history of decisions, and why, is in [`../../NOTES.md`](../../NOTES.md) (one section per version and step).

All scripts run in Blender 5.3 headless (`/Applications/Blender.app/Contents/MacOS/Blender -b ...`), from
`Models/Engine`. Sizes are in mm. Output folders are git-ignored; they are rebuilt from the source.

## Quick start

```bash
# the current version (v8): strip14, 10 cm, at the source's own size
MM_PER_UNIT=1000 SRC=source/engine-simplified-v8.blend NO_FIT=1 scripts/v5/run.sh output/v8

# v7: Marcelo's strip11, stretched to 150 mm, metal pins instead of printed pins
SRC=source/engine-simplified-v7.blend NO_FIT=1 scripts/v5/run.sh output/v7

# the same, plus the print structure preview (supports drawn in Blender, grams per plate)
SRC=source/engine-simplified-v7.blend NO_FIT=1 scripts/v5/run.sh output/v7 include_structure=true support=normal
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
2. **`shape.py`** (called by `scan.py`, block only), in voxels before meshing:
   - the crankcase gets a plain inside 2 mm thick. It's open at the top and bottom and only widens going up,
     so it needs no supports inside;
   - walls are measured across and up and down, so no slits are cut through them;
   - the pulley pin axes are kept solid;
   - every loose piece the hollowing cuts off is dropped. One of 0.5 cm³ or more prints a `WARNING` with
     its size and place: the source probably needs fixing there;
   - the alternator is filled solid inside its can, and sealed holes are filled.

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
8. **`structure.py`** (only with `include_structure=true`): slices each plate with Cura's own engine and draws
   what it prints besides the parts. See below.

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
| `prepare.py` | v5 only: merges, splits and renames the pieces of the simplified source into parts (`source/engine-parts.blend`) |
| `parts.py` | helpers for `prepare.py` and later versions: join, split, snap, bridge, rehome loose bits, attach recovered pieces, bolt to pin |
| `recover.py` | recovers pieces deleted in the hand simplification from the original `source/engine.usdz` |
| `contacts.py` | lists which parts touch which, and which have a gap |
| `colours.py` | the print colour of each part, applied as materials and collections. Edit `COLOUR` to change one |
| `stlout.py` | writes an STL centred on its own middle |
| `blendio.py` | loads a part back to its place in the engine (`load_part`), and sets the view a `.blend` opens with (`frame_view`) |
| `../v6/name.py` | v6: names Marcelo's strip10 pieces and colours them, saving strip11 |
| `../v8/gear_drive.py` | strip12: the motor-to-crank gear drive (two pairs on a middle pin, 9:1), placed from the motor, crank pulley and flywheel. Writes `<out>.blend` and `.obj` to import into strip12. Set `MODULE`, teeth, widths and bores to the real gears. `blender -b work/strip12.blend -P scripts/v8/gear_drive.py -- work/gear-drive` |
| `../v8/place_gears.py` | moves the `Gears` collection (motor, 4 gears, rod, pin) into place (motor set by MOTOR_DIST, MOTOR_ANGLE, MOTOR_TIP_X, PIN_SIDE), cuts the rod to length so the motor drives the crank, checks nothing cuts into the engine, and saves a copy. `blender -b work/strip12.blend -P scripts/v8/place_gears.py -- work/strip13.blend` |
| `../v8/cut_holes.py` | cuts the `hole1`..`hole8` objects out of `cylinder_head` and saves a copy. The head isn't a closed solid, so each hole is cut from a small patch around it (Exact hole-tolerant, then Float, then Exact), welded back, and checked with rays. `blender -b work/strip13.blend -P scripts/v8/cut_holes.py -- work/strip14.blend` |
| `../v8/motor_box.py` | strip15: moves the gears and motor, builds the drop-in motor box (collection `Motor box`), adds a floor and 4 screw panels to the block (4 M2 screws from below) and shaves the deck bosses so the box lifts out, then checks it fits, lifts out clear, and that the screw holes line up. `blender -b work/strip14.blend -P scripts/v8/motor_box.py -- work/strip15.blend` With `OWN_GEARS=1` the motor goes 3 mm higher for Marcelo's own 38T+8T and 38T, 15 wide as measured. |
| `../v8/turbo.py` | strip16: the smoke fan. A cross-flow fan in a housing inside the head, driven by Marcelo's own gears (collection `Turbo`): motor 8T -> 32T idler -> 10T on the fan, and motor 8T -> 38T+8T -> 38T on the crank (22.6:1). A glycerine tank under the oil cap with a chimney up into its neck. Also removes the motor box's bar over the gears, raises its front plate for the idler pin, notches the head's rim for the idler, and cuts the head floor out so the housing sits on the motor box, keyed by its two pads and held by two M2 screws up through a tab on the box's back end. Deletes the `Unused` collection. Prints any clash. Input is motor_box.py run with `OWN_GEARS=1` (see NOTES). `blender -b work/strip15-own.blend -P scripts/v8/turbo.py -- work/strip17.blend` |
| `../v8/strip18.py` | strip18: run on Marcelo's re-saved strip17 (parts grouped by plate). Closes the gear plate's pin holes into pots (2 mm out of the front face, open on the gear side only), joins gear_4_spacer into the gear plate, starts the pins at the pot floors, and sets print colours (motor_box, fan housing and lid, gear plate black; fan red). Prints clashes and lifts the gear plate. `blender -b work/strip17.blend -P scripts/v8/strip18.py -- work/strip18.blend` |
| `../v8/export_strip.py` | Exports every printed part of a strip file (meshes outside the 'Not printed' collections) as a centred STL, one folder per print colour (`black/`, `red/`, `grey/`), and prints each part's size and open edges. `blender -b work/strip18.blend -P scripts/v8/export_strip.py -- output/strip18` |

## Sources

| File | Version |
| --- | --- |
| `source/engine-parts.blend` | v5 |
| `source/engine-simplified-v6.blend` | v6 (copy of strip11, first version) |
| `source/engine-simplified-v7.blend` | v7 (Marcelo's strip11, better quality, middle removed) |
| `source/engine-simplified-v8.blend` | v8 (strip14: 10 cm, head with 8 holes; the motor, gears, rod and pin and the `Cylinder` cutter left out) |
