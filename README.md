# com-vision-iot-research

204490 course project: research on computer vision and IoT.

## Topic

Camera-based detection of occupied parking slots, using a scarce labeled dataset, few-shot learning and video frame sampling. See `docs/proposal/scope.md`.

## Structure

```
.
├── docs/            Proposal, report, slides, figures
├── literature/      Paper notes (notes/), PDFs (papers/, untracked), references.bib
├── data/            raw/ -> interim/ -> processed/, plus external/ (all contents untracked)
├── notebooks/       Exploration and analysis notebooks
├── src/
│   ├── vision/      sampling/ (video -> frames), slots/ (slot ROIs, crops), fewshot/,
│   │                datasets/, models/, training/, inference/
│   ├── iot/         sensors/, protocols/ (MQTT, HTTP, ...), edge/
│   ├── pipeline/    End-to-end glue: capture -> inference -> publish
│   └── utils/       Shared helpers (logging, config, metrics)
├── firmware/        Device code (ESP32, Arduino, Raspberry Pi, ...)
├── hardware/        schematics/ and bom/ (bill of materials)
├── configs/         Experiment and deployment configs (YAML)
├── experiments/     runs/ (untracked logs), results/ (tracked summaries, tables)
├── models/          checkpoints/ and exported/ (ONNX, TFLite), untracked
├── deploy/          Docker, edge deployment scripts
├── scripts/         One-off CLI scripts (download data, train, benchmark)
├── tools/           labeler/ (browser tool: slot boxes and occupancy labels)
└── tests/           Unit and integration tests
```

## Conventions

- Large files (data, weights, PDFs, run logs) are git-ignored. Record how to obtain them in the folder's README or in `scripts/`.
- Keep final numbers in `experiments/results/`, not in notebooks only.
- Put every cited paper in `literature/references.bib`.
- Keep vision code independent from IoT code. Join them in `src/pipeline/`.

## Getting started

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_prototype.py        # render -> slot crops -> few-shot -> results table
python scripts/run_video_prototype.py  # video-model arms vs image baselines (torch for r18/r3d18 arms)
pytest
```

## Live loop

```bash
python -m src.pipeline.calibrate --clip data/interim/sim/train        # few-shot prototypes -> models/checkpoints/prototypes.npz
python scripts/replay_sim.py                                          # replay the sim test clip as a stream and score it
python scripts/replay_sim.py --scene simulation/scenes/lot_drive.yaml # same, with cars driving in and out
python -m src.pipeline.live --source data/interim/sim/test/clip.mp4 --out live.mp4 --events events.jsonl
```

A real camera (index or `rtsp://` URL) needs its own `slots.json` and a few labeled frames. The saved prototypes
carry the sim's slot ROIs and a 640x360 size check, so a real feed is refused until you calibrate it.
To draw the ROIs and label frames, use the labeling tool below.

Events are JSON lines (`{"t", "frame", "slot", "state", "kind"}`), printed and/or written to `--events`.
`--mqtt host[:port]` publishes them to `<topic>/<slot>` (needs `paho-mqtt`; written but not tested here).
`opencv-python-headless` has no window, so write an annotated video with `--out` and open it in a player.

## Labeling tool

`tools/labeler/index.html` draws slot boxes and labels frames. Open it in a browser. It needs no server.

```bash
mkdir -p data/interim/frames/cam1
ffmpeg -i data/interim/cam1/clip.mp4 -fps_mode passthrough -start_number 0 -q:v 3 data/interim/frames/cam1/%06d.jpg
xdg-open tools/labeler/index.html
```

1. Press **Open frames** and choose **all** frame images (Ctrl+A in the file dialog).
2. Draw one box per slot.
3. Press `S` (Edit status). Click a slot, or press its number, when its state changes. The state holds for later frames.
4. Save `slots.json` and `labels.csv`. Move both next to `clip.mp4`.
5. Run `python -m src.pipeline.calibrate --clip data/interim/cam1`.

Press `?` in the tool for all keyboard shortcuts (frames, tools, zoom, pan).

The tool does not save your work. To continue later, load the frames, then load both saved files.

## Disk budget

The dev machine has little free disk. `src/utils/budget.py` aborts writes that break these limits:

| Folder | Max |
|---|---|
| `.venv/` | 1.5 GB |
| `data/` | 0.5 GB |
| `models/` | 0.3 GB |
| `experiments/` | 0.1 GB |
| Free disk that must remain | 2 GB |

Check with `python -m src.utils.budget`. Change the limits in that file.
