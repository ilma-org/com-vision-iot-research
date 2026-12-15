import sys
from pathlib import Path

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from simulation.scripts.render import drive_pose, render_clip, simulate_motion, slot_rects  # noqa: E402

CFG = yaml.safe_load((REPO / "simulation/scenes/lot_drive.yaml").read_text())
RECTS = slot_rects(CFG)


def _sim(n=300, seed=0):
    return simulate_motion(np.random.default_rng(seed), CFG, n, RECTS)


def test_drive_pose_endpoints():
    car = {"x_off": -6.0, "lane_y": 7.3, "x_park": 3.9, "y_park": 2.5, "yaw_park": 0.02}
    assert drive_pose(0.0, car)[:2] == (-6.0, 7.3)
    np.testing.assert_allclose(drive_pose(1.0, car), (3.9, 2.5, 0.02), atol=1e-9)


def test_only_one_car_moves_at_a_time():
    _, _, phase, _ = _sim()
    assert (((phase == 2) | (phase == 3)).sum(axis=1) <= 1).all()


def test_label_rule_parked_or_centre_inside_footprint():
    _, occ, phase, poses = _sim()
    for t in range(len(occ)):
        for s, (x0, y0, x1, y1) in enumerate(RECTS):
            if phase[t, s] == 1:
                assert occ[t, s]
            elif phase[t, s] == 0:
                assert not occ[t, s]
            else:
                x, y, _ = poses[t, s]
                assert occ[t, s] == (x0 <= x <= x1 and y0 <= y <= y1)


def test_cars_start_and_end_outside_the_lot_and_move_smoothly():
    _, _, phase, poses = _sim(600, seed=1)
    lot_w = RECTS[-1][2]
    n_drives = 0
    for s in range(len(RECTS)):
        for t in range(1, len(phase)):
            if phase[t, s] in (2, 3) and phase[t - 1, s] not in (2, 3):   # a drive starts
                n_drives += 1
                x, y, _ = poses[t, s]
                if phase[t, s] == 2:
                    assert x < 0 or x > lot_w                              # arriving car starts off the lot
            if phase[t, s] in (1, 2, 3) and phase[t - 1, s] in (1, 2, 3):  # same car in consecutive frames
                assert np.hypot(*(poses[t, s, :2] - poses[t - 1, s, :2])) < 3.0
    assert n_drives >= 5


def test_every_drive_ends_parked_or_empty():
    _, _, phase, _ = _sim(600, seed=2)
    for s in range(len(RECTS)):
        for t in range(1, len(phase)):
            if phase[t - 1, s] == 2:
                assert phase[t, s] in (2, 1)   # arriving continues, then the car is parked
            if phase[t - 1, s] == 3:
                assert phase[t, s] in (3, 0)   # leaving continues, then the slot is empty


def test_render_clip_exposes_phase_only_for_motion_scenes():
    extras = {}
    cam, slots, frames = render_clip(CFG, 6, seed=0, extras=extras)
    imgs = list(frames)
    assert len(imgs) == 6 and imgs[0][0].shape == (cam.h, cam.w, 3)
    assert extras["phase"].shape == (6, len(RECTS))

    plain = yaml.safe_load((REPO / "simulation/scenes/lot.yaml").read_text())
    extras = {}
    list(render_clip(plain, 3, seed=0, extras=extras)[2])
    assert "phase" not in extras
