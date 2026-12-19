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

<!-- TODO (Teammate): Add Literature Review comparison here, or place in docs/slides/<topic>.md and link it. -->
- *(Pending — summarize related theories/papers, strengths, limitations, and gaps; verify entries in `literature/notes/related-work.md` first.)*

---

## Slide 6: References (เอกสารอ้างอิง)

<!-- TODO (Teammate): Add verified references here and sync them with literature/references.bib. -->
- *(Pending — add verified, traceable references in consistent academic citation style and update `literature/references.bib`.)*

---

## Presenter Guardrails (Do Not Put on Slides)

- **Sensor comparison:** Keep sensors as a 1-sentence opening motivation only (per advisor guidance in `docs/proposal/scope.md`).
- **Embedded wording:** Keep "Lightweight / Edge-Ready Model" unless benchmarking on physical edge hardware (Raspberry Pi / Jetson) is confirmed.
- **Simulation results:** Treat simulator outputs (`simulation/`) strictly as pipeline verification, not real-world research findings.
- **Citations:** Verify papers in `literature/notes/related-work.md` and populate `literature/references.bib` before citing them on slides.
