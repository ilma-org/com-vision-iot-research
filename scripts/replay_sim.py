"""Replay the simulated test clip through the live loop and score it against ground truth.

    python scripts/replay_sim.py

1. Calibrate on the train clip (few-shot prototypes from K labeled frames).
2. Offline reference: classify the test clip frame by frame in one batch.
3. Live replay with vote=1 must match the offline predictions exactly (pipeline consistency check).
4. Live replay with several vote windows: accuracy, events vs true state changes, latency.
5. Write the annotated video and events for --video-vote to data/interim/live/.

Simulated numbers only check that the pipeline works. They are not research results.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from run_prototype import ensure_clip  # noqa: E402
from src.pipeline.calibrate import DEFAULT_OUT, calibrate  # noqa: E402
from src.pipeline.live import JsonlPublisher, run, score  # noqa: E402
from src.utils.budget import check_budget, report  # noqa: E402
from src.vision.fewshot.prototype import PrototypeClassifier, make_embedder  # noqa: E402
from src.vision.slots.crops import extract_clip, load_labels, load_phase, load_slots  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--k", type=int, default=8, help="labeled support frames")
    ap.add_argument("--strategy", default="uniform")
    ap.add_argument("--embedder", default="handcrafted", choices=["handcrafted", "r18"])
    ap.add_argument("--votes", type=int, nargs="+", default=[1, 3, 5])
    ap.add_argument("--video-vote", type=int, default=3)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--scene", help="scene yaml, for example simulation/scenes/lot_drive.yaml (cars drive in and out)")
    ap.add_argument("--out-dir", help="default: data/interim/live (or live_<scene name>)")
    a = ap.parse_args()
    group = Path(a.scene).stem if a.scene else "sim"
    if a.out_dir is None:
        a.out_dir = str(REPO / "data/interim" / ("live" if not a.scene else f"live_{group}"))

    print(report())
    train = ensure_clip("train", 0, a.n, False, a.scene, group)
    test = ensure_clip("test", 1, a.n, False, a.scene, group)
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = calibrate(train, DEFAULT_OUT, a.k, a.strategy, 0, a.embedder)
    print(f"calibrated on train: {a.embedder}, K={a.k} ({a.strategy}), support {meta['support_counts']}")

    # Offline reference with the same saved prototypes.
    clf, meta = PrototypeClassifier.load(DEFAULT_OUT)
    slots = load_slots(test)
    truth = load_labels(test, len(slots))
    crops, _ = extract_clip(test, size=meta["crop_size"])
    T, S = crops.shape[:2]
    offline = clf.predict(make_embedder(meta["embedder"])(crops.reshape(T * S, *crops.shape[2:]))).reshape(T, S)
    print(f"offline accuracy on test clip: {(offline == truth).mean():.4f}")

    clip = test / "clip.mp4"
    check_budget("data", extra_bytes=a.n * 30_000)
    rows = []
    for vote in a.votes:
        write = vote == a.video_vote
        pub = JsonlPublisher(out_dir / "events.jsonl", echo=False) if write else None
        res = run(clip, DEFAULT_OUT, vote=vote, every=a.every, publisher=pub,
                  out_video=out_dir / "replay.mp4" if write else None, truth=truth)
        if pub:
            pub.close()
        if vote == 1 and a.every == 1:
            assert (res["raw"] == offline).all(), "live predictions differ from offline predictions"
            print("consistency check: live vote=1 predictions equal the offline predictions exactly")
        sc = score(res, truth)
        phase = load_phase(test, S)
        if phase is not None:  # accuracy while no car moves in the slot vs while one drives in or out
            moving = np.isin(phase[: len(res["state"])], (2, 3))
            ok = res["state"] == truth[: len(res["state"])]
            sc["acc_static"], sc["acc_moving"], sc["moving_frac"] = (
                float(ok[~moving].mean()), float(ok[moving].mean()), float(moving.mean()))
        rows.append((vote, sc))

    print(f"\n{'vote':>4}{'acc':>8}{'raw acc':>9}{'events':>8}{'true chg':>9}{'missed':>7}{'lat mean':>9}{'lat max':>8}")
    for vote, s in rows:
        print(f"{vote:>4}{s['acc_state']:>8.3f}{s['acc_raw']:>9.3f}{s['events']:>8}{s['true_changes']:>9}"
              f"{s['missed']:>7}{s['lat_mean']:>9.1f}{s['lat_max']:>8}")
    if "acc_static" in rows[0][1]:
        print(f"\n{'vote':>4}{'acc static':>12}{'acc moving':>12}   (slot cells with a car driving in or out: "
              f"{rows[0][1]['moving_frac']:.1%})")
        for vote, s in rows:
            print(f"{vote:>4}{s['acc_static']:>12.3f}{s['acc_moving']:>12.3f}")
    print(f"\nvideo:  {out_dir / 'replay.mp4'}\nevents: {out_dir / 'events.jsonl'}")


if __name__ == "__main__":
    main()
