# Data

Contents of `raw/`, `interim/`, `processed/` and `external/` are git-ignored. Create the subfolders below locally. Record the download or capture source for each dataset here.

```
raw/videos/<camera_id>/<date>.mp4      Original parking lot recordings
raw/annotations/<camera_id>.json       Slot polygons and labels (occupied / empty)
interim/sim/{train,test}/              Synthetic clips: clip.mp4, slots.json (fixed ROIs),
                                       labels.csv (frame,slot,occupied), meta.json
interim/frames/<camera_id>/            Frames sampled from video (see src/vision/sampling)
processed/slots/<camera_id>/           Per-slot crops
processed/fewshot/support/             Labeled support set (K shots per class)
processed/fewshot/query/               Evaluation set
external/                              Public datasets (for example PKLot, CNRPark+EXT)
```

## Rules

- Split by time or by camera, never by random frame. Neighbouring video frames are near duplicates and leak between train and test.
- Fix the random seed and the list of support samples in `configs/fewshot/`, so every run uses the same K shots.
