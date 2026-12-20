# Expected Outcomes, Benefits and Research Scope

**Research title:** Camera-Based Parking Slot Occupancy Detection under Scarce Labeled Data Using Few-Shot and Frame Sampling

> Draft v0.7, 2026-12-20. The project has just started, so every figure and choice marked *(tentative)* may change as the work progresses. Items still to be confirmed are listed at the end.

---

## 1. Expected Outcomes

Outcomes 1–3 are the core research results. Outcomes 4–7 are secondary and support them.

In this study, *frame sampling* means choosing which K frames, captured from the camera every 15 to 60 minutes, are labeled. Other terms: a *picture* is one such captured frame, kept for labeling; a *frame* without further qualification is one image of the test video; a *slot image* is the part of a picture or frame that shows one parking slot.

### Core outcomes

1. **A working parking slot occupancy detection pipeline for a fixed camera.**
   The pipeline takes video from a fixed camera, crops each parking slot, classifies it as *occupied* or *empty* with a few-shot classifier, and reports a per-slot state. Setting up a new camera requires only the slot regions and a small number of labeled pictures, with no large-scale model training.

2. **A quantified relationship between the number of labeled pictures and detection accuracy.**
   Labeled data comes from pictures captured sparsely, one every 15 to 60 minutes over 2 to 3 days *(tentative)*, while the finished system runs on a 5–10 fps video stream. Results will be reported for budgets of K = 1, 2, 4 and 8 labeled pictures per camera, showing how few are needed before performance degrades.

   One labeled picture gives a label for every slot in view, so K pictures of a lot with N slots give K × N labeled slot images. Both counts will be reported, so that results can be compared with prior work that counts slot images. The closest prior work reviewed (dos Santos et al., BRACIS 2025) reports accuracy close to 97% "using as few as 256 labeled samples" from the new parking lot, according to its abstract. The literature review draft gives its full range as 64 to 1,024 labeled slot images *(from the full text, which could not be opened to confirm)*. The comparison with prior work is by label count only, not by accuracy, because the datasets differ.

   *Target (tentative):* at least 90% balanced accuracy and macro-F1 on the hand-labeled daytime part of the real test video, for at least one model, using no more than 8 labeled pictures per camera chosen at random and averaged over trials. The plain accuracy of a majority-class baseline is reported next to it. Daytime is defined by clock hours, for example 08:00–17:00, to be adjusted after the first recording. Night-time video is evaluated and reported separately, with no fixed target, because it is not yet known how well the method works in low light. The pictures are captured around the clock, so the pool holds both day and night. Night-time results are reported for labels chosen from the whole pool and for labels chosen from daytime pictures only; the second case measures transfer from day to night.

3. **A comparison of strategies for choosing which pictures to label.**
   The sparse pictures form a pool. The study compares strategies for choosing K pictures from that pool, with random selection as the baseline:
   - **Uniform over time:** pictures spaced evenly across the capture period.
   - **Diversity-based:** pictures that look most different from each other as whole images.
   - **Change-based:** pictures taken where the content of the slot regions changed most since the previous picture, a hint that occupancy changed.
   - **Random (baseline):** pictures drawn at random.
 All strategies choose pictures from image content and capture time only, without seeing the labels. Trials vary the picture day as well as the random seed, and results are averaged over them.

   *Target (tentative):* at K = 2 and K = 4, at least one strategy outperforms random selection by more than the trial-to-trial spread, when both are run on the same trials. The size of the gain is reported for every strategy and model, with no fixed number committed in advance. K = 1 is reported but not compared, because every strategy then amounts to picking one picture at random. Early simulation runs suggest that the benefit of spreading the labeled pictures out, compared with taking consecutive frames, is larger for handcrafted features than for ResNet-18. Those runs only verify the pipeline and are not treated as findings.

### Secondary outcomes

4. **A comparison of feature extractors in terms of accuracy and computational cost.**
   Handcrafted colour and gradient features and a frozen pretrained 2D CNN (ResNet-18) are compared, with a 3D video model as a heavier reference. The 3D model takes short clips as input, so each capture is a burst of about 8 consecutive frames; the burst is labeled once and its middle frame serves as the picture. The result is a statement of whether handcrafted features or ResNet-18 is accurate enough, or whether a heavier model is needed.

5. **A prototype IoT camera system with event-based output.**
   An ESP32-based camera captures the parking lot, and the processing node publishes slot state changes as events. Two configurations are considered:
   - **Offloaded (default):** the ESP32 sends images at about 5–10 fps and about 480p directly over local Wi-Fi, and inference runs on a PC or laptop. Only events are sent beyond the PC; images stay on the local network.
   - **On-device (if time allows):** the handcrafted-feature classifier, or a small quantized CNN, runs on the ESP32 itself, so that in operation images need not leave the camera. During evaluation the video is still recorded, because it is needed for the ground truth.

   The result is an answer to whether the smallest configuration fits the ESP32's memory and runs fast enough per frame, and how its accuracy compares with ResNet-18 on the PC. Online accuracy, false state-change events, missed transitions and detection latency are measured and reported, with no fixed latency target. The effect of the temporal voting window on false events is reported as well.

   The reported results come from recorded video replayed as a stream. A live demonstration at the parking lot is a bonus if time allows.

