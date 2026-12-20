# Literature Review and References

Few-shot parking slot occupancy detection from a fixed IoT camera (~480p, 5–10 fps).

Full write-up behind Slide 5 (Literature Review) and Slide 6 (References) in [`research-proposal.md`](research-proposal.md). BibTeX for every entry is in [`literature/references.bib`](../../literature/references.bib).

> **Academic integrity:** this is source material for writing the proposal, not text to submit as is. Every source below was checked to exist on its arXiv, DOI, proceedings or publisher page (19 Dec 2026). Numbers come from each paper's abstract unless marked "full text". Read the key papers yourself, at least [10], [7], [2] and [3], before quoting any number, and rewrite in the group's own words.

## Summary

- Camera-based parking occupancy detection is well studied. The standard datasets are PKLot [1] and CNRPark+EXT [2]. Accuracy is close to 99% on the lot a model was trained on, but **drops sharply on a new lot or camera** [1], [2], [8].
- Work that cuts the labels needed for a new lot already exists. The closest to ours is dos Santos et al. (BRACIS 2025) [10]: the abstract reports accuracy close to 97% with as few as 256 real crops from the new camera (a 64 to 1,024 range requires full-text confirmation). Still, "few" means hundreds of slot crops, and all inputs are **still images**, not continuous video.
- General few-shot learning has a clear foundation: Prototypical Networks [20], and work showing that a good embedding plus a simple classifier is enough [22]–[24]. Its benchmarks are generic images, not a fixed camera over a parking lot, and accuracy drops as the target domain moves away from natural images [26].
- Few-shot video [31] and frame sampling work [29], [32] mostly target action recognition, where motion is the signal. A parking lot is nearly static. Fixed-camera video work [33] shows consecutive frames are highly redundant, but it does not reduce labels.
- **Proposed gap:** among the works reviewed, none combines (1) true few-shot budgets of 1–8 labeled pictures per camera (reporting $K \times N$ slot labels alongside), (2) picture-selection strategies from a sparse multi-day pool tested on continuous 5–10 fps day/night video from a newly installed fixed camera angle, and (3) an ESP32-based IoT event pipeline (offloaded to a PC by default, with on-device inference tested for the lightest model if time allows).

## 1. Topic as understood

A fixed ESP32 IoT camera watches a newly installed parking lot angle (~480p, 5–10 fps). Labeled support data are captured sparsely (8-frame bursts every 15–60 minutes over 2–3 days), and the system is tested on 18–24 hours of continuous day/night video from a different day. Each slot is classified **empty or occupied** using training-free few-shot prototypes from very few labeled pictures. By default, the ESP32 streams over local Wi-Fi to a PC that runs the model and publishes state-change events; on-device inference (handcrafted features or a small quantized CNN) is attempted only if time allows.

The question for this review: *has this idea been done, and how does our work differ?*

The repo also prototypes a synthetic 3D lot (`simulation/`). Section 2.6 covers synthetic-data work in case the group keeps that route. Drop it if not.

## 2. Literature review

### 2.1 Image-based parking occupancy: standard datasets and classic approaches

de Almeida et al. [1] released **PKLot**: two lots in Curitiba, Brazil, three camera views (UFPR04, UFPR05, PUCPR), 12,417 images and 695,899 slot crops, under sunny, overcast and rainy weather. Images were taken every 5 minutes (not video) and there are no night images. Texture features (LBP/LPQ) with an SVM reach about 99.6% on the same view, but about 88–90% when trained on one lot and tested on another (full text).

Amato et al. [2] built **CNRPark+EXT** (9 cameras, 164 slots, about 145,000 slot patches per the original paper) and proposed mAlexNet, a small CNN that runs on a Raspberry Pi 2 and sends only results to a server. It is the reference design for "process at the camera, send only the state". Trained on PKLot and tested on CNRPark-EXT, it drops to about 83.8%.

The systematic review by de Almeida et al. [3] names the weak points of this field: many works report biased results because train and test sets share the same cars from consecutive images, there is no standard protocol, and datasets lack **video sequences** and conditions such as night or snow. This matters directly for us, because consecutive video frames are almost identical.

Other related datasets: **CARPK** [4] (drone-based car counting, 89,777 cars, 4 lots) and **ACPDS** [5] (train/test split by lot, every image from a different viewpoint). For the wider smart parking picture (sensors, networks, delivering information to drivers), see the survey by Lin et al. [6]. It treats cameras as sensors that capture richer data but raise privacy concerns (covers work up to 2016).

