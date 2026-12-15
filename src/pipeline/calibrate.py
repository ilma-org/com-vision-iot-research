"""Calibrate a camera: fit few-shot prototypes from labeled frames and save them.

    python -m src.pipeline.calibrate --clip data/interim/sim/train

The clip dir needs clip.mp4, slots.json and labels.csv (the format the simulator writes).
K frames are picked with a sampling strategy. Every slot in those frames is a labeled support crop.
The file goes to models/checkpoints/ (git-ignored) with metadata the live loop checks at start-up.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from src.utils.budget import check_budget
from src.vision.fewshot.prototype import PrototypeClassifier, make_embedder
from src.vision.sampling.samplers import SAMPLERS
from src.vision.slots.crops import extract_clip, load_labels, load_slots

REPO = Path(__file__).resolve().parents[2]
DEFAULT_OUT = REPO / "models/checkpoints/prototypes.npz"


def roi_hash(slots: list) -> str:
    """Short hash of the slot ROIs. The live loop refuses prototypes made for different ROIs."""
    return hashlib.sha1(json.dumps([s["roi"] for s in slots]).encode()).hexdigest()[:12]


def calibrate(clip_dir, out=DEFAULT_OUT, k: int = 8, strategy: str = "uniform", seed: int = 0,
              embedder_name: str = "handcrafted", crop_size: int = 64) -> dict:
    clip_dir = Path(clip_dir)
    slots = load_slots(clip_dir)
    crops, thumbs = extract_clip(clip_dir, size=crop_size)
    labels = load_labels(clip_dir, len(slots))
    if crops.shape[0] != labels.shape[0]:
        raise ValueError(f"video has {crops.shape[0]} frames but labels.csv has {labels.shape[0]}")
    rng = np.random.default_rng(seed)
    idx = SAMPLERS[strategy](len(crops), k, rng, thumbs=thumbs)
    embedder = make_embedder(embedder_name)
    support_x = embedder(crops[idx].reshape(-1, *crops.shape[2:]))
    support_y = labels[idx].reshape(-1).astype(int)
    clf = PrototypeClassifier().fit(support_x, support_y)
    meta = {
        "embedder": embedder_name, "crop_size": crop_size,
        "image_size": json.loads((clip_dir / "slots.json").read_text())["image_size"],
        "roi_hash": roi_hash(slots), "slots": slots,
        "strategy": strategy, "k": k, "seed": seed, "support_frames": idx.tolist(),
        "support_counts": {"empty": int((support_y == 0).sum()), "occupied": int((support_y == 1).sum())},
    }
    out = Path(out)
    check_budget("models", extra_bytes=1_000_000)
    out.parent.mkdir(parents=True, exist_ok=True)
    clf.save(out, meta)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clip", required=True, help="labeled clip directory")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--k", type=int, default=8, help="labeled support frames")
    ap.add_argument("--strategy", default="uniform", choices=list(SAMPLERS))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--embedder", default="handcrafted", choices=["handcrafted", "r18"])
    a = ap.parse_args()
    m = calibrate(a.clip, a.out, a.k, a.strategy, a.seed, a.embedder)
    print(f"saved {a.out}: {m['embedder']}, {m['k']} frames ({m['strategy']}), "
          f"support {m['support_counts']}, roi_hash {m['roi_hash']}")


if __name__ == "__main__":
    main()
