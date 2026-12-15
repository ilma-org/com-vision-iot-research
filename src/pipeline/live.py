"""Live slot monitor: read a stream, classify every slot, emit an event when a slot changes state.

    python -m src.pipeline.calibrate --clip data/interim/sim/train          # once per camera
    python -m src.pipeline.live --source data/interim/sim/test/clip.mp4 --out live.mp4
    python -m src.pipeline.live --source 0                                   # webcam
    python -m src.pipeline.live --source rtsp://host/stream --mqtt broker:1883

Sources: a video file, a camera index, or an RTSP/HTTP URL (anything cv2.VideoCapture opens).
For files the clock is frame index / fps, so replays are deterministic.

opencv-python-headless has no window support. Use --out to write an annotated video, or --show
if your OpenCV build has a GUI.
"""
import argparse
import json
import sys
import time
from collections import deque
from pathlib import Path

import cv2
import numpy as np

from src.pipeline.calibrate import DEFAULT_OUT, roi_hash
from src.vision.fewshot.prototype import PrototypeClassifier, make_embedder
from src.vision.slots.crops import crop_slots, load_labels

REPO = Path(__file__).resolve().parents[2]
STATE_NAME = {0: "empty", 1: "occupied"}


class FrameGate:
    """Decide which frames to process: every Nth frame, plus any frame that changed a lot.

    The change test is the mean absolute difference of 24x24 thumbnails against the last processed frame.
    """

    def __init__(self, every: int = 1, change_thr: float = 0.0):
        self.every, self.change_thr, self.last = max(every, 1), change_thr, None

    def __call__(self, idx: int, frame: np.ndarray) -> bool:
        thumb = cv2.resize(frame, (24, 24), interpolation=cv2.INTER_AREA).astype(np.float32)
        take = self.last is None or idx % self.every == 0
        if not take and self.change_thr > 0:
            take = float(np.abs(thumb - self.last).mean()) > self.change_thr
        if take:
            self.last = thumb
        return take


class SlotMonitor:
    """Per-frame slot classification with a causal majority vote over the last `vote` processed frames."""

    def __init__(self, slots, embedder, clf, crop_size: int = 64, vote: int = 3):
        self.slots, self.embedder, self.clf, self.crop_size = slots, embedder, clf, crop_size
        self.hist = [deque(maxlen=max(vote, 1)) for _ in slots]
        self.state = np.full(len(slots), -1, dtype=int)

    def update(self, frame: np.ndarray):
        """Returns (raw predictions, voted states). Ties keep the previous state."""
        crops = crop_slots(frame, self.slots, self.crop_size)
        raw = self.clf.predict(self.embedder(crops))
        new = np.empty(len(self.slots), dtype=int)
        for i, p in enumerate(raw):
            self.hist[i].append(int(p))
            ones, n = sum(self.hist[i]), len(self.hist[i])
            if ones * 2 > n:
                new[i] = 1
            elif ones * 2 < n:
                new[i] = 0
            else:
                new[i] = self.state[i] if self.state[i] >= 0 else int(p)
        return raw, new


class JsonlPublisher:
    """Write one JSON object per event to a file and/or stdout."""

    def __init__(self, path=None, echo: bool = True):
        self.f = open(path, "w") if path else None
        self.echo = echo

    def __call__(self, event: dict):
        line = json.dumps(event)
        if self.f:
            self.f.write(line + "\n")
        if self.echo:
            print(line, flush=True)

    def close(self):
        if self.f:
            self.f.close()


class MqttPublisher:
    """Publish each event to <topic>/<slot> as JSON. Needs paho-mqtt and a broker. Not tested here."""

    def __init__(self, host_port: str, topic: str = "parking/slots"):
        try:
            import paho.mqtt.client as mqtt
            from paho.mqtt.enums import CallbackAPIVersion
        except ImportError:
            sys.exit("--mqtt needs paho-mqtt: pip install paho-mqtt")
        host, _, port = host_port.partition(":")
        self.topic = topic
        self.client = mqtt.Client(CallbackAPIVersion.VERSION2)
        self.client.connect(host, int(port or 1883), 60)
        self.client.loop_start()

    def __call__(self, event: dict):
        self.client.publish(f"{self.topic}/{event['slot']}", json.dumps(event), qos=1)

    def close(self):
        self.client.disconnect()
        self.client.loop_stop()


