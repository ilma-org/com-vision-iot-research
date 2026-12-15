import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from simulation.scripts.render import render_clip  # noqa: E402
from src.utils.budget import DiskBudgetError, check_budget  # noqa: E402
from src.vision.fewshot.evaluate import causal_vote  # noqa: E402
from src.vision.fewshot.prototype import PrototypeClassifier  # noqa: E402
from src.vision.sampling.samplers import SAMPLERS  # noqa: E402
from src.vision.slots.crops import crop_slots  # noqa: E402


@pytest.fixture(scope="module")
def clip():
    cfg = yaml.safe_load((REPO / "simulation/scenes/lot.yaml").read_text())
    cam, slots, frames = render_clip(cfg, 5, seed=0)
    return cam, slots, list(frames)


def test_render_shapes_and_rois(clip):
    cam, slots, frames = clip
    assert len(frames) == 5
    assert len(slots) == 10
    for img, occ in frames:
        assert img.shape == (cam.h, cam.w, 3) and img.dtype == np.uint8
        assert occ.shape == (10,)
    for s in slots:
        x0, y0, x1, y1 = s["roi"]
        assert 0 <= x0 < x1 <= cam.w and 0 <= y0 < y1 <= cam.h


def test_crops(clip):
    _, slots, frames = clip
    assert crop_slots(frames[0][0], slots, 64).shape == (10, 64, 64, 3)


@pytest.mark.parametrize("name", list(SAMPLERS))
def test_samplers_return_f_valid_indices(name):
    rng = np.random.default_rng(0)
    thumbs = rng.random((100, 12)).astype(np.float32)
    idx = SAMPLERS[name](100, 5, rng, thumbs=thumbs)
    assert len(idx) == 5 and idx.min() >= 0 and idx.max() < 100


def test_prototype_missing_class_falls_back():
    clf = PrototypeClassifier().fit(np.eye(3, dtype=np.float32), np.array([1, 1, 1]))
    assert (clf.predict(np.eye(3, dtype=np.float32)) == 1).all()


def test_causal_vote():
    pred = np.array([[1], [1], [0], [1], [1]])
    assert causal_vote(pred, 3).ravel().tolist() == [1, 1, 1, 1, 1]


def test_budget_blocks_oversize(tmp_path):
    with pytest.raises(DiskBudgetError):
        check_budget("data", extra_bytes=10**12, repo=tmp_path)
