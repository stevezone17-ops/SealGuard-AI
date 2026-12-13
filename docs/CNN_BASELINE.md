# Normal-only CNN baseline

Two convolutional blocks use 16 and 32 channels, batch normalization, ReLU and spatial pooling. A dropout head predicts four synthetic right-angle orientations. Minimize mean cross-entropy over all four views of normal images. The image anomaly score is orientation loss averaged across views. Rotational symmetry may make this objective uninformative for metal nuts. Industrial performance remains unmeasured.