### 2.2 Cutting the labels needed for a new lot

The PKLot group has a line of work on this:

- Hochuli et al. [7] compare ways to mark slots (polygon, bounding box, fixed-size square). **Fewer than 1,000 labels** were enough to fine-tune a model for a new lot, and rough squares worked fine.
- Hochuli et al. [8] test with no labels from the new lot (cross-dataset). MobileNetV3 trained on PKLot averages about 95.5% on unseen lots. They split train and test by day to avoid leakage.
- Alves et al. [9] use an ensemble to pseudo-label the new lot's unlabeled crops, then distil it into students 26 times smaller for edge devices.
- **dos Santos et al. [10] (BRACIS 2025) is the closest work to ours.** Class-specific DCGANs (empty, occupied) generate extra crops from a few real crops of the new camera, then MobileNetV3-Large is fine-tuned. The abstract confirms ~97% accuracy with as few as 256 real crops across PKLot and CNRPark+EXT (the broader 64–1,024 range and 96.8% at 64 crops need independent full-text confirmation before quoting). Frame/picture selection strategies are not studied, inputs are still images, and on-device runtime is not measured.
- Cunha et al. [11] (2026) learn features from unlabeled data with autoencoders, then train classifiers on few labels, reaching 93–96% across datasets.

**Takeaway:** this line shows labels can be cut a lot, but "few" still means hundreds to a thousand, every work uses **still images** from PKLot/CNRPark, and none tests true few-shot budgets of single digits to tens.

### 2.3 Edge and IoT systems

- Amato et al. [2] run on a Raspberry Pi 2: about 15 seconds per cycle for 50 slots, including sending results.
- da Luz et al. [12] (JISA 2026) detect cars with YOLOv11m and match them to slots: 98.80% balanced accuracy on a resource-limited edge device, about 8 seconds per image. It needs a fully trained detector, so it is not few-shot.
- Yunganina Mamani et al. [13] (Sensors 2026) compare five detectors on a fixed camera by day and night, and show that random splits inflate mAP (above 0.985) because images from close times leak across splits. This supports splitting our video frames by time.
- Saha et al. [14] do few-shot occupancy detection from very low-quality images of battery-free cameras, starting from a handful of labeled images and adapting with online clustering. Close to us on "IoT camera + few-shot", but it detects people indoors, not parking slots.

Why process at the edge (less bandwidth and latency, better privacy): Shi et al. [15]. Protocol for publishing slot state: the MQTT 5.0 standard [16]. A common lightweight model in this field is MobileNetV3 [17], which can be shrunk further with int8 quantization [18].

### 2.4 Few-shot learning foundations

- **Metric-based:** Matching Networks [19] and Prototypical Networks [20] classify by closeness to a few labeled examples (the support set) without fine-tuning. ProtoNet uses each class's mean embedding as its "prototype", which fits a two-class empty/occupied task.
- **Optimization-based:** MAML [21] learns an initialization that adapts in a few gradient steps, but needs meta-training and gradients, which is heavy for IoT devices.
- **A good embedding matters more than a clever method:** Chen et al. [22] find a simple cosine-classifier baseline competes with meta-learning. Tian et al. [23] show a good embedding plus a linear classifier beats meta-learning. SimpleShot [24] gets strong results with nearest-centroid on normalized features.
- **Survey:** Wang et al. [25] group few-shot methods by how they use prior knowledge (data, model or algorithm). Useful as a frame for writing this section.
- **Domain shift:** Guo et al. [26] show few-shot transfer from natural images loses accuracy as the target domain moves away (satellite, medical). Low-resolution slot crops from an elevated camera are also a shifted domain relative to ImageNet.
- **Foundation models:** CLIP [27] does zero-shot classification from text prompts, and Tip-Adapter [28] combines CLIP with a few examples without training. Useful as a zero-label baseline, but too large for most IoT devices.

### 2.5 Video: few-shot video and frame selection

