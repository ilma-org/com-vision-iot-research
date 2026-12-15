# Simulation

Synthetic data for prototyping: a 3D parking lot with a fixed camera. Low boxes stand in for cars.

```
scenes/    Scene definitions (camera pose, slot layout, textures) as YAML or JSON
scripts/   Python renderer: projects 3D boxes with OpenCV, randomizes, renders frames, writes labels
```

## Output contract

Each render writes to `--out` (for example `data/interim/sim/train`):

- `clip.mp4`: the video.
- `slots.json`: fixed slot ROIs (pixel boxes of the slot volume) and footprint polygons. The camera is fixed, so these never change.
- `labels.csv`: `frame,slot,occupied`. Labels come from the scene, so they need no manual annotation.
- `motion.csv`: `frame,slot,phase` (0 empty, 1 parked, 2 arriving, 3 leaving). Only for scenes with a `motion` section.
- `meta.json`: seed, frame count, fps.

Occupancy follows a Markov arrive/leave process and lighting drifts across the clip like a day cycle, so frame choice matters.

## Cars driving in and out

`scenes/lot.yaml`: cars appear and disappear (a slot flips state in one frame).
`scenes/lot_drive.yaml`: cars enter from the left or right, drive along an aisle lane, turn into the slot and park. They leave the same way in reverse. One car moves at a time, so none collide.

Label rule: a slot is occupied while its car is parked, and while a moving car's centre is inside the slot footprint. A car in the aisle occupies no slot.

```bash
python simulation/scripts/render.py --scene simulation/scenes/lot_drive.yaml --out data/interim/lot_drive/test --seed 1
python scripts/replay_sim.py --scene simulation/scenes/lot_drive.yaml
```

## Randomize per frame or per clip

Fix the camera pose, so slot regions stay valid. Randomize everything else:

- Which slots are occupied, and box size, color and position jitter inside the slot.
- Sun angle, light intensity and color, shadows.
- Ground texture, wear and puddles.
- Camera noise, blur and exposure.
- Optional: partial occlusion, such as trees or neighbouring boxes.

## Run

```bash
python simulation/scripts/render.py --out data/interim/sim/train --n 600 --seed 0 --preview
python scripts/run_prototype.py     # renders train and test clips if missing, then evaluates
```

Needs only numpy, opencv-python-headless and pyyaml. No GPU or 3D engine. About 40 seconds for 600 frames on the dev laptop, about 10 MB per clip.
