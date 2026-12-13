# PatchCore-inspired normal patch bank

The implementation uses aligned ResNet18 layers 2 and 3, bounded
uniform random priority sampling and exact Euclidean neighbor search
in chunks. The image score is the maximum patch score. Relative to
Roth et al., this version uses a smaller encoder, substitutes seeded
sampling for greedy k-center selection and omits neighborhood reweighting.
These changes bound CPU memory and can reduce coverage of rare normal
appearances. No third-party PatchCore implementation is vendored.
[Original methodology](https://arxiv.org/abs/2106.08265)
