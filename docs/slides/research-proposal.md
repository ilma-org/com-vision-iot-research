# Initial Research Proposal — Slide Notes (Flashcard Format)

> **Usage:** Bold bullets go on the slide (quick-read). *Cue* lines are speaker prompts for what to say next.
>
> **Status:** Aligned 2026-12-20 across all sections with [`docs/proposal/scope.md`](../proposal/scope.md), [`docs/expected-outcomes-benefits-and-scope/draft.md`](../expected-outcomes-benefits-and-scope/draft.md), and [`docs/slides/literature-review.md`](literature-review.md).

---

## Slide 0: Research Title (ชื่อเรื่องวิจัย)

- **EN:** Camera-Based Parking Slot Occupancy Detection under Scarce Labeled Data Using Few-Shot and Frame Sampling
- **TH:** การตรวจจับสถานะช่องจอดรถด้วยกล้องภายใต้ข้อจำกัดข้อมูลป้ายกำกับน้อยด้วยการเรียนรู้แบบฟิวช็อตและการสุ่มเลือกเฟรม

---

## Slide 1: Introduction (บทนำ)

### Background & Problem
- **Per-slot sensors:** high installation and maintenance cost per parking spot.
- **Flexible fixed camera:** one camera covers many slots -> deployable on any newly installed camera angle and scalable to a multi-lot IoT network.
- *Cue (say next):* "Existing counting systems rely on per-slot sensors that require heavy installation and maintenance. We reuse a fixed camera instead so the system can be deployed flexibly to any parking lot and connected into one network later." *(Keep under 15 seconds; do not turn into a sensor-vs-camera debate.)*

### Limitations of Prior Work
- **Data-hungry models:** standard approaches need hundreds to thousands of labeled slot images for each new camera.
- **Hard to generalize:** accuracy drops under new camera angles, shadows, and day/night lighting shifts.
- **Unstable stream outputs:** per-frame predictions flicker and need temporal stabilization.
- *Cue (say next):* "Camera-based AI already exists, but setting up each new camera angle still requires heavy manual labeling and temporal smoothing."

### Research Gap
- Label-reduction parking studies exist, **but** they still use hundreds of still slot crops and treat labeled images as already given.
- **Missing piece:** how **frame sampling** (choosing which $K$ sparse pictures to label) paired with **training-free few-shot prototypes** performs when onboarding a pretrained model to a new fixed camera angle, tested on continuous 5–10 fps day/night video.
- *Cue (say next):* "Prior few-shot work skips the selection question: if we only label 1 to 8 pictures of a new parking lot, which pictures actually matter?"

### Why This Research
- Identify the **practical limits** of scarce-label vision with a pretrained model on an IoT camera setup: how few labeled pictures and how small a model can we use before accuracy breaks?
- Connect vision to **event-driven IoT**: the processing node reports slot state changes only, not per-frame results.
- *Cue (say next):* "Before scaling across multiple parking lots, we need to understand the real-world limits of onboarding any fixed IoT camera with minimal labeling and lightweight models."

---

## Slide 2: Research Objectives (วัตถุประสงค์การวิจัย)

1. **Test Accuracy Limits under Scarce Data & Frame Sampling**
   - Evaluate **balanced accuracy and macro-F1** (next to a majority-class baseline) across ultra-low budgets ($K = 1, 2, 4, 8$ labeled pictures per camera, with $K \times N$ slot labels reported alongside) and selection strategies (`uniform`, `diverse`, `change` in slot regions) against a `random` baseline.
   - *Cue (say next):* "Find the minimum number of labeled pictures and the best selection strategy before detection accuracy drops."

2. **Evaluate Feature Extractor & Edge Deployment Limits**
   - Compare feature extractors (handcrafted HSV+HOG, frozen 2D `ResNet-18`, and 3D video model `R3D-18` as a heavier reference) on accuracy vs. compute cost, and test whether the smallest model (handcrafted or a small quantized CNN) can run on an **ESP32** if time allows.
   - *Cue (say next):* "Check whether a small model is accurate enough on a PC, and whether the smallest configuration can run on the ESP32 camera itself."

3. **Analyze IoT Camera & Event-Pipeline Constraints across Day and Night**
   - Evaluate the event pipeline (temporal majority voting -> JSONL / MQTT) on **18–24 hours of recorded ~480p, 5–10 fps video** (replayed as a stream), across day, dusk/dawn, and night with vehicles driving in/out.
   - Measure **online accuracy, false-event flicker, missed transitions, and detection latency**.
   - *Cue (say next):* "Find where a fixed ESP32 camera raises false events or reacts late across a full day, and how much temporal voting stabilizes it."

