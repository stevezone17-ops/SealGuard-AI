# Image preprocessing

Use aspect-preserving letterboxing by default and export channel-first RGB
float32 data in [0, 1]. Keep the original identifier, geometry, image hash,
defect class and split with the batch metadata. Masks use nearest-neighbor
resize and rotation with zero-valued background. Pixel categories are retained.

Default augmentation is disabled. Enable small rotations or brightness and
contrast adjustments for training only where capture variation supports
them. Enable flips only when orientation carries no inspection meaning.
One seed produces repeatable transformations. Geometric transforms use
identical parameters for image and mask. With aggressive downsampling,
fine anomalies can disappear. Check native resolution and consider tiles
before using 384×384 images for small-defect evaluation.
