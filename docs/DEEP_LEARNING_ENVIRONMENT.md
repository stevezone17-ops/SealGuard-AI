# Deep learning environment

Windows hardware inspection found a Core i5-12450HX, 15.7 GiB usable RAM,
82.7 GiB free on D and a GeForce RTX 3050 Laptop with 6144 MiB VRAM.
The NVIDIA driver reported version 621.47 and 6001 MiB free VRAM.
Available system RAM at inspection was about 1 GiB. Start with a single
loader process and a small batch. Python is 3.12.3. Install the optional
stack with `python -m pip install -r ml/requirements-vision.txt`.
Device selection queries the installed torch runtime. The driver alone
does not establish that a CUDA-enabled wheel is installed.

Local verification loaded PyTorch 2.8.0+cpu and torchvision 0.23.0+cpu. The CPU checkpoint round-trip passed. CUDA execution is unavailable in this build.
