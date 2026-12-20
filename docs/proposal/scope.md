# Project scope

Updated 2026-12-20. The full proposal text for this part is in [`docs/expected-outcomes-benefits-and-scope/draft.md`](../expected-outcomes-benefits-and-scope/draft.md). This file is the short record of decisions.

## Goal

Detect occupied and empty parking slots from a camera, with little labeled data.

## Decisions

- **Sensor:** camera (ESP32-based camera module).
- **Task:** per-slot occupancy (occupied / empty) in a parking lot, from a single fixed camera.
- **Data constraint:** scarce labeled data. Use few-shot learning with K = 1, 2, 4 or 8 labeled pictures per camera. One labeled picture labels every slot in view, so K pictures of N slots give K × N labeled slot images. Report both counts.
- **Labeled data:** pictures captured sparsely, one every 15 to 60 minutes, day and night, over 2 to 3 days. Each capture is a burst of about 8 frames, labeled once, so that a video model has clips to work with.
- **Frame sampling:** means choosing which K pictures from that pool are labeled. Strategies: uniform over time, diversity-based, change-based (change inside the slot regions), with random selection as the baseline. Strategies do not see the labels.
- **Test data:** continuous video at 5–10 fps for about 18–24 hours, recorded on a different day from the labeled pictures. It includes night-time; good night-time accuracy is not a success criterion.
- **Models:** handcrafted colour and gradient features, a frozen pretrained ResNet-18, and a 3D video model as a heavier reference.
- **Hardware:** the ESP32 sends about 480p images at 5–10 fps directly over local Wi-Fi to a PC or laptop, which runs the model. The recording is saved on the PC, with a microSD card on the ESP32 as backup. Running on the ESP32 itself is attempted only with the handcrafted classifier or a small quantized CNN, and only if time allows.
- **Output:** slot state changes as events (log file, MQTT), not per-frame results.
- **Evaluation:** offline, on recorded video replayed as a stream. A live demonstration is a bonus. Metrics: balanced accuracy, macro-F1 and F1 per class next to a majority-class baseline; online accuracy, false events, missed transitions and latency (reported, no target).
- **Targets (tentative):** at least 90% balanced accuracy and macro-F1 on daytime test video (08:00–17:00, adjustable) with at most 8 labeled pictures; at K = 2 and K = 4, at least one strategy beats random selection by more than the trial-to-trial spread.
- **Simulation:** the synthetic 3D parking lot (`simulation/`) is used for pipeline development and verification only. Its results are not reported as findings.
- **Priority:** core results are the pipeline, the labels-versus-accuracy relationship and the strategy comparison. The model comparison, the IoT prototype, the time-of-day analysis and the dataset are secondary.
- **Privacy:** recording needs the site owner's permission, which has not been obtained yet. Raw footage is stored privately and is not promised for public release.

## Out of scope

- Sensor versus camera comparison.
- Public datasets (PKLot, CNRPark+EXT) and detector-based baselines.
- Training on simulated data and transferring to real footage (sim-to-real).
- Run-time frame skipping as a studied variable. The pipeline may skip frames, but with a fixed setting.
- Dedicated low-light hardware or methods, severe weather, multiple cameras or lots, and a user-facing application.

## Advisor guidance (from recording and notes)

- Time is enough (about 2.5 months). Core modeling could take 1–2 weeks. Keep one clear goal and no extra features.
- Define the exact input and expected output. Do not spend time on a sensor vs. camera comparison.
- Research angle: data scarcity. Highest possible accuracy with severely limited input data. Keywords: few-shot (k-shot), scarcity dataset.
- Modern deep learning (augmentation, lightweight models) works with little data.
- Two ways to take video input: (1) models that take video clips directly; (2) sample frames from clips and feed a time-series-style model that supports images.

See `literature/notes/related-work.md` for related work and its verification status.

## Working assumptions (confirm or change)

- The camera is fixed, so slot regions are defined once per camera in `configs/slots/`.
- The pipeline crops each slot and classifies the crop.
- The interval between labeled pictures (15 to 60 minutes), the number of picture days (2 to 3) and the burst length (about 8 frames) are starting values.

## Open questions

- Recording site, number of slots in view, and the site owner's permission.
- Exact ESP32 board. An ESP32-S3 camera board with a microSD slot is suggested in [`iot-camera-board-comparison.md`](../expected-outcomes-benefits-and-scope/iot-camera-board-comparison.md).
- Storage for the raw recording: roughly 9–35 GB for 24 hours, more than the repo's 0.5 GB data limit.
- A tool for drawing slot regions and labeling pictures, and a written rule for when a slot counts as occupied while a vehicle enters or leaves. Neither exists yet.
- The change-based sampler in `src/vision/sampling/samplers.py` compares whole frames; it needs changing to slot regions.
- The slides (`docs/slides/research-proposal.md`) and the literature review (PR #1) still describe labeled frames taken from video, "frames per class", ResNet-18 as edge-ready and on-device inference as given. They need aligning with the decisions above.
