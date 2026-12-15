"""Choose which frames of a clip to label (the support frames).

Every sampler returns `f` frame indices. `thumbs` is (T, D): one tiny feature
vector per frame, used to judge how different frames are. All samplers take an
`rng` so repeated trials differ.
"""
import numpy as np


def consecutive(n: int, f: int, rng, **_) -> np.ndarray:
    """A short block of neighbouring frames (naive baseline)."""
    start = int(rng.integers(0, max(n - f, 0) + 1))
    return np.arange(start, start + f)


def uniform(n: int, f: int, rng, **_) -> np.ndarray:
    """Evenly spaced frames with a random phase (fixed-interval subsampling)."""
    step = n / f
    return np.minimum((rng.uniform(0, step) + step * np.arange(f)).astype(int), n - 1)


def random(n: int, f: int, rng, **_) -> np.ndarray:
    return np.sort(rng.choice(n, size=f, replace=False))


def diverse(n: int, f: int, rng, thumbs=None, **_) -> np.ndarray:
    """Farthest-point sampling on thumbnails: each new frame is the one least like those already chosen."""
    chosen = [int(rng.integers(n))]
    dist = np.linalg.norm(thumbs - thumbs[chosen[0]], axis=1)
    for _ in range(f - 1):
        nxt = int(dist.argmax())
        chosen.append(nxt)
        dist = np.minimum(dist, np.linalg.norm(thumbs - thumbs[nxt], axis=1))
    return np.sort(np.array(chosen))


def change_triggered(n: int, f: int, rng, thumbs=None, **_) -> np.ndarray:
    """Keep a frame when it differs from the last kept frame by more than a threshold.

    The threshold is lowered until at least `f` frames are kept; the first `f` kept frames are used.
    """
    start = int(rng.integers(0, max(n // 2, 1)))
    order = list(range(start, n)) + list(range(0, start))  # scan from a random start

    def scan(thr):
        kept, last = [], None
        for i in order:
            if last is None or np.abs(thumbs[i] - thumbs[last]).mean() > thr:
                kept.append(i)
                last = i
        return kept

    lo, hi = 0.0, float(np.abs(thumbs - thumbs.mean(0)).mean() * 8 + 1)
    best = scan(lo)
    for _ in range(20):
        mid = (lo + hi) / 2
        kept = scan(mid)
        if len(kept) >= f:
            best, lo = kept, mid
        else:
            hi = mid
    return np.sort(np.array(best[:f]))


SAMPLERS = {
    "consecutive": consecutive,
    "uniform": uniform,
    "random": random,
    "diverse": diverse,
    "change": change_triggered,
}
