import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from simulation.scripts.render import render_clip  # noqa: E402
from src.pipeline.calibrate import calibrate  # noqa: E402
from src.pipeline.live import FrameGate, SlotMonitor, run, score  # noqa: E402
from src.vision.fewshot.prototype import PrototypeClassifier, make_embedder  # noqa: E402
from src.vision.slots.crops import extract_clip, load_labels, load_slots  # noqa: E402


def make_clip(path: Path, n: int, steady: bool = False) -> Path:
    """Write a tiny simulator clip dir: clip.mp4, slots.json, labels.csv."""
    cfg = yaml.safe_load((REPO / "simulation/scenes/lot.yaml").read_text())
    if steady:  # no arrivals, constant light, little noise: predictions should not flip
        cfg["dynamics"] = {"p_init": 0.5, "p_arrive": 0.0, "p_leave": 0.0}
        cfg["light"].update(elev_min=45, elev_max=45, az_start=0, az_end=0, bright_min=0.8, bright_max=0.8)
        cfg["noise"] = {"sigma": [1, 1], "blur_prob": 0.0}
    cam, slots, frames = render_clip(cfg, n, seed=3)
    path.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(path / "clip.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 10, (cam.w, cam.h))
    assert writer.isOpened()
    rows = [["frame", "slot", "occupied"]]
    for t, (img, occ) in enumerate(frames):
        writer.write(img)
        rows += [[t, s, int(o)] for s, o in enumerate(occ)]
    writer.release()
    with open(path / "labels.csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)
    (path / "slots.json").write_text(json.dumps({"image_size": [cam.w, cam.h], "slots": slots}))
    return path


def test_frame_gate_every_and_change():
    gate = FrameGate(every=3)
    frame = np.zeros((40, 40, 3), dtype=np.uint8)
    assert [gate(i, frame) for i in range(7)] == [True, False, False, True, False, False, True]
    gate = FrameGate(every=100, change_thr=10)
    assert gate(0, frame)
    assert not gate(1, frame)
    assert gate(2, np.full((40, 40, 3), 200, dtype=np.uint8))  # big change triggers a frame


class _Script:
    """Stub classifier: returns scripted predictions, one array per call."""

    def __init__(self, rows):
        self.rows = iter(rows)

    def predict(self, feats):
        return np.array(next(self.rows))


def test_monitor_vote_and_tie_keeps_previous_state():
    slots = [{"id": 0, "roi": [0, 0, 10, 10]}]
    frame = np.zeros((20, 20, 3), dtype=np.uint8)
    emb = lambda crops: np.zeros((len(crops), 1), dtype=np.float32)  # noqa: E731
    mon = SlotMonitor(slots, emb, _Script([[1], [1], [0], [0], [0]]), crop_size=8, vote=2)
    states = []
    for _ in range(5):
        _, new = mon.update(frame)
        mon.state = new
        states.append(int(new[0]))
    # windows: [1] [1,1] [1,0] tie keeps 1, [0,0] -> 0, [0,0] -> 0
    assert states == [1, 1, 1, 0, 0]


def test_prototype_save_load_roundtrip(tmp_path):
    clf = PrototypeClassifier().fit(np.array([[1, 0], [0, 1]], dtype=np.float32), np.array([0, 1]))
    clf.save(tmp_path / "p.npz", {"a": 1})
    clf2, meta = PrototypeClassifier.load(tmp_path / "p.npz")
    assert meta == {"a": 1}
    q = np.array([[0.9, 0.1], [0.1, 0.9]], dtype=np.float32)
    assert (clf.predict(q) == clf2.predict(q)).all()


def test_live_vote1_matches_offline_predictions(tmp_path):
    clip = make_clip(tmp_path / "clip", 20)
    model = tmp_path / "p.npz"
    calibrate(clip, model, k=4, strategy="uniform", seed=0)
    clf, meta = PrototypeClassifier.load(model)
    crops, _ = extract_clip(clip, size=meta["crop_size"])
    T, S = crops.shape[:2]
    offline = clf.predict(make_embedder(meta["embedder"])(crops.reshape(T * S, *crops.shape[2:]))).reshape(T, S)
    res = run(clip / "clip.mp4", model, vote=1, every=1)
    assert res["processed"].all()
    np.testing.assert_array_equal(res["raw"], offline)
    np.testing.assert_array_equal(res["state"], offline)


def test_events_are_only_state_flips(tmp_path):
    clip = make_clip(tmp_path / "steady", 12, steady=True)
    model = tmp_path / "p.npz"
    calibrate(clip, model, k=4, strategy="uniform", seed=0)
    res = run(clip / "clip.mp4", model, vote=1, every=1)
    n_slots = len(load_slots(clip))
    kinds = [e["kind"] for e in res["events"]]
    assert kinds.count("init") == n_slots and "change" not in kinds
    # general rule: replaying events reproduces the final state, and every change really flips a slot
    last = {}
    for e in res["events"]:
        if e["kind"] == "change":
            assert last[e["slot"]] != e["state"]
        last[e["slot"]] = e["state"]


def test_roi_mismatch_is_refused(tmp_path):
    clip = make_clip(tmp_path / "clip", 8)
    model = tmp_path / "p.npz"
    calibrate(clip, model, k=2, strategy="uniform", seed=0)
    moved = [dict(s, roi=[s["roi"][0] + 1] + s["roi"][1:]) for s in load_slots(clip)]
    with pytest.raises(ValueError, match="ROIs differ"):
        run(clip / "clip.mp4", model, slots_override=moved, max_frames=2)


def test_score_latency_and_missed():
    truth = np.zeros((10, 2), dtype=bool)
    truth[4:, 0] = True            # slot 0 becomes occupied at frame 4
    truth[6:, 1] = True            # slot 1 becomes occupied at frame 6, never reported
    state = np.zeros((10, 2), dtype=int)
    state[7:, 0] = 1               # reported 3 frames late
    events = [{"frame": 7, "slot": 0, "state": "occupied", "kind": "change"}]
    res = {"state": state, "raw": state, "processed": np.ones(10, dtype=bool), "events": events}
    s = score(res, truth)
    assert s["true_changes"] == 2 and s["missed"] == 1 and s["lat_mean"] == 3 and s["lat_max"] == 3
