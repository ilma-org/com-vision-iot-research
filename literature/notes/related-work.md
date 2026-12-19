# Related work (working notes)

Source: a Gemini conversation plus a web check on 2026-12-14. Mark every entry as verified only after reading the paper. Do not add an entry to `references.bib` before that.

## Checked: paper exists

| Paper | Link | Relevance | Notes |
|---|---|---|---|
| FADACS: Few-Shot Adversarial Domain Adaptation for Parking Availability Sensing (PerCom 2021) | https://arxiv.org/abs/2007.08551 | Few-shot + parking, but sensor time series, not camera | Abstract and snippets only. |
| Few shot clustering for indoor occupancy detection with extremely low-quality images from battery free cameras (SCFC) | https://arxiv.org/abs/2008.05654 | Few-shot + image occupancy, indoor, Siamese | Gemini said it uses SSIM frame sampling and 5+5 labeled images. Not confirmed. Read the paper. |
| Few-shot generative domain adaptation for PKLot (BRACIS 2025) | https://www.ppgia.pucpr.br/~jean.barddal/assets/pdf/2025_BRACIS_PKLOT.pdf | **Closest to this project.** Few-shot, fixed camera, PKLot, about 256 labeled samples | Found by web check, not by Gemini. Read first. |
| Evaluation of Different Annotation Strategies for Deployment of Parking Spaces Classification Systems (arXiv 2022) | https://arxiv.org/abs/2207.11372 | Fine-tune to a target lot with under 1,000 labels | Found by web check. Title corrected on 2026-12-19 (it was listed as "Parking lot adaptation with low-precision annotations"). |

## From Gemini, not checked

- Few-Shot Object Localization on CARPK (arXiv 2024)
- Predictive Spatio-Temporal Scene Graphs for Semi-Static Scenes (arXiv 2026), few-shot prompting on PKLot
- MC-BEVRO (arXiv 2025)
- University parking monitoring with YOLOv11 (MDPI AI 2026)
- Early Parking Availability Prediction from Dashcam Videos (MDPI 2026)
- ALL / FedFOMAML parking occupancy (Mathematics 2022)
- OTAM few-shot video classification (CVPR 2020), InfoShot (2026), CFOCNet, Few-shot counting with Hough Matching (2023)

## Gap claim: weaker than Gemini said

Gemini stated that no paper combines fixed-camera parking, few-shot learning and video frame sampling. The web check found the BRACIS 2025 and 2207.11372 papers, so "few-shot on a fixed-camera parking lot" is not empty. What still looks open is the combination with **video frame sampling** as a studied variable (which frames to label or process, and how few). Confirm with a proper search before claiming it in the report.

## Next

- Update 2026-12-19: every entry above, including the Gemini leads, was checked to exist. Results, the comparison and verified references are in `docs/slides/literature-review.md` and `literature/references.bib`.
- Read BRACIS 2025 and 2207.11372 fully. Reuse their protocol (cross-lot, k labeled samples) so your numbers compare.
- Verify the unchecked entries, then add them to `references.bib`.
- Benchmark datasets to cite: PKLot, CNRPark+EXT, CARPK.
