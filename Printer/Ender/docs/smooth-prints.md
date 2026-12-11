# Smoother prints

![Print finishes, simulated](print-finishes.png)

The picture is simulated, not photos. Orange boxes are today's settings. How bad the "now" walls and tops look is a guess.

## What to change

| Rough spot | Fix | Cost |
| --- | --- | --- |
| Steps on slopes and curves | Layer height 0.16 mm (now 0.28) | Engine grey plate: about 17 hours instead of 10 |
| Uneven flat tops | Cura: Monotonic Top/Bottom Order (now off) | Almost none |
| Lines on flat tops | Cura: Enable Ironing (now off) | Slower |
| Rough undersides | Cura: Enable Support Interface (our sliced plate has none) | Supports are harder to remove |
| Ripples near corners | Lower acceleration: 1000 (now 3000; Cura's Ender 3 profile uses 500) | A bit slower |
| Bulged corners and blobs | Set pressure advance (now 0) and calibrate flow (looks like the default) | One calibration session |
| Anything left | Sand 200 then 400 grit, filler primer, paint | Your time |

## Order to try

1. 0.16 mm layers, monotonic order and support interface.
2. Lower acceleration. Klipper command: `SET_VELOCITY_LIMIT ACCEL=1000` (lasts until Klipper restarts).
3. Pressure advance and flow calibration.
4. Ironing, only for parts with big flat tops.
