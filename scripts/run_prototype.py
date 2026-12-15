"""End-to-end prototype: render -> extract slot crops -> sample support frames -> few-shot classify -> table.

    python scripts/run_prototype.py                 # handcrafted embedder, no torch
    python scripts/run_prototype.py --embedder resnet18

Clips go to data/interim/sim/{train,test}. The split is by clip (different seeds), never by frame.
Simulated numbers only check that the pipeline works. They are not research results.
"""
import argparse
import csv
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.utils.budget import check_budget, report  # noqa: E402
from src.vision.fewshot.evaluate import run_trials  # noqa: E402
from src.vision.fewshot.prototype import HandcraftedEmbedder, TimmEmbedder  # noqa: E402
from src.vision.slots.crops import extract_clip, load_labels, load_slots  # noqa: E402


def ensure_clip(name: str, seed: int, n: int, force: bool, scene: str = None, group: str = "sim") -> Path:
    """Render data/interim/<group>/<name> with the simulator if it is missing. scene: a scene yaml path."""
    out = REPO / "data/interim" / group / name
    if force or not (out / "clip.mp4").exists():
        cmd = [sys.executable, str(REPO / "simulation/scripts/render.py"), "--out", str(out),
               "--n", str(n), "--seed", str(seed), "--preview"]
        if scene:
            cmd += ["--scene", str(scene)]
        subprocess.run(cmd, check=True)
    return out


def embed_clip(clip_dir: Path, embedder):
    crops, thumbs = extract_clip(clip_dir)
    T, S = crops.shape[:2]
    feats = embedder(crops.reshape(T * S, *crops.shape[2:])).reshape(T, S, -1)
    labels = load_labels(clip_dir, len(load_slots(clip_dir)))
    assert feats.shape[0] == labels.shape[0], (
        f"{clip_dir}: video has {feats.shape[0]} frames but labels.csv has {labels.shape[0]}")
    return feats, thumbs, labels


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--embedder", default="handcrafted", help="handcrafted or a timm model name, for example resnet18")
    ap.add_argument("--frames", type=int, nargs="+", default=[1, 2, 4, 8], help="labeled support frames (budgets)")
    ap.add_argument("--strategies", nargs="+", default=["consecutive", "uniform", "random", "diverse", "change"])
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--vote", type=int, default=5, help="majority vote window (frames) at inference")
    ap.add_argument("--n", type=int, default=600, help="frames per clip")
    ap.add_argument("--force", action="store_true", help="re-render clips")
    a = ap.parse_args()

    print(report())
    train = ensure_clip("train", 0, a.n, a.force)
    test = ensure_clip("test", 1, a.n, a.force)

    embedder = HandcraftedEmbedder() if a.embedder == "handcrafted" else TimmEmbedder(a.embedder)
    t0 = time.time()
    tr_f, tr_thumbs, tr_y = embed_clip(train, embedder)
    te_f, _, te_y = embed_clip(test, embedder)
    print(f"embedded {tr_f.shape[0] + te_f.shape[0]} frames x {tr_f.shape[1]} slots in {time.time() - t0:.1f}s "
          f"({a.embedder}, dim {tr_f.shape[2]})")
    print(f"occupied fraction: train {tr_y.mean():.2f}, test {te_y.mean():.2f}")

    rows = run_trials(tr_f, tr_y, tr_thumbs, te_f, te_y, a.strategies, a.frames, a.trials, a.vote)

    print(f"\n{'strategy':<13}{'frames':>7}{'~shots/cls':>11}{'acc':>14}{'f1':>14}{'acc+vote':>10}")
    for r in rows:
        print(f"{r['strategy']:<13}{r['frames']:>7}{r['shots_per_class_approx']:>11}"
              f"{r['acc']:>8.3f}±{r['acc_std']:.3f}{r['f1']:>8.3f}±{r['f1_std']:.3f}{r['acc_vote']:>10.3f}")

    check_budget("experiments")
    res = REPO / "experiments/results" / f"prototype_{a.embedder}_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    with open(res, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nresults: {res.relative_to(REPO)}")


if __name__ == "__main__":
    main()
