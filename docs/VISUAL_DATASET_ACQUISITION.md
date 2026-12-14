# Industrial image acquisition

Use the download form on the [MVTec AD publisher page](https://www.mvtec.com/research-teaching/datasets/mvtec-ad).
Request the metal_nut subset. The public page has no verified subset link or
archive byte count. If offered only the complete archive, record its exact
size and obtain approval before transfer. A historical estimate is 5.3 GB.
Budget the compressed archive plus up to 1.5 GB of extracted category files
and additional space for experiments. This importer streams selected PNGs.

Run `python -m ml.vision.acquire PATH_TO_TAR --sha256 EXPECTED_DIGEST`.
Omit the optional digest when the publisher supplies none. The resulting
local hash identifies the received bytes. For an extracted category use
the existing manual import guide. Real acquisition and image counts are pending.

Amazon VisA is a possible independent benchmark with pixel annotations
and a CC BY 4.0 license. Its publisher lists one archive covering 12
classes. Switching would change the selected component domain and split
protocol. This phase retains metal_nut. [VisA publisher registry](https://registry.opendata.aws/visa/)
