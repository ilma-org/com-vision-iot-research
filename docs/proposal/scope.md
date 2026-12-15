# Project scope

## Goal

Detect occupied and empty parking slots from a camera, with little labeled data.

## Decisions

- **Sensor:** camera.
- **Task:** per-slot occupancy (occupied / empty) in a parking lot.
- **Data constraint:** scarce labeled data. Use few-shot learning (K labeled examples per class).
- **Video handling:** sample frames from video instead of labeling or processing every frame.
- **Dataset (prototype phase):** synthetic. Build a 3D parking lot with a fixed camera and spawn low boxes as cars (`simulation/`). Labels come from the scene.

## Advisor guidance (from recording and notes)

- Time is enough (about 2.5 months). Core modeling could take 1–2 weeks. Keep one clear goal and no extra features.
- Define the exact input and expected output. Do not spend time on a sensor vs. camera comparison.
- Research angle: data scarcity. Highest possible accuracy with severely limited input data. Keywords: few-shot (k-shot), scarcity dataset.
- Modern deep learning (augmentation, lightweight models) works with little data.
- Two ways to take video input: (1) models that take video clips directly; (2) sample frames from clips and feed a time-series-style model that supports images.

See `literature/notes/related-work.md` for related work and its verification status.

## Working assumptions (confirm or change)

- The camera is fixed, so slot regions are defined once per camera in `configs/slots/`.
- The pipeline crops each slot and classifies the crop. Alternative: detect cars in the full frame and match them to slots.
- IoT side: publish slot state changes (not every frame) from an edge device to a broker such as MQTT.

## Open questions

- Real data for the final test: own recordings or a public set (PKLot, CNRPark+EXT)? How many labeled real slots per camera?
- How far do models trained on box-cars transfer to real cars (sim-to-real gap)?
- Few-shot method: prototypical network, pretrained embedding plus nearest neighbour, or fine-tuning with adapters?
- Sampling strategy: fixed interval, motion-triggered, or uncertainty-based?
- Metrics: accuracy, F1 per class, robustness to day/night, rain and shadow, and cross-camera transfer.
- Edge target: Raspberry Pi, Jetson or ESP32-CAM?
