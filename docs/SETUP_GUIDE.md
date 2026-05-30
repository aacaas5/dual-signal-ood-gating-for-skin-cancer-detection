# Setup Guide

## Prerequisites

- Python and `venv`; Python 3.10-3.12 is the conservative target for this unpinned ML stack.
- Internet access on first model load unless Hugging Face and torchvision assets are already cached.
- Model files already present under `flask_app/flask_app/models/`.
- Optional CUDA-capable GPU and compatible PyTorch build.

## Web application installation

```powershell
cd flask_app\flask_app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Linux/macOS activation uses `source .venv/bin/activate`.

## Environment setup

No project environment variables are read. Do not create a `.env` expecting it to change `DEBUG`, paths, host, port, model ID, or secret; those are hardcoded Python values. See `ENVIRONMENT_VARIABLES.md`.

## Development mode

```powershell
cd flask_app\flask_app
python app.py
```

The process preloads the detector and listens on `0.0.0.0:5000` with debug enabled. Open `http://127.0.0.1:5000`. Keep this on a trusted development network only.

## Smoke checks

```powershell
curl.exe http://127.0.0.1:5000/health
curl.exe -X POST -F "file=@C:\path\to\image.jpg" http://127.0.0.1:5000/api/predict
```

`/health` is not a complete readiness check. Verify one known test image and inspect server startup logs.

## Notebook setup

The notebook was authored for Google Colab and expects:

```text
/content/drive/MyDrive/new_dataset.zip
/content/drive/MyDrive/image.zip
```

The first three cells mount Drive and unzip those archives. The datasets are not included in this repository.

The notebook imports at least: NumPy, pandas, Matplotlib, Seaborn, Pillow, tqdm, OpenCV, scikit-learn, SciPy, PyTorch, torchvision, and Transformers. There is no notebook requirements/lock file, so exact environment reproduction is currently unsupported. Stored output records PyTorch `2.9.0+cu128` on a Tesla T4, but that is historical output, not an enforced dependency.

Run cells in order; later cells rely heavily on global variables. Training uses 20 epochs and can be slow without CUDA.

## Model artifact export

`save_models.py` provides `save_for_flask_deployment(...)`, but the notebook does not import or invoke it in an executable cell. The example passes:

- trained `resnet`;
- `vit_center`;
- `vit_threshold`;
- `energy_threshold_react`;
- `react_threshold`.

Export to the actual app directory explicitly; the helper's relative default can point somewhere different depending on the current working directory. Version and hash artifacts before replacing deployed files.

## Database setup/migrations/seeding

Not applicable; no database exists.

## Testing

No automated test command is implemented. `pytest`, test files, and coverage configuration are absent. Python source was syntax-checked during audit, but full inference was not run in the audit interpreter because `transformers` was not installed.

## Linting and formatting

No linter or formatter is configured. Recommended future baseline: Ruff plus a documented notebook formatter, but no command is claimed as currently supported.

## Production build/run

There is no build step and no verified production run command. Do not use `python app.py` in production. Implement the controls in `DEPLOYMENT.md` first.

## Docker and deployment

No Dockerfile, Compose file, orchestration manifest, or cloud configuration exists.
