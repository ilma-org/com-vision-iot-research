# Slide Notes — Expected Outcomes, Benefits and Research Scope

Draft v0.2, 2026-12-20. Follows the flashcard format of [`docs/slides/research-proposal.md`](../slides/research-proposal.md): bold bullets go on the slide, *Cue* lines are what to say. Source text: [`draft.md`](draft.md) (v0.7).

> Slides 3 and 4 below are written to replace the two "Pending" placeholders in `research-proposal.md`. Each is split into parts so that no single slide is crowded. Use one part per slide, or merge parts if slide count is limited.

---

## Slide 3: Expected Outcomes and Benefits (ผลลัพธ์และประโยชน์ที่คาดว่าจะได้รับ)

### 3A. Core outcomes

- **Pipeline:** fixed camera → slot crops → few-shot classifier → occupied / empty.
- **Labels vs. accuracy:** K = 1, 2, 4, 8 labeled pictures per camera.
  - Target *(tentative)*: ≥ 90% balanced accuracy and macro-F1 — real daytime video, ≤ 8 random pictures, best model.
- **Which pictures to label (frame sampling):** uniform, diversity-based, change-based vs. random.
  - Target *(tentative)*: at K = 2 and 4, at least one strategy beats random by more than the trial-to-trial spread.
- *Cue (say next):* "Our three core results are a working pipeline, a curve showing how balanced accuracy changes from one to eight labeled pictures, and a comparison of which pictures are worth labeling. Here, frame sampling means choosing which pictures get labeled."
- *Cue (say next):* "Daytime means clock hours, about 8 to 5, set after the first recording. We use balanced accuracy because a nearly empty lot scores high plain accuracy by always answering 'empty'. We show that majority-class score alongside."

### 3B. Secondary outcomes

- **Models:** handcrafted features vs. ResNet-18 vs. 3D video model — accuracy vs. cost.
- **IoT prototype:** ESP32 camera streams to a PC; the PC publishes slot state changes as events.
- **On-device (if time allows):** handcrafted classifier or small quantized CNN on the ESP32.
- **Time of day:** day / dusk / night reported; no night target.
- *Cue (say next):* "Beyond the core, we compare small and heavy models and build an ESP32 camera prototype. By default the video is processed on a PC, which sends out only state-change events. ResNet-18 and the 3D model stay on the PC."
- *Cue (say next):* "We report results across a full day. We do not promise night-time accuracy; we report where the method works and where it fails."

### 3C. Expected benefits

- **Less labeling work:** a new lot can be set up by drawing slot regions once and labeling a handful of pictures.
- **Potentially lower hardware cost:** one camera can cover many slots (not evaluated).
- **Practical guidance:** how many pictures to label, which ones, and which model is enough.
- **Academic contribution:** evidence on 1–8 labeled pictures, on which pictures to choose, and on few-shot behaviour across day and night, tested on continuous video.
- **Basis for future work:** several cameras or parking lots in one IoT network.
- *Cue (say next):* "The main benefit is that a new parking lot can be put into service with very little labeling. The study also gives practical guidance that others can reuse, and it is a base for connecting several lots later."
- *Cue (if asked about novelty):* "Among the works we reviewed, label-reduction studies for parking still use hundreds of labeled slot images. The closest one reports about 97% with as few as 256. None of them compares ways of choosing which images to label."

---

## Slide 4: Research Scope (ขอบเขตการวิจัย)

### 4A. What the study covers *(numbers tentative)*

- **Task:** each slot is occupied or empty, from one fixed camera.
- **Learning:** few-shot, K = 1, 2, 4, 8 labeled pictures per camera; pretrained or handcrafted features.
- **Frame sampling:** choosing the K pictures to label. Run-time frame skipping is fixed, not studied.
- **Data:** label pictures every 15–60 min, day and night, over 2–3 days; test on 18–24 h of 5–10 fps video from another day.
- **Hardware:** ESP32 camera, about 480p, over local Wi-Fi to a PC that runs the model.
- **Evaluation:** balanced accuracy and macro-F1 against a majority-class baseline; false events, missed transitions, latency (replay time, no target); model size and time per frame.
- *Cue (say next):* "We label a few pictures taken 15 to 60 minutes apart, and test on continuous video from a different day, so near-duplicate images cannot leak between training and test. Prior work found that kind of leak inflates results."
- *Cue (say next):* "The model runs on a PC by default. All reported results come from recorded video replayed as a stream; a live demonstration is a bonus. The simulator is used only to verify the pipeline."

### 4B. Out of scope

- **Sensor vs. camera comparison**
- **Public datasets and detector-based baselines**
- **Training on simulation for real footage (sim-to-real)**
- **Frame skipping as a studied variable; end-to-end network latency**
- **Moving or multiple cameras, multiple parking lots**
- **Licence plates, vehicle tracking, vehicle type**
- **Mobile app, dashboard, payment, reservation**
- **Guaranteed night-time or bad-weather performance**
- *Cue (say next):* "To keep one clear goal, we leave these out. Night-time is in our data and we report it, but we do not guarantee it works."
- *Cue (if asked about privacy):* "Recording needs the site owner's permission, which we still have to obtain. The footage is stored privately and we do not plan to release it publicly."