def read_frames(source, retries: int = 3):
    """Yield (index, time in seconds, frame). Files use frame index / fps. Streams use the wall clock."""
    src = int(source) if str(source).isdigit() else str(source)
    is_file = isinstance(src, str) and Path(src).exists()
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise IOError(f"cannot open source {source!r}")
    fps = (cap.get(cv2.CAP_PROP_FPS) or 10.0) if is_file else 0.0
    idx, fails, t0 = 0, 0, time.monotonic()
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                if is_file:
                    return
                fails += 1
                if fails > retries:
                    return
                cap.release()
                time.sleep(1)
                cap = cv2.VideoCapture(src)
                continue
            fails = 0
            yield idx, (idx / fps if is_file else time.monotonic() - t0), frame
            idx += 1
    finally:
        cap.release()


def source_fps(source) -> float:
    """fps of a file source, else 10.0."""
    if not Path(str(source)).exists():
        return 10.0
    cap = cv2.VideoCapture(str(source))
    fps = cap.get(cv2.CAP_PROP_FPS) or 10.0
    cap.release()
    return fps


def annotate(frame, slots, state, t, truth=None):
    """Draw slot boxes: red = occupied, green = empty. Yellow inner box = disagrees with ground truth."""
    vis = frame.copy()
    for s, st in zip(slots, state):
        x0, y0, x1, y1 = s["roi"]
        col = (0, 0, 255) if st == 1 else (0, 200, 0) if st == 0 else (128, 128, 128)
        cv2.rectangle(vis, (x0, y0), (x1, y1), col, 1)
        cv2.putText(vis, str(s["id"]), (x0 + 2, y0 + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, col, 1)
        if truth is not None and st >= 0 and st != truth[s["id"]]:
            cv2.rectangle(vis, (x0 + 3, y0 + 3), (x1 - 3, y1 - 3), (0, 255, 255), 2)
    cv2.putText(vis, f"t={t:6.1f}s  occupied {int((state == 1).sum())}/{len(slots)}", (8, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    return vis


def run(source, model_path=DEFAULT_OUT, vote: int = 3, every: int = 1, change_thr: float = 0.0,
        realtime: bool = False, max_frames=None, publisher=None, out_video=None, show: bool = False,
        truth=None, slots_override=None) -> dict:
    """Process a stream. Returns per-frame arrays and the event list.

    truth: optional (frames, slots) bool array. Only used to mark disagreements in the output video.
    """
    clf, meta = PrototypeClassifier.load(model_path)
    slots = meta["slots"]
    if slots_override is not None and roi_hash(slots_override) != meta["roi_hash"]:
        raise ValueError("slot ROIs differ from the ones the prototypes were calibrated with. Re-run calibrate.")
    monitor = SlotMonitor(slots, make_embedder(meta["embedder"]), clf, meta["crop_size"], vote)
    gate = FrameGate(every, change_thr)

    raws, states, processed, events = [], [], [], []
    writer, fps, t_wall0 = None, 10.0, time.monotonic()
    try:
        for idx, t, frame in read_frames(source):
            if max_frames is not None and idx >= max_frames:
                break
            if idx == 0:
                h, w = frame.shape[:2]
                if [w, h] != list(meta["image_size"]):
                    raise ValueError(f"frame size {[w, h]} differs from calibrated {meta['image_size']}")
                if out_video:
                    fps = source_fps(source)
                    writer = cv2.VideoWriter(str(out_video), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
                    if not writer.isOpened():
                        raise IOError(f"cannot open video writer for {out_video}")
            took = gate(idx, frame)
            raw_row = np.full(len(slots), -1, dtype=int)
            if took:
                raw_row, new = monitor.update(frame)
                for i, (old, cur) in enumerate(zip(monitor.state, new)):
                    if old != cur:
                        ev = {"t": round(t, 3), "frame": idx, "slot": slots[i]["id"],
                              "state": STATE_NAME[int(cur)], "kind": "init" if old < 0 else "change"}
                        events.append(ev)
                        if publisher:
                            publisher(ev)
                monitor.state = new
            raws.append(raw_row)
            states.append(monitor.state.copy())
            processed.append(took)
            if writer or show:
                vis = annotate(frame, slots, monitor.state, t, None if truth is None or idx >= len(truth) else truth[idx])
                if writer:
                    writer.write(vis)
                if show:
                    try:
                        cv2.imshow("slots", vis)
                        cv2.waitKey(1)
                    except (cv2.error, AttributeError):
                        print("no GUI in this OpenCV build (headless). Use --out to write a video.", file=sys.stderr)
                        show = False
            if realtime and Path(str(source)).exists():
                time.sleep(max(0.0, t_wall0 + t - time.monotonic()))
    except KeyboardInterrupt:
        pass
    finally:
        if writer:
            writer.release()
    return {"raw": np.array(raws), "state": np.array(states), "processed": np.array(processed),
            "events": events, "fps": fps}


def score(result: dict, truth: np.ndarray) -> dict:
    """Compare a run with ground truth (frames, slots) bool: accuracy, flicker, and event latency in frames."""
    state, raw, proc, events = result["state"], result["raw"], result["processed"], result["events"]
    T = min(len(state), len(truth))
    truth = truth[:T].astype(int)
    p = proc[:T]
    changes = [e for e in events if e["kind"] == "change"]
    true_changes = [(f, s, int(truth[f, s])) for s in range(truth.shape[1]) for f in range(1, T)
                    if truth[f, s] != truth[f - 1, s]]
    lat, missed = [], 0
    for f, s, v in true_changes:
        nxt = next((g for g in range(f + 1, T) if truth[g, s] != truth[f, s]), T)
        hits = [e["frame"] for e in changes if e["slot"] == s and f <= e["frame"] < nxt
                and e["state"] == STATE_NAME[v]]
        if hits:
            lat.append(min(hits) - f)
        else:
            missed += 1
    return {
        "frames": T, "processed": int(p.sum()),
        "acc_state": float((state[:T][p] == truth[p]).mean()),
        "acc_all": float((state[:T] == truth).mean()),  # state held between processed frames
        "acc_raw": float((raw[:T][p] == truth[p]).mean()),
        "true_changes": len(true_changes), "events": len(changes), "missed": missed,
        "lat_mean": float(np.mean(lat)) if lat else float("nan"), "lat_max": int(max(lat)) if lat else 0,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True, help="video file, camera index, or stream URL")
    ap.add_argument("--model", default=str(DEFAULT_OUT), help="prototypes file from src.pipeline.calibrate")
    ap.add_argument("--vote", type=int, default=3, help="majority vote over the last N processed frames")
    ap.add_argument("--every", type=int, default=1, help="process every Nth frame")
    ap.add_argument("--change-thr", type=float, default=0.0, help="also process a frame if it changed more than this")
    ap.add_argument("--realtime", action="store_true", help="pace file playback to its fps")
    ap.add_argument("--max-frames", type=int)
    ap.add_argument("--out", help="write annotated video here")
    ap.add_argument("--events", help="write events as JSON lines here")
    ap.add_argument("--mqtt", help="publish events to host[:port]")
    ap.add_argument("--topic", default="parking/slots")
    ap.add_argument("--show", action="store_true", help="show a window (needs a GUI build of OpenCV)")
    ap.add_argument("--quiet", action="store_true", help="do not print events")
    a = ap.parse_args()

    pubs = [JsonlPublisher(a.events, echo=not a.quiet)]
    if a.mqtt:
        pubs.append(MqttPublisher(a.mqtt, a.topic))

    def publish(ev):
        for p in pubs:
            p(ev)

    truth = None
    labels_csv = Path(str(a.source)).parent / "labels.csv"
    if Path(str(a.source)).exists() and labels_csv.exists():
        n_slots = len(PrototypeClassifier.load(a.model)[1]["slots"])
        truth = load_labels(labels_csv.parent, n_slots)
    res = run(a.source, a.model, a.vote, a.every, a.change_thr, a.realtime, a.max_frames, publish, a.out,
              a.show, truth)
    for p in pubs:
        p.close()
    print(f"processed {int(res['processed'].sum())}/{len(res['processed'])} frames, {len(res['events'])} events",
          file=sys.stderr)
    if truth is not None:
        print("vs labels.csv:", json.dumps(score(res, truth)), file=sys.stderr)


if __name__ == "__main__":
    main()
