# Initial Research Proposal — Slide Notes (Flashcard Format)

> **Usage:** Bold bullets go on the slide (quick-read). *Cue* lines are speaker prompts for what to say next.
>
> **Note for teammates:** Please add your assigned proposal sections directly under the matching placeholders below in `docs/slides/research-proposal.md` (or add a separate `.md` file in `docs/slides/` and link it here). Follow the same short flashcard bullets + *Cue* format so all slides stay consistent.

---

## Slide 0: Research Title (ชื่อเรื่องวิจัย) — Candidates

Pick one before finalizing the cover slide:

1. **Balanced (Default — fits current repo & advisor scope)**
   - **EN:** Few-Shot Parking Slot Occupancy Detection from Fixed-Camera Video Using Frame Sampling
   - **TH:** การตรวจจับสถานะช่องจอดรถจากวิดีโอกล้องติดตั้งคงที่ด้วยการเรียนรู้แบบฟิวช็อตและการสุ่มเลือกเฟรม

2. **Label-Efficiency Focus**
   - **EN:** Label-Efficient Parking Slot Occupancy Detection via Few-Shot Learning and Video Frame Sampling
   - **TH:** การตรวจจับสถานะช่องจอดรถอย่างประหยัดข้อมูลป้ายกำกับด้วยการเรียนรู้แบบฟิวช็อตและการสุ่มเลือกเฟรมวิดีโอ

3. **Frame-Sampling Focus (Sharpest Research Gap)**
   - **EN:** Impact of Video Frame Sampling Strategies on Few-Shot Parking Slot Occupancy Detection
   - **TH:** ผลกระทบของกลยุทธ์การสุ่มเลือกเฟรมวิดีโอต่อการตรวจจับสถานะช่องจอดรถด้วยการเรียนรู้แบบฟิวช็อต

4. **IoT & Event-Driven Focus (Fits IoT limitation study)**
   - **EN:** Lightweight Few-Shot Vision and Frame Sampling for Event-Driven IoT Parking Slot Monitoring
   - **TH:** ระบบคอมพิวเตอร์วิทัศน์แบบฟิวช็อตน้ำหนักเบาและการสุ่มเลือกเฟรมสำหรับการตรวจติดตามช่องจอดรถไอโอทีแบบขับเคลื่อนด้วยเหตุการณ์

---

## Slide 1: Introduction (บทนำ)

### Background & Problem
- **Per-slot sensors:** high installation and maintenance cost per parking spot.
- **Reuse existing CCTV:** one fixed camera covers many slots -> scalable foundation for a multi-lot IoT network.
- *Cue (say next):* "Existing counting systems rely on per-slot sensors that require heavy installation and maintenance. We reuse existing building cameras instead so multiple parking lots can connect into one network in the future." *(Keep under 15 seconds; do not turn into a sensor-vs-camera debate.)*

### Limitations of Prior Work
- **Data-hungry models:** standard CNN/YOLO approaches require thousands of labeled images per camera.
- **Hard to generalize:** accuracy drops under new camera angles, shadows, and day/night lighting shifts.
- **Heavy for IoT:** running deep models on every video frame wastes compute and causes output flicker.
- *Cue (say next):* "Camera-based AI already exists, but every new parking lot still requires heavy manual labeling and continuous compute."

### Research Gap
- Few-shot parking studies exist, **but** they treat labeled images as already given.
- **Missing piece:** how **video frame sampling** (which $K$ frames to label and process) paired with **training-free few-shot prototypes** performs on continuous fixed-camera video.
- *Cue (say next):* "Prior few-shot work skips the video sampling question: if we only label 1 to 8 frames from a video stream, which frames actually matter?"

### Why This Research
- Identify the **practical limits** of scarce-label vision on IoT: how few labels and how small a model can we use before accuracy breaks?
- Connect vision to **event-driven IoT** (publish state changes only, not raw video streams).
- *Cue (say next):* "Before scaling across multiple parking lots, we need to understand the real-world limits of this method on IoT cameras and lightweight models."

---

## Slide 2: Research Objectives (วัตถุประสงค์การวิจัย)

1. **Test Accuracy Limits under Scarce Data & Frame Sampling**
   - Evaluate few-shot accuracy and F1 across ultra-low budgets ($K = 1, 2, 4, 8$ labeled frames) and sampling strategies (`consecutive`, `uniform`, `diverse`, `change`).
   - *Cue (say next):* "Find the minimum number of labeled frames and the best sampling strategy before detection accuracy drops."

2. **Evaluate Lightweight / Edge-Ready Model Limits**
   - Compare lightweight feature extractors (handcrafted HSV+HOG, frozen 2D `ResNet-18`) against heavier 3D video models (`R3D-18`) on accuracy vs. compute cost.
   - *Cue (say next):* "Check whether a small image model with frame sampling is sufficient for embedded/IoT deployment, or if a heavier video model is actually necessary."

3. **Analyze IoT Camera & Streaming Constraints**
   - Stress-test the live event pipeline (`FrameGate` + temporal majority voting -> JSONL / MQTT) under lighting drift, shadows, and vehicles driving in/out.
   - Measure **online accuracy, false-event flicker, missed transitions, and detection latency**.
   - *Cue (say next):* "Identify where fixed IoT cameras and frame-skipping cause false alerts or delay, and how much temporal voting stabilizes events."

---

## Slide 3: Expected Outcomes and Benefits (ผลลัพธ์และประโยชน์ที่คาดว่าจะได้รับ)

<!-- TODO (Teammate): Add Expected Outcomes and Benefits here, or place in docs/slides/<topic>.md and link it. -->
- *(Pending — add expected outcomes, practical benefits, and future application / multi-lot IoT expansion.)*

---

## Slide 4: Research Scope (ขอบเขตการวิจัย)

<!-- TODO (Teammate): Add Research Scope here (content, dataset, target setup, tools/tech), or place in docs/slides/<topic>.md and link it. -->
- *(Pending — define scope: content, data/sim vs. real dataset, target camera/hardware, and tools; refer to `docs/proposal/scope.md`.)*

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
- **"Few" is not few enough:** parking label-reduction work uses hundreds to thousands of images [7]–[11].
- **Video not used as the label source:** no study of *which* frames of a fixed-camera video to label [3], [33].
- **Evaluation leakage:** random splits of near-identical frames inflate results [3], [13]. Split by time instead.
- *Cue (say next):* "Among the works we reviewed, none combines true few-shot labels, low-fps fixed-camera video and on-device IoT inference."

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
- **Embedded wording:** Keep "Lightweight / Edge-Ready Model" unless benchmarking on physical edge hardware (Raspberry Pi / Jetson) is confirmed.
- **Simulation results:** Treat simulator outputs (`simulation/`) strictly as pipeline verification, not real-world research findings.
- **Citations:** Verify papers in `literature/notes/related-work.md` and populate `literature/references.bib` before citing them on slides.
