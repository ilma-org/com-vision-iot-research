"""Video-model prototype on the simulation: frame vs mean-pooled frames vs a pretrained video model.

Every arm classifies the same thing, the occupancy of a slot at the centre frame of an
L-frame window, with the same number of labeled windows (the budget).

    hc-frame    handcrafted embedding of the centre frame only        (image baseline)
    hc-mean     handcrafted embeddings averaged over the window       (control: plain noise averaging)
    r18-frame   ImageNet resnet18 on the centre frame                 (image baseline, pretrained)
    r18-mean    resnet18 embeddings averaged over the window          (control for r3d18)
    r3d18       Kinetics r3d_18 video model on the whole window       (video-input model)

Label rule: window label = occupancy of its centre frame. Windows where occupancy changes
inside ("mixed") are left out of the support set but stay in the test set.
Simulated numbers only check that the pipeline works. They are not research results.

    python scripts/run_video_prototype.py
    python scripts/run_video_prototype.py --arms hc-frame hc-mean      # no torch needed
"""
import argparse
import csv
import os
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
os.environ.setdefault("TORCH_HOME", str(REPO / "models/torch"))  # count weights in the models/ budget

from run_prototype import ensure_clip  # noqa: E402
from src.utils.budget import check_budget, report  # noqa: E402
from src.vision.fewshot.evaluate import run_trials  # noqa: E402
from src.vision.fewshot.prototype import HandcraftedEmbedder  # noqa: E402
from src.vision.slots.crops import extract_clip, load_labels, load_slots  # noqa: E402
from src.vision.video import windows as W  # noqa: E402

ALL_ARMS = ["hc-frame", "hc-mean", "r18-frame", "r18-mean", "r3d18"]


def cached(clip_dir: Path, name: str, key: str, fn):
    """Load features from data/interim/.../feat_<name>.npz when the key matches, else compute and save."""
    path = clip_dir / f"feat_{name}.npz"
    if path.exists():
        z = np.load(path)
        if str(z["key"]) == key:
            return z["x"]
    x = fn()
    check_budget("data", extra_bytes=x.nbytes)
    np.savez(path, x=x, key=key)
    return x


def frame_feats(crops, embedder):
    T, S = crops.shape[:2]
    return embedder(crops.reshape(T * S, *crops.shape[2:])).reshape(T, S, -1)


def build_arm(arm, clip_dir, crops, starts, length, threads, models):
    """Window features (W, S, D) for one arm and one clip."""
    key = f"{(clip_dir / 'clip.mp4').stat().st_size}-{crops.shape[0]}"
    S = crops.shape[1]

    def get(name):
        if name not in models:
            if name == "hc":
                models[name] = HandcraftedEmbedder()
            else:
                from src.vision.video.r3d import R3DEmbedder, ResNet18FrameEmbedder
                models[name] = R3DEmbedder(threads=threads) if name == "r3d" else ResNet18FrameEmbedder(threads=threads)
        return models[name]

    if arm.startswith(("hc-", "r18-")):
        name = arm.split("-")[0]
        ff = cached(clip_dir, f"{name}_frames", key, lambda: frame_feats(crops, get(name)))
        return W.centre_feats(ff, starts, length) if arm.endswith("frame") else W.pool_windows(ff, starts, length)

    def clip_feats():
        return np.stack([get("r3d")(W.tubes(crops, starts, length, s)) for s in range(S)], axis=1)

    return cached(clip_dir, f"r3d_L{length}", f"{key}-{length}-{starts[1] - starts[0]}", clip_feats)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arms", nargs="+", default=ALL_ARMS, choices=ALL_ARMS)
    ap.add_argument("--length", type=int, default=8, help="frames per window")
    ap.add_argument("--stride", type=int, default=8, help="frames between window starts")
    ap.add_argument("--frames", type=int, nargs="+", default=[1, 2, 4, 8], help="labeled windows (budgets)")
    ap.add_argument("--strategies", nargs="+", default=["consecutive", "uniform", "diverse", "change"])
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--n", type=int, default=600, help="frames per clip")
    ap.add_argument("--threads", type=int, default=0, help="torch threads (0 = default)")
    ap.add_argument("--force", action="store_true", help="re-render clips")
    a = ap.parse_args()

    print(report())
    train = ensure_clip("train", 0, a.n, a.force)
    test = ensure_clip("test", 1, a.n, a.force)
    crops_tr, thumbs_tr = extract_clip(train)
    crops_te, _ = extract_clip(test)
    S = crops_tr.shape[1]
    y_tr_frames = load_labels(train, S)
    y_te_frames = load_labels(test, S)
    assert crops_tr.shape[0] == y_tr_frames.shape[0] and crops_te.shape[0] == y_te_frames.shape[0]

    st_tr = W.window_starts(len(crops_tr), a.length, a.stride)
    st_te = W.window_starts(len(crops_te), a.length, a.stride)
    y_tr, mixed_tr = W.window_labels(y_tr_frames, st_tr, a.length)
    y_te, mixed_te = W.window_labels(y_te_frames, st_te, a.length)
    th_tr = W.window_thumbs(thumbs_tr, st_tr, a.length)
    print(f"windows: {len(st_tr)} train, {len(st_te)} test, length {a.length}, stride {a.stride}; "
          f"mixed (change inside window): train {mixed_tr.mean():.1%}, test {mixed_te.mean():.1%}")
    print("label rule: centre frame; mixed windows excluded from support, kept in test")

    results, models = {}, {}
    for arm in a.arms:
        t0 = time.time()
        f_tr = build_arm(arm, train, crops_tr, st_tr, a.length, a.threads, models)
        f_te = build_arm(arm, test, crops_te, st_te, a.length, a.threads, models)
        print(f"[{arm}] features {f_tr.shape} + {f_te.shape} in {time.time() - t0:.1f}s")
        results[arm] = run_trials(f_tr, y_tr, th_tr, f_te, y_te, a.strategies, a.frames, a.trials,
                                  vote_window=1, train_mask=~mixed_tr)

    print(f"\naccuracy (mean±std over {a.trials} random support sets); budget = labeled windows, "
          f"~{S // 2} crops per class per window")
    print(f"{'strategy':<13}{'windows':>8}" + "".join(f"{arm:>16}" for arm in a.arms))
    n_rows = len(results[a.arms[0]])
    for i in range(n_rows):
        r0 = results[a.arms[0]][i]
        cells = "".join(f"{results[arm][i]['acc']:>9.3f}±{results[arm][i]['acc_std']:.3f}" for arm in a.arms)
        print(f"{r0['strategy']:<13}{r0['frames']:>8}{cells}")

    check_budget("experiments")
    res = REPO / "experiments/results" / f"video_L{a.length}_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    with open(res, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["arm", "strategy", "windows", "acc", "acc_std", "f1", "f1_std"])
        for arm in a.arms:
            for r in results[arm]:
                w.writerow([arm, r["strategy"], r["frames"], f"{r['acc']:.4f}", f"{r['acc_std']:.4f}",
                            f"{r['f1']:.4f}", f"{r['f1_std']:.4f}"])
    print(f"\nresults: {res.relative_to(REPO)}")


if __name__ == "__main__":
    main()
