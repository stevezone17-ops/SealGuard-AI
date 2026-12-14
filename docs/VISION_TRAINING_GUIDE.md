# Visual experiment commands

From the repository root, install the vision dependencies into the same Python environment used by the API. Windows PowerShell:

```powershell
.\scripts\setup.ps1
.\backend\.venv\Scripts\python.exe -m pip install -r ml/requirements-vision.txt
.\scripts\dev.ps1
```

Open the Visual Inspection module at http://localhost:3000/dashboard/visual-inspection. In another terminal, after receiving the publisher archive:

```powershell
.\scripts\download-visual-dataset.ps1 -Archive 'D:\Downloads\metal_nut.tar.xz'
.\scripts\validate-visual-dataset.ps1
.\scripts\train-vision-models.ps1 -Family autoencoder -Resolution 224 -Epochs 5
```

Repeat development for cnn, features and patchcore. Use the validation report to record the selected family and configuration before evaluating. The following example assumes the recorded selection includes autoencoder-224-5.

```powershell
.\backend\.venv\Scripts\python.exe -m ml.vision.freeze autoencoder-224-5
.\scripts\evaluate-vision-models.ps1 -Identifier autoencoder-224-5
```

Equivalent commands with an activated Python 3.12 environment on Windows, Linux or macOS:

```sh
python -m pip install -r backend/requirements.txt -r ml/requirements-vision.txt
python -m ml.vision.acquire /path/to/metal_nut.tar.xz
python -m ml.vision.quality
python -m ml.vision.develop autoencoder --resolution 224 --epochs 5
python -m ml.vision.freeze autoencoder-224-5
python -m ml.vision.evaluate autoencoder-224-5
```

Start the API from backend with `python -m uvicorn app.main:app`. Start the frontend from frontend with `npm ci` followed by `npm run dev`. Development runs automatically select CUDA when available and otherwise use CPU, with batch size four, seed 42 and one loader process. The default uses 128 pixels for a low-cost initial run. Assess small-defect visibility before selecting a final resolution. A run identifier may be used once per local output tree.
