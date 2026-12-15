"""Pretrained torchvision embedders. Needs torch and torchvision (CPU build is fine).

Weights download to $TORCH_HOME. Set it inside the repo so the disk budget counts them.
"""
import numpy as np

KINETICS_MEAN = (0.43216, 0.394666, 0.37645)
KINETICS_STD = (0.22803, 0.22145, 0.216989)
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def _l2(x: np.ndarray) -> np.ndarray:
    return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-8)


class R3DEmbedder:
    """Kinetics-pretrained r3d_18 video model with the classifier removed.

    Input: tubes (N, L, h, w, 3) uint8 BGR. Output: (N, 512) L2-normalised clip embeddings.
    """

    def __init__(self, size: int = 112, threads: int = 0):
        import torch
        from torchvision.models.video import R3D_18_Weights, r3d_18

        if threads:
            torch.set_num_threads(threads)
        self.torch = torch
        self.size = size
        self.model = r3d_18(weights=R3D_18_Weights.DEFAULT)
        self.model.fc = torch.nn.Identity()
        self.model.eval()
        self.mean = torch.tensor(KINETICS_MEAN).view(1, 3, 1, 1, 1)
        self.std = torch.tensor(KINETICS_STD).view(1, 3, 1, 1, 1)

    def __call__(self, tubes: np.ndarray, batch: int = 16) -> np.ndarray:
        torch = self.torch
        out = []
        with torch.no_grad():
            for i in range(0, len(tubes), batch):
                x = torch.from_numpy(tubes[i:i + batch][..., ::-1].copy()).float() / 255  # N,L,h,w,3 RGB
                n, length = x.shape[:2]
                x = x.permute(0, 1, 4, 2, 3).reshape(n * length, 3, *x.shape[2:4])
                x = torch.nn.functional.interpolate(x, size=self.size, mode="bilinear", align_corners=False)
                x = x.reshape(n, length, 3, self.size, self.size).permute(0, 2, 1, 3, 4)  # N,3,L,H,W
                out.append(self.model((x - self.mean) / self.std).numpy())
        return _l2(np.concatenate(out))


class ResNet18FrameEmbedder:
    """ImageNet-pretrained resnet18 per-frame embedder (control for the video model).

    Input: crops (N, h, w, 3) uint8 BGR. Output: (N, 512) L2-normalised.
    """

    def __init__(self, size: int = 112, threads: int = 0):
        import torch
        from torchvision.models import ResNet18_Weights, resnet18

        if threads:
            torch.set_num_threads(threads)
        self.torch = torch
        self.size = size
        self.model = resnet18(weights=ResNet18_Weights.DEFAULT)
        self.model.fc = torch.nn.Identity()
        self.model.eval()
        self.mean = torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1)
        self.std = torch.tensor(IMAGENET_STD).view(1, 3, 1, 1)

    def __call__(self, crops: np.ndarray, batch: int = 128) -> np.ndarray:
        torch = self.torch
        out = []
        with torch.no_grad():
            for i in range(0, len(crops), batch):
                x = torch.from_numpy(crops[i:i + batch][..., ::-1].copy()).permute(0, 3, 1, 2).float() / 255
                x = torch.nn.functional.interpolate(x, size=self.size, mode="bilinear", align_corners=False)
                out.append(self.model((x - self.mean) / self.std).numpy())
        return _l2(np.concatenate(out))