- **Video models:** TSN [29] samples sparse frames across a video instead of using every frame. Tran et al. [30] introduce R(2+1)D and the R3D family (3D convolutions). Both target action recognition, where motion is the main signal.
- **Few-shot video:** OTAM [31] aligns frames with support examples before comparing, beating frame averaging, but needs meta-training on large action datasets and assumes frame order matters, which it hardly does for a parking slot.
- **Frame selection:** SCSampler [32] shows long videos are mostly static and uninformative, and picking salient clips cuts compute by more than 15 times. NoScope [33] works on **fixed cameras** with binary queries, skipping unchanged frames with difference detectors for speedups of hundreds of times or more. Chameleon [34] shows frame rate is a key accuracy vs. cost knob for traffic cameras.
- **Choosing samples to label:** Core-set [35] picks the subset that best covers feature space. It is the theory behind a "diverse" frame strategy, but it was designed for large pools and large batches.
- **Parking work that uses video frames:** Peraza-Garzón et al. [36] took only 30 frames from drone video, augmented them to 750 images, and trained YOLOv11 (small test set, one lot). Kumar et al. [37] use 5 dashcam frames to predict whether parking will be available. Neither is a fixed camera classifying each slot.

**Takeaway:** frame selection work mostly picks frames to *process at inference time*, not frames to *label*, and sample selection for labeling assumes lots of data. We found no work asking "if only a few frames of a fixed-camera video can be labeled, which ones should they be?"

### 2.6 Synthetic data (if the group keeps the simulated lot)

- Tschentscher et al. [38] build a simulated car park in Unreal Engine 4 with automatic labels and compare simulated video against real footage.
- Horn & Houben [39] train only on synthetic video and test on **real 5 fps video**, two sequences. One comes close to training on real data (SVM 95.15% vs. 96.43%), the other falls further behind (88.46% vs. 94.13%). Handcrafted features.
- de Almeida & Cardoso [40] find low-fidelity Unity images improve generalization by up to about 2% when real data is scarce, but cannot replace real data.
- Tremblay et al. [41] use domain randomization to synthesize car images and find synthetic pretraining followed by real fine-tuning beats real data alone.

### 2.7 Few-shot for parking, but not camera-based

FADACS [42] and ALL [43] use few-shot/meta-learning and domain adaptation to predict parking availability in new areas with little data, from sensor or lot-level time series, not images. They show interest in "little data for parking", but are not the same task as ours.

## 3. Comparison of related work

| Work | Data / input | Labels from the new site | Video? | Edge/IoT? | Strength | Limit vs. our project |
|---|---|---|---|---|---|---|
| PKLot [1] | Stills every 5 min, 3 views | Many (full training) | No | No | Standard dataset, several weathers | Big drop across lots, no night |
| Amato et al. [2] | CNRPark+EXT, 9 cameras | Many | No | Yes (Raspberry Pi 2) | Processes at the camera, sends results only | ~83.8% cross-dataset, not few-shot |
| Hochuli et al. [7] | PKLot | < 1,000 | No | No | Rough labels are enough | Still hundreds, one dataset |
| Hochuli et al. [8] | PKLot, CNRPark-EXT and others | 0 | No | Light models | No labels for a new lot, split by day | Uses no target labels at all, depends on training set |
| Alves et al. [9] | Stills | Pseudo-labels | No | 26x smaller model | Edge-sized | No on-device measurement in abstract |
| **dos Santos et al. [10]** | Stills + GAN images | 256 confirmed (64–1,024 unverified) | No | Light model (MobileNetV3) | Closest to us, ~97% at 256 | No selection study, still images, no device runtime |
| Cunha et al. [11] | Stills + unlabeled data | Few (count not in abstract) | No | Not stated | Uses unlabeled data | No video |
| da Luz et al. [12] | Campus camera | Many (detector) | Not stated | Yes | Full per-slot system, 98.8% | Not few-shot, ~8 s per image |
| Yunganina Mamani et al. [13] | Fixed camera, day/night | Many (1,463 images) | No | No (server) | Exposes data leakage | One lot, many labels |
| Saha et al. [14] | Battery-free camera, low quality | A handful | Image stream | Yes | Few-shot + IoT camera | People indoors, not parking slots |
| OTAM [31] | Action video | Few-shot (needs meta-training) | Yes | No | Few-shot on video | Actions, not static scenes |
| NoScope [33] | Fixed-camera video | Big model labels for it | Yes | Speed-focused | Skips redundant frames | Does not reduce labels |
| Horn & Houben [39] | Synthetic video → real 5 fps video | 0 real | Yes | No | Sim-to-real at 5 fps | Handcrafted features, not few-shot |
| **Our project** | ESP32 camera (~480p, 5–10 fps; sparse bursts for train, 18–24 h day/night video for test) | 1–8 pictures/camera ($K \times N$ slot labels) | Yes (test) | ESP32 -> PC (on-device optional) | See Section 4 | |