---

## Slide 3: Expected Outcomes and Benefits (ผลลัพธ์และประโยชน์ที่คาดว่าจะได้รับ)

> Full proposal text, Q&A, and ESP32 comparison: [`docs/expected-outcomes-benefits-and-scope/draft.md`](../expected-outcomes-benefits-and-scope/draft.md) and [`slides.md`](../expected-outcomes-benefits-and-scope/slides.md). Split into 3A–3C so no single slide is crowded.

### 3A. Core Outcomes
- **Pipeline:** fixed camera -> slot crops -> training-free few-shot prototype classifier -> occupied / empty.
- **Labels vs. accuracy:** $K = 1, 2, 4, 8$ labeled pictures per camera ($K \times N$ slot labels reported alongside).
  - Target *(tentative)*: $\ge 90\%$ balanced accuracy and macro-F1 on real daytime video (08:00–17:00, adjustable), $\le 8$ random pictures, best model.
- **Which pictures to label (frame sampling):** `uniform`, `diverse`, `change` (in slot regions) vs. `random` baseline.
  - Target *(tentative)*: at $K = 2$ and $4$, at least one strategy beats `random` by more than trial-to-trial spread.
- *Cue (say next):* "Our three core results are a working pipeline, a curve showing balanced accuracy from 1 to 8 labeled pictures, and a comparison of which pictures are worth labeling. Balanced accuracy prevents an empty lot from scoring high by always predicting 'empty'."

### 3B. Secondary Outcomes
- **Models:** handcrafted features vs. frozen `ResNet-18` vs. 3D video model (`R3D-18`) — accuracy vs. compute cost.
- **IoT prototype:** ESP32 camera (~480p, 5–10 fps) streams over local Wi-Fi to a PC; the PC runs the model and publishes slot state changes as events.
- **On-device (if time allows):** handcrafted classifier or a small quantized CNN on the ESP32 itself.
- **Time of day:** day / dusk or dawn / night reported separately; no night-time accuracy target.
- *Cue (say next):* "By default the ESP32 streams to a PC, which emits state-change events; ResNet-18 and the 3D model stay on the PC. We report performance across a full day to show clearly where the method works and where it fails."

### 3C. Expected Benefits
- **Fast camera onboarding:** deploy to any new fixed camera angle by drawing slot regions once and labeling a handful of pictures.
- **Potentially lower hardware cost:** one low-cost camera covers many slots (cost not formally evaluated).
- **Practical guidance:** how many pictures to label, which ones to choose, and which model is enough.
- **Academic contribution:** evidence on 1–8 labeled pictures per camera, picture-selection strategies, and few-shot behavior across day and night on continuous 5–10 fps video.
- **Basis for future work:** connecting multiple cameras or parking lots in one IoT network.
- *Cue (say next):* "The main benefit is rapid onboarding of a new camera with minimal labeling, plus practical guidance that scales to multi-lot IoT networks later."

---

## Slide 4: Research Scope (ขอบเขตการวิจัย)

### 4A. What the Study Covers *(numbers tentative)*
- **Task:** binary occupied / empty classification per slot from one newly installed fixed camera.
- **Learning:** training-free few-shot prototypes, $K = 1, 2, 4, 8$ labeled pictures per camera; handcrafted or frozen pretrained features.
- **Frame sampling:** selecting the $K$ pictures to label (`uniform`, `diverse`, `change` vs. `random`). Run-time frame skipping is fixed, not a studied variable.
- **Data:** own ESP32 recordings — 8-frame bursts every 15–60 min, day and night, over 2–3 days (train pool); continuous 18–24 h video at ~480p, 5–10 fps on a different day (test).
- **Hardware:** ESP32-S3 camera over local Wi-Fi to a PC (with microSD backup); on-ESP32 inference attempted only for the lightest model if time allows.
- **Evaluation:** offline replay as a stream (live demo is a bonus); balanced accuracy & macro-F1 vs. majority-class baseline, plus online events/latency and model cost.
- *Cue (say next):* "We record our own fixed camera angle instead of using public datasets so we can validate flexible deployment of a pretrained model to any new camera installation across day and night continuous video. Splitting train and test by day prevents near-duplicate leakage."

