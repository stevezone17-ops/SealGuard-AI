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
the existing manual import guide. See the verified import below.

Amazon VisA is a possible independent benchmark with pixel annotations
and a CC BY 4.0 license. Its publisher lists one archive covering 12
classes. Switching would change the selected component domain and split
protocol. This phase retains metal_nut. [VisA publisher registry](https://registry.opendata.aws/visa/)

## Verified publisher category import

The archive supplied after publisher registration was 165,414,484 bytes.
Its SHA-256 was 86e3c8e163ceb19146ad3ddc408e85cc34ae02e0da430e07a73bac6bbb48532a.
The XZ stream decoded to EOF and the category importer verified the PNG files
and mask correspondence. The archive remains at its original location.

All 335 images are RGB at 700 × 700. The official training partition contains
220 normal images. The official test partition contains 22 normals and 93
anomalies (25 bent, 22 color, 23 flip and 23 scratch). Validation found no
corrupted images, duplicate file hashes, or invalid masks. The 93 defect masks
match the native image coordinates.

The image and mask index SHA-256 is
a844d7ece85619b80abc5e78ef71054b1c4570d8f32a472139e2aabb06786f7f.
License is CC BY-NC-SA 4.0. Acquisition and validation records are local
under data/reports. Both raw data and artifacts are excluded from Git.
