# com-vision-iot-research

204490 course project: research on computer vision and IoT.

## Structure

```
.
├── docs/            Proposal, report, slides, figures
├── literature/      Paper notes (notes/), PDFs (papers/, untracked), references.bib
├── data/            raw/ -> interim/ -> processed/, plus external/ (all contents untracked)
├── notebooks/       Exploration and analysis notebooks
├── src/
│   ├── vision/      datasets/, models/, training/, inference/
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
```