6. **An analysis of performance across the day.**
   Because the test recording covers day and night, results will be broken down by time of day (day, dusk or dawn, night, defined by clock hours). The expected result is a clear statement of the conditions under which the method works and where it fails.

7. **A reproducible codebase and a privately held dataset.**
   A parking lot simulator that generates labeled video automatically, the source code and experiment results, and the project's own recordings with slot annotations. Simulator results are reproducible end to end. The recordings are kept private and are not promised for public release (see 3.2), so real-data results can be reproduced only with access to them.

## 2. Expected Benefits

1. **Lower labeling effort for new installations.**
   A new parking lot or camera can be put into service by labeling a handful of pictures (K × N slot labels, each a single occupied-or-empty choice on a slot region drawn once) instead of collecting and labeling a separate training set, which reduces the time and labour needed for deployment.

2. **Potentially lower hardware cost than per-slot sensors.**
   One low-cost camera can cover many slots, which can lower the hardware cost per slot compared with a sensor in every slot. This cost is not evaluated in this study.

3. **Lower downstream network load, and a path to on-device operation.**
   Event-based output means that only state changes, not video, need to travel beyond the processing node. If the smallest model runs on the ESP32, raw images need not leave the camera at all. The network load is not measured in this study.

4. **Practical guidance for practitioners.**
   The results give concrete recommendations on how many pictures to label, which ones to choose, and which feature extractor is sufficient, which others can apply when setting up a similar system.

5. **Possible benefit to drivers and parking operators.**
   Per-slot availability information could help drivers find a space faster and help operators monitor their lots, once connected to a display or application. That connection is outside this study.

6. **Academic contribution.**
   Among the works reviewed in the draft literature review, label-reduction studies for parking use from tens to about a thousand labeled slot images from the new camera, do not compare ways of choosing which images to label, and are evaluated on still images rather than continuous video. This research provides evidence on three points not found in those works: (a) how accuracy behaves when only 1 to 8 pictures (K × N slot images) are labeled, (b) which pictures to choose from a sparse pool, with evaluation on continuous 5–10 fps video that includes vehicles arriving and leaving, and (c) whether the smallest configuration can run on an ESP32-class device. *(Wording to be aligned with the literature review once it is confirmed.)*

7. **Evidence on few-shot behaviour across a full day.**
   The widely used PKLot dataset contains no night images, and the one reviewed study that includes night-time images (Yunganina Mamani et al.) trains on more than a thousand labeled images. This study reports few-shot behaviour across a full day, whether the outcome is positive or negative.

8. **A basis for future work.**
   The pipeline and findings can be extended to several cameras or several parking lots connected in one IoT network, and to other fixed-camera occupancy problems.

## 3. Research Scope

### 3.1 Content scope

- **Task:** binary classification of each parking slot as *occupied* or *empty*.
- **Camera:** a single fixed camera per scene. Slot regions are defined once per camera.
- **Learning setting:** few-shot learning with K = 1 to 8 labeled pictures per camera *(tentative)*, using pretrained or handcrafted features rather than training a large model from scratch. If the chosen pictures contain only one class, the classifier can only predict that class; such trials are kept and scored as they are, and their share is reported.
- **Frame sampling:** choosing which K pictures to label from a sparse pool, using uniform, diversity-based, change-based and random selection. During operation the pipeline may skip frames to save computation, but the skipping rule is a fixed setting, not a studied variable.
- **Models:** handcrafted colour and gradient features, a frozen pretrained ResNet-18, and a 3D video model as a heavier reference. A small quantized CNN is added only if the on-device configuration is attempted.

### 3.2 Data scope

- **Simulated data:** video rendered by the project's own parking lot simulator, used for pipeline development and verification only. Labels come from the scene, so no manual annotation is needed.
- **Own recordings, labeled pictures:** pictures of a real parking lot captured with the project's IoT camera, one every 15 to 60 minutes, day and night, over 2 to 3 days *(tentative)*. Each capture is a burst of about 8 consecutive frames, labeled once, so that the 3D video model has clips to work with. These form the pool from which the K labeled pictures are chosen, and the pool size per day is reported.
- **Own recordings, test video:** continuous video of the same lot and camera position at 5–10 fps for about 18–24 hours *(tentative)*, covering daytime, dusk or dawn, and night-time. It is recorded on a different day from the labeled pictures, so the whole collection takes about 3 to 4 days. A subset is labeled by hand for testing, including the times at which vehicles arrive and leave, which are needed to measure missed transitions and latency. A simple tool for drawing slot regions and labeling pictures, and a written rule for when a slot counts as occupied while a vehicle is entering or leaving, are part of the work; neither exists yet.
- **Data split:** labeled pictures and test video come from different days, so near-duplicate images are not shared between them. This follows prior work showing that random splits of images taken close in time inflate results. A vehicle parked in the same slot on both days can still appear in both sets; this is reported if it occurs.
- **Privacy and permission:** recording requires the site owner's permission, which has not yet been obtained. Raw footage may show licence plates and people, so it is stored privately. The dataset is not promised for public release. *(Site and number of slots to be decided.)*

