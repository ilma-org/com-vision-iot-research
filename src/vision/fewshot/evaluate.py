"""Evaluate few-shot slot classification under different frame sampling strategies."""
import numpy as np

from src.vision.fewshot.prototype import PrototypeClassifier
from src.vision.sampling.samplers import SAMPLERS


def f1_occupied(y: np.ndarray, p: np.ndarray) -> float:
    tp = int(((p == 1) & (y == 1)).sum())
    fp = int(((p == 1) & (y == 0)).sum())
    fn = int(((p == 0) & (y == 1)).sum())
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def causal_vote(pred: np.ndarray, window: int) -> np.ndarray:
    """Majority vote over the last `window` frames per slot. pred is (T, S) of 0/1."""
    if window <= 1:
        return pred
    csum = np.cumsum(np.vstack([np.zeros((1, pred.shape[1]), dtype=int), pred]), axis=0)
    lo = np.maximum(np.arange(1, len(pred) + 1) - window, 0)
    counts = csum[np.arange(1, len(pred) + 1)] - csum[lo]
    size = (np.arange(1, len(pred) + 1) - lo)[:, None]
    return (counts * 2 > size).astype(int)


def run_trials(train_feats, train_y, train_thumbs, test_feats, test_y,
               strategies, frame_budgets, trials, vote_window, seed=0, train_mask=None):
    """Return a list of result dicts, one per (strategy, frames) with mean and std over trials.

    train_feats: (T, S, D) embeddings of train clip slot crops, train_y: (T, S) bool.
    test_feats / test_y: same for the test clip.
    train_mask: optional (T, S) bool, True where a sample may be used as support (default all).
    """
    T, S, D = train_feats.shape
    Tt = test_feats.shape[0]
    flat_test = test_feats.reshape(-1, D)
    yt = test_y.astype(int)
    rows = []
    for strat in strategies:
        for f in frame_budgets:
            accs, f1s, vaccs = [], [], []
            for trial in range(trials):
                rng = np.random.default_rng([seed, trial, f, list(SAMPLERS).index(strat)])
                idx = SAMPLERS[strat](T, f, rng, thumbs=train_thumbs)
                support_x = train_feats[idx].reshape(-1, D)
                support_y = train_y[idx].reshape(-1).astype(int)
                if train_mask is not None:
                    keep = train_mask[idx].reshape(-1)
                    support_x, support_y = support_x[keep], support_y[keep]
                clf = PrototypeClassifier().fit(support_x, support_y)
                pred = clf.predict(flat_test).reshape(Tt, S)
                accs.append((pred == yt).mean())
                f1s.append(f1_occupied(yt, pred))
                vaccs.append((causal_vote(pred, vote_window) == yt).mean())
            rows.append({
                "strategy": strat, "frames": f, "shots_per_class_approx": f * S // 2,
                "acc": float(np.mean(accs)), "acc_std": float(np.std(accs)),
                "f1": float(np.mean(f1s)), "f1_std": float(np.std(f1s)),
                "acc_vote": float(np.mean(vaccs)),
            })
    return rows