### 4B. Out of Scope
- **Sensor vs. camera comparison** (including hardware/network cost benchmarks).
- **Public datasets (PKLot, CNRPark+EXT) and detector-based baselines** (own fixed camera validates flexible new-angle deployment and includes night video).
- **Sim-to-real transfer** (`simulation/` is used only to develop and verify the pipeline).
- **Run-time frame skipping as a studied variable; end-to-end network latency.**
- **Moving or multiple cameras, multiple lots, licence plates, vehicle tracking/type.**
- **Mobile app, dashboard, payment, reservation, guaranteed night/severe-weather accuracy.**
- *Cue (say next):* "To keep one clear goal within our timeline, we exclude these items. Night-time is recorded and reported honestly, without guaranteeing night accuracy. Raw footage requires site-owner permission and stays private."

---

## Slide 5: Literature Review (การทบทวนวรรณกรรม)

> Full review, comparison table and citation numbers: [`literature-review.md`](literature-review.md). Numbers in brackets match its reference list.

### What Already Exists
- **Standard datasets:** PKLot [1] and CNRPark+EXT [2] are still images taken minutes apart, not video.
- **Cross-lot drop:** ~99% on the training lot, but ~88–90% on a new lot [1] and ~84% across datasets [2].
- **Fewer labels for a new lot:** <1,000 labels are enough [7]. GAN-augmented MobileNetV3 reaches ~97% with 256 real crops [10] (closest work).
- **Edge systems:** Raspberry Pi CNN [2] and YOLOv11 on an edge device [12] work, but need full training with many labels.
- *Cue (say next):* "Camera parking detection is solved on the lot you train on. The open problem is a new camera with almost no labels."

### Few-Shot and Video Foundations
- **Prototype classifiers:** Prototypical Networks [20]. A good pretrained embedding + simple classifier rivals meta-learning [22]–[24].
- **Domain shift warning:** few-shot accuracy falls as the target domain moves away from natural images [26].
- **Frame sampling:** video work samples frames to save compute at inference [29], [32]. Fixed-camera video is highly redundant [33].
- *Cue (say next):* "The tools exist, but they were built for generic images and action videos, not a static parking lot."

### Strengths vs. Limitations
| Work | Strength | Limitation for us |
|---|---|---|
| dos Santos et al. [10] | ~97% with 256 real crops, light model | Still images, hundreds of labels, no device runtime |
| Hochuli et al. [7], [8] | Few or zero target labels, split by day | Hundreds of labels or none; no video |
| Amato et al. [2] | On-camera inference, sends state only | Many labels, big cross-dataset drop |
| OTAM [31] | Few-shot on video | Built for actions, needs meta-training |
| NoScope [33] | Skips redundant fixed-camera frames | Saves compute, not labels |

### Research Gap
- **"Few" is not few enough:** parking label-reduction work still uses hundreds to thousands of slot images [7]–[11] (closest work [10] reports ~97% with 256 real crops).
- **No picture-selection study on continuous day/night video:** public sets are fixed-viewpoint stills (PKLot has no night) [1]–[3], and prior work does not compare *which* sparse captures to label for a newly installed fixed camera tested on 5–10 fps video [3], [33].
- **Evaluation leakage:** random splits of near-identical frames inflate results [3], [13]. Split by day instead.
- *Cue (say next):* "Among the works we reviewed, none combines 1–8 labeled pictures per camera, picture-selection strategies, and evaluation on continuous day/night 5–10 fps IoT camera video."

---

## Slide 6: References (เอกสารอ้างอิง)

