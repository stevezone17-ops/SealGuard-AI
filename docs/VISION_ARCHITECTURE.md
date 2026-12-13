# Visual inspection architecture

The visual experiment runtime lives in `ml/vision`. Dataset preparation
builds on `ml/datasets/visual.py` and `ml/preprocessing/images.py`.
Raw images, weights, fitted reference embeddings and checkpoints belong
under the ignored local data tree. Publish inference only after a frozen
artifact and its domain have been evaluated.
