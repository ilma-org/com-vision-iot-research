"""Slot crops from a fixed camera clip."""
import csv
import json
from pathlib import Path

import cv2
import numpy as np


def load_slots(clip_dir) -> list:
    """Slot list from slots.json: [{"id", "roi": [x0, y0, x1, y1], "polygon"}, ...]."""
    return json.loads((Path(clip_dir) / "slots.json").read_text())["slots"]


def load_labels(clip_dir, n_slots: int) -> np.ndarray:
    """labels.csv -> bool array (frames, slots)."""
    with open(Path(clip_dir) / "labels.csv") as f:
        rows = list(csv.DictReader(f))
    n_frames = max(int(r["frame"]) for r in rows) + 1
    y = np.zeros((n_frames, n_slots), dtype=bool)
    for r in rows:
        y[int(r["frame"]), int(r["slot"])] = r["occupied"] == "1"
    return y


def load_phase(clip_dir, n_slots: int):
    """motion.csv -> int array (frames, slots): 0 empty, 1 parked, 2 arriving, 3 leaving. None if no file."""
    path = Path(clip_dir) / "motion.csv"
    if not path.exists():
        return None
    with open(path) as f:
        rows = list(csv.DictReader(f))
    n_frames = max(int(r["frame"]) for r in rows) + 1
    ph = np.zeros((n_frames, n_slots), dtype=int)
    for r in rows:
        ph[int(r["frame"]), int(r["slot"])] = int(r["phase"])
    return ph


def crop_slots(frame: np.ndarray, slots: list, size: int = 64) -> np.ndarray:
    """Crop every slot ROI and resize to (size, size). Returns (slots, size, size, 3) uint8."""
    out = np.empty((len(slots), size, size, 3), dtype=np.uint8)
    for i, s in enumerate(slots):
        x0, y0, x1, y1 = s["roi"]
        if x1 <= x0 or y1 <= y0:
            raise ValueError(f"empty ROI for slot {s['id']}: {s['roi']}")
        out[i] = cv2.resize(frame[y0:y1, x0:x1], (size, size), interpolation=cv2.INTER_AREA)
    return out


def extract_clip(clip_dir, size: int = 64, thumb: int = 24):
    """Read clip.mp4 once. Returns crops (T, S, size, size, 3) and thumbnails (T, thumb*thumb*3) float32.

    Thumbnails are tiny whole-frame images, used by the samplers to judge frame difference.
    """
    clip_dir = Path(clip_dir)
    slots = load_slots(clip_dir)
    cap = cv2.VideoCapture(str(clip_dir / "clip.mp4"))
    if not cap.isOpened():
        raise IOError(f"cannot open {clip_dir / 'clip.mp4'}")
    crops, thumbs = [], []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        crops.append(crop_slots(frame, slots, size))
        thumbs.append(cv2.resize(frame, (thumb, thumb), interpolation=cv2.INTER_AREA).astype(np.float32).ravel())
    cap.release()
    return np.stack(crops), np.stack(thumbs)
