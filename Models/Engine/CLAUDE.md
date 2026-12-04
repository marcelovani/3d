# Engine — 3D-printable model engine

Side project: a downloaded car-engine model turned into a 15 cm printable engine. An N20 motor turns the
flywheel, a rubber-band belt drives the fan, and a DIY e-cig smoke system (still to come) blows smoke out
through the exhaust manifold.

- **Read `NOTES.md` first.** It has the goal, decisions, parts list with links, part map, version history,
  and how to rebuild.
- **Record every step in `NOTES.md` as you go.** Marcelo wants to be able to redo everything from scratch
  in another session.
- **How to run, and what every script does: `scripts/README.md`.** The current model (strip18 onwards, v9) is
  built with `scripts/run.sh`. Keep that README current whenever a script, option or output changes, in the
  same change. Marcelo wants everything findable in the repo later.
- **STLs come only from `scripts/run.sh`.** The engine's own parts in any `.blend` (strip files,
  `source/`) are open surfaces; only `scan.py` (run by `run.sh`) turns them into printable solids. Never
  export them with `stl_export` or a new script. To print from a strip file: `scripts/strip_to_run.py`
  (engine parts to a source, unchanged parts reuse the last scan, designed parts copied as they are), then
  `run.sh`. It ends with `checkstl.py`; a file with holes stops the run. Hand over nothing it flags
  (2026-12-04: strip18's STLs went out with holes because this was skipped).
- **Every script in `scripts/` works with the current model.** A script that only runs on an older file goes
  to `scripts/archive/` (Marcelo 2026-12-04). A new model change is a new script on the latest strip
  (`strip19.py` on strip18, ...), not an edit to an archived one.
- **Run the tests after changing any script:** `/Applications/Blender.app/Contents/MacOS/Blender -b -P
  tests/test_pipeline.py`. Add a test for every mistake found, so it can't come back.
- Versions 1–4 were built with `scripts/archive/v1-v4/build.sh` (see `NOTES.md`).
- Each version has its own `output/vN/` and a version section in `NOTES.md`.
- Scratch files go in the session scratchpad, never in other projects.
