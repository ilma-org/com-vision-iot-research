"""Cut a clip into short windows (video samples) per slot.

A window is `length` consecutive frames. Windows do not overlap when stride == length.
The label of a window is the occupancy of its centre frame. A (window, slot) pair
is "mixed" when occupancy changes inside the window. Mixed pairs are kept out of the support set.
"""
import numpy as np


def window_starts(n_frames: int, length: int, stride: int) -> np.ndarray:
    return np.arange(0, n_frames - length + 1, stride)


def center_index(starts: np.ndarray, length: int) -> np.ndarray:
    return starts + length // 2


def window_labels(y: np.ndarray, starts: np.ndarray, length: int):
    """y is (T, S) bool. Returns centre labels (W, S) and a mixed mask (W, S)."""
    centre = y[center_index(starts, length)]
    mixed = np.zeros_like(centre, dtype=bool)
    for k, s in enumerate(starts):
        win = y[s:s + length]
        mixed[k] = (win != win[0]).any(axis=0)
    return centre, mixed


def pool_windows(frame_feats: np.ndarray, starts: np.ndarray, length: int) -> np.ndarray:
    """Mean of per-frame embeddings over each window, L2-normalised. (T, S, D) -> (W, S, D)."""
    out = np.stack([frame_feats[s:s + length].mean(0) for s in starts])
    return out / (np.linalg.norm(out, axis=-1, keepdims=True) + 1e-8)


def centre_feats(frame_feats: np.ndarray, starts: np.ndarray, length: int) -> np.ndarray:
    """Embedding of the centre frame only. (T, S, D) -> (W, S, D)."""
    return frame_feats[center_index(starts, length)]


def window_thumbs(thumbs: np.ndarray, starts: np.ndarray, length: int) -> np.ndarray:
    """Mean tiny whole-frame image per window, used by the samplers. (T, D) -> (W, D)."""
    return np.stack([thumbs[s:s + length].mean(0) for s in starts])


def tubes(crops: np.ndarray, starts: np.ndarray, length: int, slot: int) -> np.ndarray:
    """Slot tube (W, L, h, w, 3) cut from crops (T, S, h, w, 3)."""
    return np.stack([crops[s:s + length, slot] for s in starts])
