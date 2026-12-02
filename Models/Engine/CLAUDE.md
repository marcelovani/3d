# Engine — 3D-printable model engine

Side project: a downloaded car-engine model turned into a 15 cm printable engine. An N20 motor turns the
flywheel, a rubber-band belt drives the fan, and a DIY e-cig smoke system (still to come) blows smoke out
through the exhaust manifold.

- **Read `NOTES.md` first.** It has the goal, decisions, parts list with links, part map, version history,
  and how to rebuild.
- **Record every step in `NOTES.md` as you go.** Marcelo wants to be able to redo everything from scratch
  in another session.
- **How to run, and what every script does: `scripts/v5/README.md`.** v5 onwards (current: v7) is built
  with `scripts/v5/run.sh`. Keep that README current whenever a script, option or output changes, in the
  same change. Marcelo wants everything findable in the repo later.
- Versions 1–4 were built with `./build.sh` and the scripts at the top of `scripts/` (see `NOTES.md`).
- Each version has its own `output/vN/` and a version section in `NOTES.md`.
- Scratch files go in the session scratchpad, never in other projects.
