"""Render a synthetic parking lot clip with a fixed camera.

Boxes stand in for cars. A 3D box is projected with OpenCV and drawn as flat
shaded faces. Slot occupancy follows a Markov arrive/leave process, and
lighting drifts across the clip like a day cycle.

Outputs in --out:
    clip.mp4     rendered video
    slots.json   fixed slot ROIs (pixel boxes) and footprint polygons
    labels.csv   frame,slot,occupied
    motion.csv   frame,slot,phase (0 empty, 1 parked, 2 arriving, 3 leaving), motion scenes only
    meta.json    seed, frame count, scene file

Example:
    python simulation/scripts/render.py --out data/interim/sim/train --n 600 --seed 0 --preview
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from src.utils.budget import check_budget  # noqa: E402

BYTES_PER_FRAME_ESTIMATE = 80_000  # conservative size of one mp4 frame with noise
PALETTE = np.array(
    [(235, 235, 235), (30, 30, 30), (170, 170, 175), (40, 40, 190), (170, 70, 30),
     (60, 120, 60), (50, 170, 200), (110, 110, 110)], dtype=np.float32)  # BGR
FACES = [  # corner indices (0-3 bottom, 4-7 top) and outward normal
    ([4, 5, 6, 7], (0, 0, 1)),
    ([0, 1, 5, 4], (0, -1, 0)),
    ([1, 2, 6, 5], (1, 0, 0)),
    ([2, 3, 7, 6], (0, 1, 0)),
    ([3, 0, 4, 7], (-1, 0, 0)),
]


class Camera:
    def __init__(self, cfg):
        img = cfg["image"]
        self.w, self.h = img["width"], img["height"]
        f = img["focal"]
        self.K = np.array([[f, 0, self.w / 2], [0, f, self.h / 2], [0, 0, 1]], dtype=np.float64)
        c = np.array(cfg["camera"]["position"], dtype=np.float64)
        t = np.array(cfg["camera"]["target"], dtype=np.float64)
        fwd = (t - c) / np.linalg.norm(t - c)
        right = np.cross(fwd, [0, 0, 1])
        right /= np.linalg.norm(right)
        down = np.cross(fwd, right)
        R = np.stack([right, down, fwd])  # OpenCV: x right, y down, z forward
        self.C = c
        self.R = R
        self.rvec = cv2.Rodrigues(R)[0]
        self.tvec = (-R @ c).reshape(3, 1)

    def depth(self, pts):
        return (self.R @ (np.asarray(pts, dtype=np.float64) - self.C).T)[2]

    def project(self, pts):
        pts = np.asarray(pts, dtype=np.float64).reshape(-1, 3)
        if (self.depth(pts) <= 0).any():
            raise ValueError("point behind the camera")
        out, _ = cv2.projectPoints(pts, self.rvec, self.tvec, self.K, None)
        return out.reshape(-1, 2)


def slot_rects(cfg):
    """Footprint (x0, y0, x1, y1) of every slot, row-major."""
    lot = cfg["lot"]
    sw, sl = lot["slot_size"]
    rects = []
    for r in range(lot["rows"]):
        for c in range(lot["cols"]):
            x0 = lot["x0"] + c * sw
            y0 = lot["row_y"][r]
            rects.append((x0, y0, x0 + sw, y0 + sl))
    return rects


def slot_geometry(cam, cfg):
    """Pixel ROI (bounding box of the slot volume) and footprint polygon per slot."""
    hz = cfg["roi_height"]
    slots = []
    for i, (x0, y0, x1, y1) in enumerate(slot_rects(cfg)):
        foot = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
        vol = foot + [(x, y, hz) for x, y, _ in foot]
        px = cam.project(vol)
        lo = np.floor(px.min(0)).astype(int)
        hi = np.ceil(px.max(0)).astype(int)
        roi = [int(max(lo[0], 0)), int(max(lo[1], 0)), int(min(hi[0], cam.w)), int(min(hi[1], cam.h))]
        slots.append({"id": i, "roi": roi, "polygon": cam.project(foot).round(1).tolist()})
    return slots


def make_car(rng, cfg, rect):
    """Corners and color of a car placed inside a slot."""
    x0, y0, x1, y1 = rect
    car = cfg["car"]
    sx, sy, sh = np.clip(rng.normal(car["size_mean"], car["size_std"]), 0.5, None)
    cx = (x0 + x1) / 2 + rng.uniform(-1, 1) * car["jitter"][0]
    cy = (y0 + y1) / 2 + rng.uniform(-1, 1) * car["jitter"][1]
    bx0, bx1, by0, by1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2
    base = [(bx0, by0, 0), (bx1, by0, 0), (bx1, by1, 0), (bx0, by1, 0)]
    corners = np.array(base + [(x, y, sh) for x, y, _ in base], dtype=np.float64)
    color = PALETTE[rng.integers(len(PALETTE))] * rng.uniform(0.8, 1.1)
    return corners, color


def occupancy_sequence(rng, cfg, n, n_slots):
    """Markov arrive/leave process. Returns bool array (n, n_slots)."""
    d = cfg["dynamics"]
    occ = np.zeros((n, n_slots), dtype=bool)
    state = rng.random(n_slots) < d["p_init"]
    for t in range(n):
        occ[t] = state
        u = rng.random(n_slots)
        state = np.where(state, u >= d["p_leave"], u < d["p_arrive"])
    return occ


def _smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def car_corners(cx, cy, yaw, size):
    """Box corners (8, 3). yaw = 0 puts the long side along +y (the parked orientation)."""
    sx, sy, sh = size
    c, s = np.cos(yaw), np.sin(yaw)
    pts = []
    for z in (0.0, sh):
        for lx, ly in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
            pts.append((cx + lx * c - ly * s, cy + lx * s + ly * c, z))
    return np.array(pts, dtype=np.float64)


def drive_pose(u, car):
    """Pose (x, y, yaw) along the drive-in path. u = 0 is off the lot, u = 1 is parked.

    The car drives along the aisle lane, then turns into the slot. Easing slows it down at the end.
    """
    x_off, lane_y = car["x_off"], car["lane_y"]
    x_park, y_park, yaw_park = car["x_park"], car["y_park"], car["yaw_park"]
    yaw_aisle = -np.pi / 2 if x_park > x_off else np.pi / 2
    l1, l2 = abs(x_park - x_off), abs(y_park - lane_y)
    dist = (1 - (1 - min(max(u, 0.0), 1.0)) ** 2) * (l1 + l2)
    if dist <= l1:
        return x_off + np.sign(x_park - x_off) * dist, lane_y, yaw_aisle
    v = (dist - l1) / l2
    # Rotate during the first half of the turn-in so the car is straight before it passes its neighbours.
    return x_park, lane_y + (y_park - lane_y) * v, yaw_aisle + (yaw_park - yaw_aisle) * _smooth(v / 0.5)


def simulate_motion(rng, cfg, n, rects):
    """Cars drive in and out. One car moves at a time (no collisions in the aisle).

    Returns per-frame car lists [(corners, color)], occupied (n, S) bool, phase (n, S) int
    (0 empty, 1 parked, 2 arriving, 3 leaving) and the pose of each slot's car (n, S, 3), NaN if none.

    Label rule: a slot is occupied while its car is parked, and while a moving car's centre is inside
    the slot footprint. A car in the aisle does not occupy any slot.
    """
    m, d, S = cfg["motion"], cfg["dynamics"], len(rects)
    state, car, t0, dur = ["empty"] * S, [None] * S, [0] * S, [1] * S
    busy_until = 0

    def make(s):
        x0, y0, x1, y1 = rects[s]
        size = np.clip(rng.normal(cfg["car"]["size_mean"], cfg["car"]["size_std"]), 0.5, None)
        jx, jy = (rng.uniform(-1, 1, 2) * cfg["car"]["jitter"])
        return {"size": size, "color": PALETTE[rng.integers(len(PALETTE))] * rng.uniform(0.8, 1.1),
                "x_park": (x0 + x1) / 2 + jx, "y_park": (y0 + y1) / 2 + jy,
                "yaw_park": np.deg2rad(rng.uniform(-1, 1) * m["yaw_jitter_deg"]), "side": 0}

    def set_side(c):
        c["side"] = int(rng.integers(2))  # 0 = from/to the left, 1 = right
        c["x_off"] = m["x_off"][c["side"]]
        c["lane_y"] = m["lane_y"][c["side"]]

    for s in range(S):
        if rng.random() < d["p_init"]:
            car[s], state[s] = make(s), "parked"
            set_side(car[s])

    cars_t, occ, phase = [], np.zeros((n, S), dtype=bool), np.zeros((n, S), dtype=int)
    poses = np.full((n, S, 3), np.nan)
    code = {"empty": 0, "parked": 1, "arriving": 2, "leaving": 3}
    for t in range(n):
        for s in range(S):
            if state[s] == "arriving" and t >= t0[s] + dur[s]:
                state[s] = "parked"
            elif state[s] == "leaving" and t >= t0[s] + dur[s]:
                state[s], car[s] = "empty", None
        if t >= busy_until:
            for s in rng.permutation(S):
                if state[s] == "empty" and rng.random() < d["p_arrive"]:
                    car[s], state[s] = make(s), "arriving"
                elif state[s] == "parked" and rng.random() < d["p_leave"]:
                    state[s] = "leaving"
                else:
                    continue
                set_side(car[s])
                t0[s], dur[s] = t, int(rng.integers(m["drive_frames"][0], m["drive_frames"][1] + 1))
                busy_until = t + dur[s]
                break
        present = []
        for s in range(S):
            phase[t, s] = code[state[s]]
            if state[s] == "empty":
                continue
            c = car[s]
            u = {"parked": 1.0, "arriving": (t - t0[s]) / dur[s], "leaving": 1.0 - (t - t0[s]) / dur[s]}[state[s]]
            x, y, yaw = drive_pose(u, c)
            poses[t, s] = (x, y, yaw)
            present.append((car_corners(x, y, yaw, c["size"]), c["color"]))
            x0, y0, x1, y1 = rects[s]
            occ[t, s] = state[s] == "parked" or (x0 <= x <= x1 and y0 <= y <= y1)
        cars_t.append(present)
    return cars_t, occ, phase, poses


def light_at(cfg, t, cloud):
    """Sun direction (toward the sun) and brightness at clip position t in [0, 1]."""
    L = cfg["light"]
    elev = np.deg2rad(L["elev_min"] + (L["elev_max"] - L["elev_min"]) * np.sin(np.pi * t))
    az = np.deg2rad(L["az_start"] + (L["az_end"] - L["az_start"]) * t)
    # Sun is on the far side of the lot (+y), so shadows fall toward the camera.
    sun = np.array([np.cos(elev) * np.sin(az), np.cos(elev) * np.cos(az), np.sin(elev)])
    bright = L["bright_min"] + (L["bright_max"] - L["bright_min"]) * np.sin(np.pi * t)
    return sun, float(np.clip(bright * cloud, 0.2, 1.2))


def draw_frame(cam, cfg, ground, slots_px, cars, sun, bright, rng):
    h, w = cam.h, cam.w
    img = np.repeat((ground * bright)[:, :, None], 3, axis=2) * np.array([1.0, 1.0, 1.04], dtype=np.float32)

    for poly in slots_px:  # slot lines
        cv2.polylines(img, [np.round(poly).astype(np.int32)], True, (200 * bright,) * 3, 2, cv2.LINE_AA)

    shadow = np.zeros((h, w), dtype=np.uint8)  # shadows: project corners along the sun to z=0
    for corners, _ in cars:
        sp = corners - (corners[:, 2:3] / sun[2]) * sun
        sp[:, 2] = 0
        hull = cv2.convexHull(np.round(cam.project(sp)).astype(np.int32))
        cv2.fillConvexPoly(shadow, hull, 1)
    img *= (1 - 0.45 * shadow[:, :, None].astype(np.float32))

    order = sorted(range(len(cars)), key=lambda i: -cam.depth(cars[i][0].mean(0, keepdims=True))[0])
    for i in order:  # far to near
        corners, color = cars[i]
        px = np.round(cam.project(corners)).astype(np.int32)
        box_center = corners.mean(0)
        for idx, _ in FACES:
            center = corners[idx].mean(0)
            n = np.cross(corners[idx[1]] - corners[idx[0]], corners[idx[2]] - corners[idx[0]])
            n = n / np.linalg.norm(n)
            if np.dot(n, center - box_center) < 0:  # make the normal point out of the box
                n = -n
            if np.dot(n, cam.C - center) <= 0:
                continue
            lum = (0.45 + 0.6 * max(0.0, float(np.dot(n, sun)))) * bright
            cv2.fillConvexPoly(img, px[idx], tuple(float(v) for v in np.clip(color * lum, 0, 255)))
            cv2.polylines(img, [px[idx]], True, (15, 15, 15), 1, cv2.LINE_AA)

    sigma = rng.uniform(*cfg["noise"]["sigma"])
    img += rng.normal(0, sigma, img.shape).astype(np.float32)
    if rng.random() < cfg["noise"]["blur_prob"]:
        img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.8, 1.8))
    return np.clip(img, 0, 255).astype(np.uint8)


def render_clip(cfg, n, seed, extras=None):
    """Return (camera, slot geometry, frame generator yielding (frame_bgr, occupied_bool_array)).

    With a "motion" section in the scene, cars drive in and out. Pass a dict as `extras` to receive
    "phase" (n, S) and "poses" (n, S, 3) for that clip.
    """
    rng = np.random.default_rng(seed)
    cam = Camera(cfg)
    rects = slot_rects(cfg)
    slots = slot_geometry(cam, cfg)
    slots_px = [np.array(s["polygon"]) for s in slots]
    motion = None
    if "motion" in cfg:
        motion = simulate_motion(rng, cfg, n, rects)
        occ = motion[1]
        if extras is not None:
            extras["phase"], extras["poses"] = motion[2], motion[3]
    else:
        occ = occupancy_sequence(rng, cfg, n, len(rects))
    ground = (95 + rng.normal(0, 6, (cam.h, cam.w))).astype(np.float32)
    ground = cv2.GaussianBlur(ground, (0, 0), 1.2)

    cars = {}
    cloud = 1.0

    def frames():
        nonlocal cloud
        prev = np.zeros(len(rects), dtype=bool)
        for t in range(n):
            for s in range(len(rects)):
                if motion is None and occ[t, s] and not prev[s]:
                    cars[s] = make_car(rng, cfg, rects[s])
            prev = occ[t]
            cloud = float(np.clip(cloud + rng.normal(0, 0.02), 0.75, 1.0))
            sun, bright = light_at(cfg, t / max(n - 1, 1), cloud)
            if motion is not None:
                present = motion[0][t]
            else:
                present = [cars[s] for s in range(len(rects)) if occ[t, s]]
            yield draw_frame(cam, cfg, ground, slots_px, present, sun, bright, rng), occ[t].copy()

    return cam, slots, frames()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scene", default=str(REPO / "simulation/scenes/lot.yaml"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fps", type=int, default=10)
    ap.add_argument("--preview", action="store_true", help="also write preview.png (frame 0 with ROIs)")
    a = ap.parse_args()

    out = Path(a.out)
    if not out.is_absolute():
        out = REPO / out
    if out.is_relative_to(REPO) and out.relative_to(REPO).parts[0] in ("data", "experiments", "models"):
        check_budget(out.relative_to(REPO).parts[0], extra_bytes=a.n * BYTES_PER_FRAME_ESTIMATE)
    out.mkdir(parents=True, exist_ok=True)

    cfg = yaml.safe_load(Path(a.scene).read_text())
    extras = {}
    cam, slots, frames = render_clip(cfg, a.n, a.seed, extras)
    writer = cv2.VideoWriter(str(out / "clip.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), a.fps, (cam.w, cam.h))
    if not writer.isOpened():
        sys.exit("VideoWriter failed to open (mp4v codec missing?)")

    with open(out / "labels.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["frame", "slot", "occupied"])
        for t, (frame, occ) in enumerate(frames):
            writer.write(frame)
            for s, o in enumerate(occ):
                wr.writerow([t, s, int(o)])
            if t == 0 and a.preview:
                vis = frame.copy()
                for s, o in zip(slots, occ):
                    x0, y0, x1, y1 = s["roi"]
                    col = (0, 0, 255) if o else (0, 255, 0)
                    cv2.rectangle(vis, (x0, y0), (x1, y1), col, 1)
                    cv2.putText(vis, str(s["id"]), (x0 + 2, y0 + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, col, 1)
                cv2.imwrite(str(out / "preview.png"), vis)
    writer.release()

    if "phase" in extras:  # motion scenes: 0 empty, 1 parked, 2 arriving, 3 leaving
        with open(out / "motion.csv", "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["frame", "slot", "phase"])
            for t, row in enumerate(extras["phase"]):
                for sl, ph in enumerate(row):
                    wr.writerow([t, sl, int(ph)])
    (out / "slots.json").write_text(json.dumps({"image_size": [cam.w, cam.h], "slots": slots}))
    (out / "meta.json").write_text(json.dumps({"seed": a.seed, "frames": a.n, "fps": a.fps, "scene": str(a.scene)}))
    print(f"wrote {out} ({sum(f.stat().st_size for f in out.iterdir()) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