---

## Presenter notes (do not put on slides)

### Wording rules

- **Tentative numbers:** say "tentative" aloud with the 90% target. It applies to real daytime video only, with pictures chosen at random, for the best model.
- **Simulation results:** do not quote them as findings. If asked, say early simulation runs only confirmed that the pipeline works.
- **On-device wording:** do not say the model "runs on the ESP32" or that the camera "outputs events". The camera streams to a PC; on-device is attempted for the handcrafted classifier or a small quantized CNN if time allows.
- **Units:** say "labeled pictures" for what we label and "slot labels" for the per-slot count. Keep "labeled samples" only when quoting the prior work.
- **Citations:** dos Santos et al. (BRACIS 2025) is in `literature/references.bib` (`dossantos2025generative`). Only its abstract figure ("as few as 256 labeled samples", about 97%) is confirmed. Do not quote "64" until someone checks the full text.

### Terms, if someone asks

- **Few-shot:** learning from a handful of labeled examples instead of a large training set.
- **Balanced accuracy:** the average of the accuracy on occupied slots and the accuracy on empty slots, so the larger class cannot dominate.
- **Macro-F1:** the F1-score computed for each class separately, then averaged.
- **Majority-class baseline:** always answering whichever state is more common.
- **Frozen ResNet-18:** a pretrained image network used as it is, with no further training.
- **3D video model:** a network that takes a short clip as input instead of one image.
- **Diversity-based selection:** choose pictures that look most different from each other.
- **Change-based selection:** choose pictures where the slot regions changed most since the previous picture. It looks at the slots only, so a change in overall lighting does not trigger it.
- **False state-change event / missed transition:** the system reports a change that did not happen / fails to report one that did.

### Likely questions and answers

1. **Is 8 pictures really fewer labels than prior work?** Eight pictures of a lot with N slots give 8 × N slot labels, and we report both counts. We do not claim fewer slot labels. Our claim is about how few pictures need labeling and which ones to choose. The comparison is by label count only, because the datasets differ.
2. **How do you use a 3D video model with still pictures?** Each capture is a short burst of about 8 frames, labeled once. The middle frame is the picture.
3. **Do the selection strategies use the labels?** No. They use image content and capture time only.
4. **What if the chosen pictures are all empty, for example at night?** The classifier can then only answer "empty". Those trials are kept and scored as they are, and we report how often it happens.
5. **Why is K = 1 not compared across strategies?** With one picture, every strategy amounts to picking one at random.
6. **Why 90%?** It is a placeholder, to be revised after the first real-data runs.
7. **How will you label 18–24 hours of test video?** Only a subset is labeled by hand, including when vehicles arrive and leave. The labeling tool and the rule for when a slot counts as occupied still have to be made.
8. **Why an ESP32 if the model runs on a PC?** It is a low-cost camera, and it lets us test whether the smallest model can run on the device itself.
9. **Where will you record, and how many slots?** Not decided yet, and the site owner's permission is still needed.
10. **Why not test on PKLot or CNRPark+EXT?** We want to validate flexible onboarding of a pretrained model onto any newly installed fixed camera angle on continuous 5–10 fps day/night video. Public sets use fixed-viewpoint still snapshots taken minutes apart, and PKLot has no night images.
11. **Which few-shot classifier exactly?** Training-free few-shot prototype classifier (nearest class mean with cosine similarity on L2-normalized embeddings, matching `src/vision/fewshot/prototype.py`).

---

## Note for the owners of slides 0, 1 and 2 *(Resolved 2026-12-20)*

> **Resolved:** All eight alignment edits below and the literature-review items have been merged into [`docs/slides/research-proposal.md`](../slides/research-proposal.md) and [`docs/slides/literature-review.md`](../slides/literature-review.md). Kept below for traceability.

Written 2026-12-20. Slides 0–2 in [`docs/slides/research-proposal.md`](../slides/research-proposal.md) were written before the decisions now recorded in [`docs/proposal/scope.md`](../proposal/scope.md) and [`draft.md`](draft.md). If they are presented unchanged before slides 3 and 4, the audience will hear two different versions of the project in eight places.

The suggested wording below is a starting point. Change it as you see fit, but keep the facts the same as `scope.md`.

### What changed since slides 0–2 were written

- **Labeled data:** separate pictures captured every 15–60 minutes, day and night, over 2–3 days. They are not frames picked out of the test video.
- **Test data:** continuous video at 5–10 fps for 18–24 hours, recorded on a different day.
- **Frame sampling:** means choosing which K pictures to label. Frame skipping at run time is a fixed setting, not something we study.
- **Hardware:** an ESP32 camera streams to a PC, which runs the model. Running on the ESP32 itself is tried only with the handcrafted classifier or a small quantized CNN, if time allows.
- **Evaluation:** offline, on recorded video replayed as a stream. A live demonstration is a bonus.
- **Metrics:** balanced accuracy and macro-F1, next to a majority-class baseline.

