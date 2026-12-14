# Visual experiment protocol

Partition publisher normal training images by stable identity before fitting.
Use development normals to select a false alarm threshold. Freeze weights,
preprocessing, threshold and localization settings before opening the official
test set. Record hashes for data, split and artifacts. Treat synthetic data
as software fixtures. Seeds reduce run variation but CUDA kernels can vary.
