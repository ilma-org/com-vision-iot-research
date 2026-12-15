"""Embedders and a prototype (nearest class mean) classifier for few-shot slot classification."""
import cv2
import numpy as np


def _l2(x: np.ndarray) -> np.ndarray:
    return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-8)


def _orientation_hist(gray: np.ndarray, cell: int = 8, bins: int = 9) -> np.ndarray:
    """HOG-like: gradient orientation histogram per cell (unsigned), no block normalisation."""
    g = gray.astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    ang = (np.arctan2(gy, gx) % np.pi) / np.pi * bins
    b = np.minimum(ang.astype(int), bins - 1)
    h, w = g.shape
    out = np.zeros((h // cell, w // cell, bins), dtype=np.float32)
    for i in range(h // cell):
        for j in range(w // cell):
            sl = (slice(i * cell, (i + 1) * cell), slice(j * cell, (j + 1) * cell))
            out[i, j] = np.bincount(b[sl].ravel(), weights=mag[sl].ravel(), minlength=bins)
    return out.ravel()


class HandcraftedEmbedder:
    """HSV histogram + gradient orientation histogram. No torch needed. Input (N, 64, 64, 3) uint8 BGR."""

    def __call__(self, crops: np.ndarray) -> np.ndarray:
        feats = []
        for c in crops:
            hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256]).ravel()
            hog = _orientation_hist(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY))
            feats.append(np.concatenate([_l2(hist), _l2(hog)]))
        return _l2(np.array(feats, dtype=np.float32))


class TimmEmbedder:
    """Pretrained timm backbone with the classifier removed. Needs torch and timm (CPU is fine)."""

    def __init__(self, name: str = "resnet18"):
        import timm
        import torch

        self.torch = torch
        self.model = timm.create_model(name, pretrained=True, num_classes=0).eval()
        cfg = timm.data.resolve_model_data_config(self.model)
        self.mean = torch.tensor(cfg["mean"]).view(1, 3, 1, 1)
        self.std = torch.tensor(cfg["std"]).view(1, 3, 1, 1)
        self.size = cfg["input_size"][-1]

    def __call__(self, crops: np.ndarray, batch: int = 64) -> np.ndarray:
        torch = self.torch
        out = []
        with torch.no_grad():
            for i in range(0, len(crops), batch):
                x = torch.from_numpy(crops[i:i + batch][..., ::-1].copy()).permute(0, 3, 1, 2).float() / 255
                x = torch.nn.functional.interpolate(x, size=self.size, mode="bilinear", align_corners=False)
                out.append(self.model((x - self.mean) / self.std).numpy())
        return _l2(np.concatenate(out))


class PrototypeClassifier:
    """One L2-normalised mean embedding per class (0 empty, 1 occupied); predict by cosine similarity.

    If a class has no support example, every query gets the class that does.
    """

    def fit(self, feats: np.ndarray, labels: np.ndarray):
        self.protos = {c: _l2(feats[labels == c].mean(0)) for c in (0, 1) if (labels == c).any()}
        return self

    def predict(self, feats: np.ndarray) -> np.ndarray:
        if len(self.protos) == 1:
            return np.full(len(feats), next(iter(self.protos)), dtype=int)
        return (feats @ self.protos[1] > feats @ self.protos[0]).astype(int)

    def save(self, path, meta: dict) -> None:
        """Write prototypes plus a JSON metadata string to an .npz file."""
        import json

        arrays = {f"proto{c}": p for c, p in self.protos.items()}
        np.savez(path, meta=json.dumps(meta), **arrays)

    @classmethod
    def load(cls, path):
        """Return (classifier, meta dict)."""
        import json

        z = np.load(path, allow_pickle=False)
        clf = cls()
        clf.protos = {c: z[f"proto{c}"] for c in (0, 1) if f"proto{c}" in z.files}
        return clf, json.loads(str(z["meta"]))


def make_embedder(name: str):
    """'handcrafted' (no torch) or 'r18' (torchvision resnet18, needs torch)."""
    if name == "handcrafted":
        return HandcraftedEmbedder()
    if name == "r18":
        from src.vision.video.r3d import ResNet18FrameEmbedder

        return ResNet18FrameEmbedder()
    raise ValueError(f"unknown embedder {name!r}")
