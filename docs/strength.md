# Servo choice, size and strength

Part of [DUM-ET](../README.md). Design only: nothing is bought, built or tested.

From the top folder, run `python3 flat_walk.py`; `--check` tests it (5 of 5 pass). 1.0 is the limit, already only 40 % of the servo's claimed stall strength. The tightest joint counts.

| Case | Margin |
|---|---|
| Walking with its camera head and no load, three feet down | 1.33 |
| 1 lb on top | 1.19 |
| 2 lb on top | 1.08 (1.35 lifting one foot at a time) |
| Servos give only 73 % of the claim, empty | **0.97, just under the limit** |
| The same with 2 lb, one foot at a time | **0.98, just under the limit** |
| Robot 1.5 lb heavier than planned, empty | 1.13 |
| Cheaper Waveshare ST3215 servos, empty | **0.86, under the limit** |

- **Smaller is stronger here:** at the old size the same servos would fail. Strong enough motors for that size are what cost thousands.
- **Legs at 30 degrees:** front and rear legs point outwards and the feet sit a little inside the knees. That shares the work between thigh and knee.
- **Movement:** a 2 in step with the foot lifted 1 in stays inside the joint limits. No parts touched, moving each joint alone in 13 steps and in ten combined poses with the head turned and the camera tilted. That is a quick look, not an exact check.