### 3.3 Hardware and system scope

- **Camera device:** ESP32-based camera module, with images at about 480p and 5–10 fps *(tentative)*. Candidate boards are compared in [`iot-camera-board-comparison.md`](iot-camera-board-comparison.md).
- **Image transport:** directly from the ESP32 to a PC or laptop over local Wi-Fi. No cloud relay is used.
- **Recording:** the stream is saved on the PC as the main copy, with a microSD card on the ESP32 as a backup.
- **Inference location:** the PC or laptop by default. On the ESP32, only the handcrafted-feature classifier, or a small quantized CNN, is attempted, and only if time allows. The frozen ResNet-18 and the 3D video model run on the PC.
- **Output:** slot state-change events written to a log file, and published through a lightweight protocol such as MQTT.
- **Mode of operation:** offline evaluation on the recorded video, replayed as a stream. Live operation at the lot is a bonus, not a requirement.

### 3.4 Evaluation scope

- **Detection quality:** balanced accuracy, macro-F1 and F1 per class, for each label budget, selection strategy and model, reported next to the plain accuracy of a majority-class baseline.
- **Online behaviour:** online accuracy, number of false state-change events, missed transitions and detection latency in replay time, for several temporal voting windows.
- **Cost:** model size and processing time per frame, on the PC and, if the on-device configuration is built, on the ESP32.
- **Conditions:** a full day cycle (day, dusk or dawn, night, defined by clock hours) with natural changes in lighting and shadow, and vehicles driving in and out. Night-time is included in the data and in the evaluation, but good night-time accuracy is not a success criterion.

### 3.5 Tools

Python, OpenCV, NumPy and PyTorch (pretrained models from torchvision and timm) for vision; an ESP32 camera module with Arduino or ESP-IDF firmware (C/C++) and MQTT for the IoT side.

### 3.6 Out of scope

- Comparison between cameras and other sensor types (ultrasonic, magnetic, infrared), including their cost.
- Moving cameras, drones, or multi-camera fusion.
- Licence plate recognition, vehicle identification, vehicle tracking and vehicle type classification.
- Prediction of future parking availability.
- A user-facing application (mobile app, dashboard), payment or reservation features.
- Training on simulated data and transferring it to real footage (sim-to-real).
- Evaluation on public datasets, and detector-based baselines.
- Guaranteed night-time performance, and dedicated low-light hardware or methods (infrared illumination, image enhancement), unless time allows.
- Severe weather conditions (rain, fog), unless they happen to occur during recording.
- End-to-end latency including network transfer, unless the live set-up is built.
- Deployment across multiple parking lots; this is left as future work.

---

## Items to confirm

| Item | Current assumption |
|---|---|
| Recording site, number of slots, owner's permission | Not decided; permission not yet obtained |
| Interval between labeled pictures | 15 to 60 minutes, over 2 to 3 days, each capture a burst of about 8 frames |
| Test recording | About 18–24 hours continuous, on a different day from the labeled pictures |
| Change-based selection | Redefined on slot-region change between successive pictures; the current code compares whole frames and needs updating |
| Daytime hours for the 90% target | 08:00–17:00, to adjust after the first recording |
| Exact ESP32 board | Not decided; an ESP32-S3 board with a microSD slot is suggested in the comparison file |
| Storage for the raw recording | Roughly 9–35 GB for 24 hours, which exceeds the repo's current 0.5 GB data limit |
| Slides (objective 1) | List "consecutive" frames and K "labeled frames"; to be aligned with sparse pictures, a random baseline, and the definition of frame sampling used here |
| Slides (objective 3) | Stress-test frame skipping; here frame skipping is a fixed setting, not a studied variable |
| Slides (intro and objective 2) | Say "publish state changes only, not raw video streams", "which K frames to label and process", and call ResNet-18 "lightweight / edge-ready". Here video is streamed to the PC by default, only labeling is studied, and ResNet-18 runs on the PC only |
| Slides (presenter guardrails) | Name Raspberry Pi / Jetson as the edge hardware; the device is now an ESP32 |
| Literature review (PR #1) | Not confirmed yet. It says about 5 fps, "frames per class", and on-device inference as given; this draft says 5–10 fps, pictures per camera, and on-device only if time allows. Its gap 2 and "how our project differs" assume video is the source of labeled frames; labeled data are now sparse still pictures, so that part needs rewriting |
| dos Santos et al. label range (64 to 1,024) | From the literature review draft. Only the abstract ("as few as 256 labeled samples") was confirmed; the full text is behind the publisher's paywall |
| Numeric targets | Placeholders to revise after the first real-data runs |
