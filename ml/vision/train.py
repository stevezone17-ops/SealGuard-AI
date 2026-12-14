import time

import torch
from ml.vision.runtime import report_epoch, save_checkpoint


def fit(model, train, validation, config, path, epochs=10, patience=3, learning_rate=0.001):
    if train.dataset.split != "train" or validation.dataset.split != "validation":
        raise ValueError("Expected normal training and validation loaders")
    device = config.initialize()
    model.to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=1)
    best = float("inf")
    history = []
    started = time.monotonic()
    for epoch in range(epochs):
        model.train()
        for batch in train:
            optimizer.zero_grad()
            loss = model.scores(batch["image"].to(device)).mean()
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.inference_mode():
            scores = [model.scores(batch["image"].to(device)).cpu() for batch in validation]
        metric = torch.cat(scores).mean().item()
        report_epoch(epoch, metric, started, device)
        history.append(metric)
        scheduler.step(metric)
        if metric < best:
            best, best_epoch = metric, epoch
            save_checkpoint(path, model)
        elif epoch - best_epoch >= patience:
            break
    model.load_state_dict(torch.load(path, map_location=device, weights_only=True))
    return history