## 4. Research gap and how our project differs

### Research gap (conclusions from the works reviewed, not a claim about all work in existence)

1. **"Few" is not few enough:** label-reduction work for parking [7]–[11] uses hundreds to thousands of slot images (closest work [10] confirms 256 real crops in its abstract). We found none testing 1, 2, 4, and 8 labeled pictures per camera ($K \times N$ slot labels reported alongside) on a newly installed fixed camera angle.
2. **Picture selection and continuous day/night video are rarely combined:** the main datasets are fixed-viewpoint stills taken minutes apart, and PKLot has no night images [1]–[3]. Few-shot video [31] and frame selection work [29], [32]–[34] target action recognition or inference-time skipping. We found no study comparing *which* sparse pictures to label (`uniform`, `diverse`, `change` vs. `random`) when onboarding a pretrained model to a new fixed camera tested on continuous 5–10 fps day/night video [3], [33].
3. **Edge systems still need full training:** systems measured on real devices [2], [12] use many labels, while few-shot parking studies rarely test ESP32-class streaming, event-level stability (flicker, missed transitions, latency), or whether the smallest classifier can fit on-device.
4. **Evaluation often leaks:** [3] and [13] show that random splits of images taken close in time inflate results, which gets worse with continuous 5–10 fps video.

### How our project differs

- Tests **1–8 labeled pictures per camera** (reporting both $K$ pictures and $K \times N$ slot labels) using training-free few-shot prototypes, rather than hundreds of labeled crops [10].
- Evaluates **flexible onboarding of a pretrained model on a newly installed fixed ESP32 camera angle** (~480p, 5–10 fps), treating *which* sparse pictures (8-frame bursts every 15–60 min over 2–3 days) to label as an experimental variable, tested on 18–24 h continuous day/night video.
- Connects vision to an **event-driven IoT pipeline** (ESP32 streams to a PC that emits state-change events via JSONL/MQTT; on-ESP32 inference attempted for the smallest model if time allows).
- Uses a **day-based train/test split** (labeled pictures and test video on different days) to avoid leakage, following [3], [13].

When writing the gap, say "among the works reviewed, we found no..." rather than "nobody has done...", and run one more search on Google Scholar or IEEE Xplore before submitting.

## 5. Source verification notes

- **Wrong title in the repo notes:** `literature/notes/related-work.md` listed arXiv 2207.11372 as "Parking lot adaptation with low-precision annotations". The real title is "Evaluation of Different Annotation Strategies for Deployment of Parking Spaces Classification Systems" [7]. Its arXiv comment says it was submitted to IJCNN 2022; publication was not confirmed, so it is cited as an arXiv preprint.
- **Leads from the earlier Gemini conversation:** all exist, but several are off-topic. "Predictive Spatio-Temporal Scene Graphs" (arXiv 2605.00121) is about home robots, not parking. MC-BEVRO (arXiv 2502.11287) detects road occupancy from multiple cameras. "Few-shot Object Localization" (arXiv 2403.12466) is about counting and locating objects. The YOLOv11 university parking paper [36] uses drone images, not a fixed camera. FADACS [42] and ALL [43] use sensor data, not images.
- **CNRPark-EXT counts differ between papers:** later papers report different slot counts from the original. Cite the numbers in [2].
- **Not fully confirmed:** the volume of [3] and the volume/pages of [33] were not shown on the pages checked, so they are left out. DOIs were checked.

## References (IEEE)

