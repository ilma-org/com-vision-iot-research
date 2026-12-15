import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.vision.video import windows as W  # noqa: E402


def test_starts_and_centres():
    starts = W.window_starts(20, 8, 8)
    assert starts.tolist() == [0, 8]
    assert W.center_index(starts, 8).tolist() == [4, 12]


def test_centre_label_and_mixed_mask():
    y = np.zeros((16, 2), dtype=bool)
    y[:, 0] = True            # slot 0 always occupied
    y[10:, 1] = True          # slot 1 changes at frame 10, inside window 1 (frames 8-15)
    starts = W.window_starts(16, 8, 8)
    centre, mixed = W.window_labels(y, starts, 8)
    assert centre.tolist() == [[True, False], [True, True]]   # centre frames 4 and 12
    assert mixed.tolist() == [[False, False], [False, True]]


def test_pool_and_centre_feats_shapes_and_alignment():
    T, S, D = 16, 3, 5
    ff = np.random.default_rng(0).random((T, S, D)).astype(np.float32)
    starts = W.window_starts(T, 8, 8)
    assert W.pool_windows(ff, starts, 8).shape == (2, S, D)
    np.testing.assert_array_equal(W.centre_feats(ff, starts, 8)[1], ff[12])
    np.testing.assert_allclose(np.linalg.norm(W.pool_windows(ff, starts, 8), axis=-1), 1, atol=1e-5)


def test_tubes_shape():
    crops = np.zeros((16, 3, 64, 64, 3), dtype=np.uint8)
    assert W.tubes(crops, W.window_starts(16, 8, 8), 8, slot=1).shape == (2, 8, 64, 64, 3)


def test_r3d_embedder_shape():
    pytest.importorskip("torch")
    pytest.importorskip("torchvision")
    from src.vision.video.r3d import R3DEmbedder

    out = R3DEmbedder()(np.zeros((2, 8, 64, 64, 3), dtype=np.uint8))
    assert out.shape == (2, 512)