### The eight places to change

#### 1. Slide 0 — title

- **Now:** four title candidates, none of which is the title in use.
- **Change to:** "Camera-Based Parking Slot Occupancy Detection under Scarce Labeled Data Using Few-Shot and Frame Sampling". Add a Thai version.

#### 2. Slide 1, "Why This Research" — event-driven claim

- **Now:** "Connect vision to **event-driven IoT** (publish state changes only, not raw video streams)."
- **Problem:** by default the ESP32 streams video to the PC.
- **Suggested:** "Connect vision to **event-driven IoT**: the system reports slot state changes, not per-frame results."

#### 3. Slide 1, "Research Gap" — which frames

- **Now:** "how **video frame sampling** (which $K$ frames to label and process) paired with **training-free few-shot prototypes** performs on continuous fixed-camera video."
- **Problem:** only labeling is studied, not processing.
- **Suggested:** "how **frame sampling** (which $K$ pictures to label) paired with **training-free few-shot prototypes** performs when tested on continuous fixed-camera video."

#### 4. Slide 1, "Research Gap" — cue

- **Now:** "if we only label 1 to 8 frames from a video stream, which frames actually matter?"
- **Problem:** the labeled pictures are captured separately, 15–60 minutes apart, on other days.
- **Suggested:** "if we only label 1 to 8 pictures of a parking lot, which pictures actually matter?"

#### 5. Slide 1, "Limitations of Prior Work" — data-hungry and heavy for IoT

- **Now:** "standard CNN/YOLO approaches require thousands of labeled images per camera" and "running deep models on every video frame wastes compute and causes output flicker."
- **Problem:** the literature review reports label-reduction work using tens to about a thousand slot images, so "thousands per camera" is too strong. The compute point suggests we study frame skipping, which we do not.
- **Suggested:** "standard approaches need hundreds to thousands of labeled slot images for each new camera" and "per-frame predictions flicker; results need to be stabilised over time."

#### 6. Slide 2, objective 1 — strategies and metrics

- **Now:** "Evaluate few-shot accuracy and F1 across ultra-low budgets ($K = 1, 2, 4, 8$ labeled frames) and sampling strategies (`consecutive`, `uniform`, `diverse`, `change`)."
- **Problem:** pictures are 15–60 minutes apart, so "consecutive" no longer applies; random selection is now the baseline; the metrics changed.
- **Suggested:** "Evaluate balanced accuracy and macro-F1 across ultra-low budgets ($K = 1, 2, 4, 8$ labeled pictures per camera) and selection strategies (`uniform`, `diverse`, `change`) against a `random` baseline."

#### 7. Slide 2, objective 2 — lightweight / edge-ready

- **Now:** "Compare lightweight feature extractors (handcrafted HSV+HOG, frozen 2D `ResNet-18`) against heavier 3D video models (`R3D-18`)" and the cue "Check whether a small image model with frame sampling is sufficient for embedded/IoT deployment".
- **Problem:** ResNet-18 runs on the PC only. Only the handcrafted classifier, or a small quantized CNN, is a candidate for the ESP32.
- **Suggested:** "Compare feature extractors (handcrafted HSV+HOG, frozen 2D `ResNet-18`, 3D video model `R3D-18`) on accuracy vs. compute cost, and test whether the smallest one can run on an ESP32." Cue: "Check whether a small model is accurate enough, and whether the smallest can run on the camera device itself."

#### 8. Slide 2, objective 3 — live pipeline and frame skipping

- **Now:** "Stress-test the live event pipeline (`FrameGate` + temporal majority voting -> JSONL / MQTT) under lighting drift, shadows, and vehicles driving in/out" and the cue "Identify where fixed IoT cameras and frame-skipping cause false alerts or delay".
- **Problem:** evaluation is on replayed recordings, not live, and frame skipping is a fixed setting.
- **Suggested:** "Evaluate the event pipeline (temporal majority voting -> JSONL / MQTT) on 18–24 hours of recorded video, across day and night and with vehicles driving in/out." Cue: "Find where the system raises false events or reacts late across a full day, and how much temporal voting stabilises it."
- The metric line ("online accuracy, false-event flicker, missed transitions, and detection latency") can stay.

### Presenter guardrails

- **"Embedded wording"** names Raspberry Pi / Jetson. The device is now an ESP32. Suggested: "Do not say a model runs on the ESP32 unless that has been measured. ResNet-18 and the 3D model run on the PC."
- The other three guardrails (sensor comparison, simulation results, citations) still hold.

### Also for the literature review (PR #1)

- It gives the label budget as "frames per class"; the proposal uses pictures per camera, with the slot-label count reported alongside.
- Its gap 2 and "how our project differs" assume video is the source of labeled frames.
- Its gap 3 treats on-device inference as given; it is now "if time allows".
- It says about 5 fps; the proposal says 5–10 fps.
- The dos Santos et al. range of 64 to 1,024 labeled slot images could not be confirmed from the full text; only the abstract figure ("as few as 256 labeled samples") was.