1. P. R. L. de Almeida, L. S. Oliveira, A. S. Britto Jr., E. J. Silva Jr., and A. L. Koerich, "PKLot – A robust dataset for parking lot classification," *Expert Systems with Applications*, vol. 42, pp. 4937–4949, 2015, doi: [10.1016/j.eswa.2015.02.009](https://doi.org/10.1016/j.eswa.2015.02.009).
2. G. Amato, F. Carrara, F. Falchi, C. Gennaro, C. Meghini, and C. Vairo, "Deep learning for decentralized parking lot occupancy detection," *Expert Systems with Applications*, vol. 72, pp. 327–334, 2017, doi: [10.1016/j.eswa.2016.10.055](https://doi.org/10.1016/j.eswa.2016.10.055).
3. P. R. L. de Almeida, J. H. Alves, R. S. Parpinelli, and J. P. Barddal, "A systematic review on computer vision-based parking lot management applied on public datasets," *Expert Systems with Applications*, Art. no. 116731, 2022, doi: [10.1016/j.eswa.2022.116731](https://doi.org/10.1016/j.eswa.2022.116731).
4. M.-R. Hsieh, Y.-L. Lin, and W. H. Hsu, "Drone-based object counting by spatially regularized regional proposal network," in *Proc. IEEE Int. Conf. Computer Vision (ICCV)*, 2017, pp. 4145–4153. [Online]. Available: https://openaccess.thecvf.com/content_iccv_2017/html/Hsieh_Drone-Based_Object_Counting_ICCV_2017_paper.html
5. M. Marek, "Image-based parking space occupancy classification: Dataset and baseline," arXiv:2107.12207, 2021. [Online]. Available: https://arxiv.org/abs/2107.12207
6. T. Lin, H. Rivano, and F. Le Mouël, "A survey of smart parking solutions," *IEEE Trans. Intelligent Transportation Systems*, vol. 18, no. 12, pp. 3229–3253, 2017, doi: [10.1109/TITS.2017.2685143](https://doi.org/10.1109/TITS.2017.2685143).
7. A. G. Hochuli, A. S. Britto Jr., P. R. L. de Almeida, W. B. S. Alves, and F. M. C. Cagni, "Evaluation of different annotation strategies for deployment of parking spaces classification systems," arXiv:2207.11372, 2022, doi: [10.48550/arXiv.2207.11372](https://doi.org/10.48550/arXiv.2207.11372).
8. A. G. Hochuli, J. P. Barddal, G. C. Palhano, L. M. Mendes, and P. R. L. de Almeida, "Deep single models vs. ensembles: Insights for a fast deployment of parking monitoring systems," arXiv:2309.16495, 2023. [Online]. Available: https://arxiv.org/abs/2309.16495
9. P. L. Alves, A. Hochuli, L. E. de Oliveira, and P. L. de Almeida, "Optimizing parking space classification: Distilling ensembles into lightweight classifiers," arXiv:2410.14705, 2024. [Online]. Available: https://arxiv.org/abs/2410.14705
10. A. M. F. dos Santos, P. R. L. de Almeida, J. P. Barddal, and A. G. Hochuli, "A generative domain adaptation scheme for swift deployment of parking monitoring systems," in *Anais do Brazilian Conf. Intelligent Systems (BRACIS)*, Fortaleza, Brazil: SBC, 2025, pp. 34–49. [Online]. Available: https://sol.sbc.org.br/index.php/bracis/article/view/40766
11. L. de O. Cunha, J. D. Gotz, P. L. de Almeida, and A. G. Hochuli, "An ensemble-based self-taught learning approach for parking space classification under limited data," arXiv:2609.03258, 2026. [Online]. Available: https://arxiv.org/abs/2609.03258
12. G. P. C. P. da Luz, A. M. A. Narvaez, T. G. Bannwart, G. M. Sato, L. F. G. Gonzalez, and J. F. Borin, "Spot-wise smart parking: An edge-enabled architecture with YOLOv11 towards a digital twin," *J. Internet Services and Applications*, vol. 17, no. 1, pp. 110–120, 2026, doi: [10.5753/jisa.2026.6664](https://doi.org/10.5753/jisa.2026.6664).
13. F. G. Yunganina Mamani *et al.*, "Comparative evaluation of deep learning object detectors for real-time parking occupancy detection under variable lighting conditions," *Sensors*, vol. 26, no. 17, Art. no. 5329, 2026, doi: [10.3390/s26175329](https://doi.org/10.3390/s26175329).
14. H. Saha, S. Y. Tan, A. Saffari, M. Katanbaf, J. R. Smith, and S. Sarkar, "Few shot clustering for indoor occupancy detection with extremely low-quality images from battery free cameras," arXiv:2008.05654, 2020. [Online]. Available: https://arxiv.org/abs/2008.05654
15. W. Shi, J. Cao, Q. Zhang, Y. Li, and L. Xu, "Edge computing: Vision and challenges," *IEEE Internet of Things J.*, vol. 3, no. 5, pp. 637–646, 2016, doi: [10.1109/JIOT.2016.2579198](https://doi.org/10.1109/JIOT.2016.2579198).
16. A. Banks, E. Briggs, K. Borgendale, and R. Gupta, Eds., "MQTT version 5.0," OASIS Standard, Mar. 2019. [Online]. Available: https://docs.oasis-open.org/mqtt/mqtt/v5.0/os/mqtt-v5.0-os.html
17. A. Howard *et al.*, "Searching for MobileNetV3," in *Proc. IEEE/CVF Int. Conf. Computer Vision (ICCV)*, 2019, pp. 1314–1324. [Online]. Available: https://openaccess.thecvf.com/content_ICCV_2019/html/Howard_Searching_for_MobileNetV3_ICCV_2019_paper.html
18. B. Jacob *et al.*, "Quantization and training of neural networks for efficient integer-arithmetic-only inference," in *Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)*, 2018, pp. 2704–2713. [Online]. Available: https://openaccess.thecvf.com/content_cvpr_2018/html/Jacob_Quantization_and_Training_CVPR_2018_paper.html
19. O. Vinyals, C. Blundell, T. Lillicrap, K. Kavukcuoglu, and D. Wierstra, "Matching networks for one shot learning," in *Advances in Neural Information Processing Systems*, vol. 29, 2016, pp. 3630–3638. [Online]. Available: https://arxiv.org/abs/1606.04080
20. J. Snell, K. Swersky, and R. S. Zemel, "Prototypical networks for few-shot learning," in *Advances in Neural Information Processing Systems (NIPS)*, 2017. [Online]. Available: https://arxiv.org/abs/1703.05175
21. C. Finn, P. Abbeel, and S. Levine, "Model-agnostic meta-learning for fast adaptation of deep networks," in *Proc. 34th Int. Conf. Machine Learning (ICML)*, PMLR vol. 70, 2017, pp. 1126–1135. [Online]. Available: https://proceedings.mlr.press/v70/finn17a.html
22. W.-Y. Chen, Y.-C. Liu, Z. Kira, Y.-C. F. Wang, and J.-B. Huang, "A closer look at few-shot classification," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2019. [Online]. Available: https://arxiv.org/abs/1904.04232
23. Y. Tian, Y. Wang, D. Krishnan, J. B. Tenenbaum, and P. Isola, "Rethinking few-shot image classification: A good embedding is all you need?" in *Proc. European Conf. Computer Vision (ECCV)*, 2020. [Online]. Available: https://arxiv.org/abs/2003.11539
24. Y. Wang, W.-L. Chao, K. Q. Weinberger, and L. van der Maaten, "SimpleShot: Revisiting nearest-neighbor classification for few-shot learning," arXiv:1911.04623, 2019. [Online]. Available: https://arxiv.org/abs/1911.04623
25. Y. Wang, Q. Yao, J. T. Kwok, and L. M. Ni, "Generalizing from a few examples: A survey on few-shot learning," *ACM Computing Surveys*, vol. 53, no. 3, 2020, doi: [10.1145/3386252](https://doi.org/10.1145/3386252).
26. Y. Guo *et al.*, "A broader study of cross-domain few-shot learning," in *Proc. European Conf. Computer Vision (ECCV)*, 2020. [Online]. Available: https://www.ecva.net/papers/eccv_2020/papers_ECCV/html/5643_ECCV_2020_paper.php
27. A. Radford *et al.*, "Learning transferable visual models from natural language supervision," in *Proc. 38th Int. Conf. Machine Learning (ICML)*, PMLR vol. 139, 2021, pp. 8748–8763. [Online]. Available: https://proceedings.mlr.press/v139/radford21a.html
28. R. Zhang *et al.*, "Tip-Adapter: Training-free adaption of CLIP for few-shot classification," in *Proc. European Conf. Computer Vision (ECCV)*, 2022, doi: [10.1007/978-3-031-19833-5_29](https://doi.org/10.1007/978-3-031-19833-5_29).
29. L. Wang *et al.*, "Temporal segment networks: Towards good practices for deep action recognition," in *Proc. European Conf. Computer Vision (ECCV)*, 2016, pp. 20–36, doi: [10.1007/978-3-319-46484-8_2](https://doi.org/10.1007/978-3-319-46484-8_2).
30. D. Tran, H. Wang, L. Torresani, J. Ray, Y. LeCun, and M. Paluri, "A closer look at spatiotemporal convolutions for action recognition," in *Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR)*, 2018, pp. 6450–6459. [Online]. Available: https://openaccess.thecvf.com/content_cvpr_2018/html/Tran_A_Closer_Look_CVPR_2018_paper.html
31. K. Cao, J. Ji, Z. Cao, C.-Y. Chang, and J. C. Niebles, "Few-shot video classification via temporal alignment," in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, 2020, pp. 10618–10627. [Online]. Available: https://openaccess.thecvf.com/content_CVPR_2020/html/Cao_Few-Shot_Video_Classification_via_Temporal_Alignment_CVPR_2020_paper.html
32. B. Korbar, D. Tran, and L. Torresani, "SCSampler: Sampling salient clips from video for efficient action recognition," in *Proc. IEEE/CVF Int. Conf. Computer Vision (ICCV)*, 2019, doi: [10.1109/ICCV.2019.00633](https://doi.org/10.1109/ICCV.2019.00633).
33. D. Kang, J. Emmons, F. Abuzaid, P. Bailis, and M. Zaharia, "NoScope: Optimizing neural network queries over video at scale," *Proc. VLDB Endowment*, 2017, doi: [10.14778/3137628.3137664](https://doi.org/10.14778/3137628.3137664).
34. J. Jiang, G. Ananthanarayanan, P. Bodík, S. Sen, and I. Stoica, "Chameleon: Scalable adaptation of video analytics," in *Proc. ACM SIGCOMM*, 2018, pp. 253–266, doi: [10.1145/3230543.3230574](https://doi.org/10.1145/3230543.3230574).
35. O. Sener and S. Savarese, "Active learning for convolutional neural networks: A core-set approach," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2018. [Online]. Available: https://arxiv.org/abs/1708.00489
36. J. Peraza-Garzón *et al.*, "Intelligent car park occupancy monitoring system based on parking slot and vehicle detection using DJI Mini 3 aerial imagery and YOLOv11," *AI*, vol. 7, no. 2, Art. no. 74, 2026, doi: [10.3390/ai7020074](https://doi.org/10.3390/ai7020074).
37. K. Kumar, L. Raja, and V. Singh, "Early parking availability prediction from dashcam videos using hybrid spatiotemporal deep learning models," *AI*, vol. 7, no. 12, Art. no. 524, 2026, doi: [10.3390/ai7120524](https://doi.org/10.3390/ai7120524).
38. M. Tschentscher, B. Pruss, and D. Horn, "A simulated car-park environment for the evaluation of video-based on-site parking guidance systems," in *Proc. IEEE Intelligent Vehicles Symp. (IV)*, 2017, pp. 1571–1576, doi: [10.1109/ivs.2017.7995933](https://doi.org/10.1109/ivs.2017.7995933).
39. D. Horn and S. Houben, "Evaluation of synthetic video data in machine learning approaches for parking space classification," in *Proc. IEEE Intelligent Vehicles Symp. (IV)*, 2018, pp. 2157–2162, doi: [10.1109/ivs.2018.8500453](https://doi.org/10.1109/ivs.2018.8500453).
40. P. L. de Almeida and E. E. Cardoso, "Synthetic images impact in parking spot classification using neural networks," in *Anais do Computer on the Beach*, vol. 16, 2025, pp. 113–120, doi: [10.14210/cotb.v16.p113-120](https://doi.org/10.14210/cotb.v16.p113-120).
41. J. Tremblay *et al.*, "Training deep networks with synthetic data: Bridging the reality gap by domain randomization," in *Proc. IEEE Conf. Computer Vision and Pattern Recognition Workshops (CVPRW)*, 2018, pp. 969–977. [Online]. Available: https://openaccess.thecvf.com/content_cvpr_2018_workshops/w14/html/Tremblay_Training_Deep_Networks_CVPR_2018_paper.html
42. W. Shao *et al.*, "FADACS: A few-shot adversarial domain adaptation architecture for context-aware parking availability sensing," arXiv:2007.08551, 2020. [Online]. Available: https://arxiv.org/abs/2007.08551
43. H. Qu, S. Liu, J. Li, Y. Zhou, and R. Liu, "Adaptation and learning to learn (ALL): An integrated approach for small-sample parking occupancy prediction," *Mathematics*, vol. 10, no. 12, Art. no. 2039, 2022, doi: [10.3390/math10122039](https://doi.org/10.3390/math10122039).
