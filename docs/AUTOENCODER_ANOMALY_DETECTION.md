# Convolutional reconstruction

Two strided convolutions form a spatial bottleneck with 16 latent channels. Two transposed convolutions and sigmoid reconstruct RGB intensities. Mean absolute RGB error supplies the training loss and spatial map. The image score averages the map. Small defects can be diluted by averaging, and a decoder may reconstruct defects accurately. Quantify both effects on frozen held-out evaluations.
