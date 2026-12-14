import torch
from torch import nn


class PatchCore(nn.Module):
    def __init__(self, features, capacity=4096, ratio=0.1, neighbors=1):
        super().__init__()
        if not 0 < ratio <= 1 or not 1 <= neighbors <= capacity:
            raise ValueError("Invalid memory bank parameters")
        self.features = features
        self.capacity, self.ratio, self.neighbors = capacity, ratio, neighbors
        self.register_buffer("bank", torch.empty(0, 0))

    @torch.inference_mode()
    def build(self, loader, seed=42):
        if loader.dataset.split != "train":
            raise ValueError("Memory bank requires normal training data")
        generator = torch.Generator().manual_seed(seed)
        keys = torch.empty(0)
        bank = None
        total = 0
        for batch in loader:
            if any(label != "good" for label in batch["defect"]):
                raise ValueError("Non-normal reference")
            grid = self.features(batch["image"].to(self.bank.device))
            rows = grid.permute(0, 2, 3, 1).reshape(-1, grid.size(1)).cpu()
            total += len(rows)
            bank = rows if bank is None else torch.cat((bank, rows))
            keys = torch.cat((keys, torch.rand(len(rows), generator=generator)))
            keys, indices = keys.topk(min(self.capacity, len(keys)))
            bank = bank[indices]
        if bank is None:
            raise ValueError("Empty training partition")
        self.bank = (
            bank[: max(self.neighbors, int(total * self.ratio))].contiguous().to(self.bank.device)
        )

    @torch.inference_mode()
    def anomaly_map(self, image):
        if not self.bank.numel():
            raise ValueError("Missing memory bank")
        grid = self.features(image)
        n, c, h, w = grid.shape
        rows = grid.permute(0, 2, 3, 1).reshape(-1, c)
        scores = []
        for chunk in rows.split(128):
            distances = torch.cdist(chunk, self.bank)
            scores.append(
                distances.topk(min(self.neighbors, len(self.bank)), largest=False).values.mean(1)
            )
        return torch.cat(scores).reshape(n, h, w)

    def scores(self, image):
        return self.anomaly_map(image).amax((-2, -1))