> IEEE style. All 43 references are listed in [`literature-review.md`](literature-review.md#references-ieee) and as BibTeX in [`literature/references.bib`](../../literature/references.bib). Slides show only the ones cited above.

- [1] P. R. L. de Almeida *et al.*, "PKLot – A robust dataset for parking lot classification," *Expert Syst. Appl.*, vol. 42, pp. 4937–4949, 2015, doi: 10.1016/j.eswa.2015.02.009.
- [2] G. Amato *et al.*, "Deep learning for decentralized parking lot occupancy detection," *Expert Syst. Appl.*, vol. 72, pp. 327–334, 2017, doi: 10.1016/j.eswa.2016.10.055.
- [3] P. R. L. de Almeida *et al.*, "A systematic review on computer vision-based parking lot management applied on public datasets," *Expert Syst. Appl.*, Art. no. 116731, 2022, doi: 10.1016/j.eswa.2022.116731.
- [7] A. G. Hochuli *et al.*, "Evaluation of different annotation strategies for deployment of parking spaces classification systems," arXiv:2207.11372, 2022.
- [8] A. G. Hochuli *et al.*, "Deep single models vs. ensembles: Insights for a fast deployment of parking monitoring systems," arXiv:2309.16495, 2023.
- [9] P. L. Alves *et al.*, "Optimizing parking space classification: Distilling ensembles into lightweight classifiers," arXiv:2410.14705, 2024.
- [10] A. M. F. dos Santos *et al.*, "A generative domain adaptation scheme for swift deployment of parking monitoring systems," in *Proc. BRACIS*, 2025, pp. 34–49.
- [11] L. de O. Cunha *et al.*, "An ensemble-based self-taught learning approach for parking space classification under limited data," arXiv:2609.03258, 2026.
- [12] G. P. C. P. da Luz *et al.*, "Spot-wise smart parking: An edge-enabled architecture with YOLOv11 towards a digital twin," *J. Internet Serv. Appl.*, vol. 17, no. 1, pp. 110–120, 2026, doi: 10.5753/jisa.2026.6664.
- [13] F. G. Yunganina Mamani *et al.*, "Comparative evaluation of deep learning object detectors for real-time parking occupancy detection under variable lighting conditions," *Sensors*, vol. 26, no. 17, Art. no. 5329, 2026, doi: 10.3390/s26175329.
- [20] J. Snell, K. Swersky, and R. S. Zemel, "Prototypical networks for few-shot learning," in *Proc. NIPS*, 2017.
- [22] W.-Y. Chen *et al.*, "A closer look at few-shot classification," in *Proc. ICLR*, 2019.
- [23] Y. Tian *et al.*, "Rethinking few-shot image classification: A good embedding is all you need?" in *Proc. ECCV*, 2020.
- [24] Y. Wang *et al.*, "SimpleShot: Revisiting nearest-neighbor classification for few-shot learning," arXiv:1911.04623, 2019.
- [26] Y. Guo *et al.*, "A broader study of cross-domain few-shot learning," in *Proc. ECCV*, 2020.
- [29] L. Wang *et al.*, "Temporal segment networks: Towards good practices for deep action recognition," in *Proc. ECCV*, 2016, pp. 20–36.
- [31] K. Cao *et al.*, "Few-shot video classification via temporal alignment," in *Proc. CVPR*, 2020, pp. 10618–10627.
- [32] B. Korbar, D. Tran, and L. Torresani, "SCSampler: Sampling salient clips from video for efficient action recognition," in *Proc. ICCV*, 2019.
- [33] D. Kang *et al.*, "NoScope: Optimizing neural network queries over video at scale," *Proc. VLDB Endow.*, 2017, doi: 10.14778/3137628.3137664.
- *Cue (say next):* "Every reference was checked against its publisher or arXiv page; the full list with links is in the repo."

---

## Presenter Guardrails (Do Not Put on Slides)

- **Sensor comparison:** Keep sensors as a 1-sentence opening motivation only (per advisor guidance in `docs/proposal/scope.md`).
- **Hardware & on-device wording:** Do not claim ResNet-18 or R3D-18 runs on the ESP32, or that the camera itself outputs events. By default, the ESP32 streams ~480p @ 5–10 fps over local Wi-Fi to a PC; on-device inference (handcrafted or tiny quantized CNN) is attempted only if time allows.
- **Units:** Say "labeled pictures per camera" for `K = 1, 2, 4, 8` and report `K × N` slot labels alongside when comparing with prior work.
- **Tentative targets:** Say "tentative" aloud with the ≥90% daytime balanced-accuracy/macro-F1 target. Night-time is evaluated and reported with no pass target.
- **Why own camera vs. PKLot / CNRPark+EXT:** Goal is to test flexible onboarding of a pretrained model to any newly installed fixed camera angle on continuous day/night 5–10 fps video (PKLot has fixed viewpoints, 5-min stills, and no night images).
- **Simulation results:** Treat simulator outputs (`simulation/`) strictly as pipeline verification, not real-world research findings.
- **Citations:** Every reference is verified in `literature/references.bib`. For dos Santos et al. [10], only the abstract figure ("as few as 256 labeled samples", ~97%) is confirmed; do not quote "64" until someone checks the full text.
