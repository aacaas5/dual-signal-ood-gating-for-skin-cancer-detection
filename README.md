# VLM - Gated Open-Set Control for CNN Skin Cancer Classification

Research prototype for three-class skin-lesion classification with an out-of-distribution (OOD) gate. A Colab notebook trains and evaluates a ResNet50 classifier, Energy/ReAct scoring, and a ViT-distance gate. A Flask application exposes browser and JSON upload workflows using the exported model artifacts.

> **Research use only.** This repository is not a validated medical device and must not be used for diagnosis or treatment decisions.

## Main features

- Classifies basal cell carcinoma, melanoma, and squamous cell carcinoma.
- Rejects inputs unless both ViT distance and Energy + ReAct checks pass.
- Provides an HTML upload flow (`POST /predict`) and JSON API (`POST /api/predict`).
- Reports individual gate scores, thresholds, pass/fail states, confidence, and class probabilities.
- Includes a health endpoint and a research notebook with EDA, training, evaluation, and OOD benchmarking.

## Technology stack

Python, PyTorch, torchvision, Hugging Face Transformers, Flask, Pillow, NumPy, Jinja, Bootstrap, and Font Awesome. The notebook additionally uses pandas, scikit-learn, SciPy, OpenCV, Matplotlib, Seaborn, and tqdm.

## Repository layout

```text
Gate_Updated (2).ipynb       Training, evaluation, and OOD benchmark notebook
flask_app/flask_app/         Deployable Flask application
  app.py                     Routes and upload workflow
  model_utils.py             Model loading and inference
  config.py                  Static runtime configuration
  models/                    Exported weights, center, and thresholds
  templates/                 Jinja pages
  static/                    CSS and publicly served uploads
flask_app.zip                Byte-identical packaged snapshot of the app files
VLM ... CNN.pdf              Existing 143-page thesis/report
docs/                        Code-verified technical documentation
```

## Requirements

- Python 3.10-3.12 is the safest target for the declared ML dependency range.
- Internet access on first model initialization to download `google/vit-base-patch16-224` and, if not cached, torchvision's ResNet50 ImageNet weights.
- Approximately 1 GB of free memory beyond Python/runtime overhead; GPU is optional for inference but recommended for notebook training.

The current machine's Python 3.14 environment does not have `transformers` installed, so full inference was not executed during the documentation audit.

## Install and run locally

```powershell
cd flask_app\flask_app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000/`. The checked-in configuration binds to all interfaces and enables debug mode, so use it only on a trusted development machine.

Example API call:

```powershell
curl.exe -X POST -F "file=@C:\path\to\lesion.jpg" http://127.0.0.1:5000/api/predict
```

No environment variables, database, migrations, seeding, lint command, format command, automated test command, production server, container, or deployment pipeline are implemented in the repository.

## Testing and verification

There is no automated test suite. Before changing model behavior, add unit tests for gate boundaries and upload validation, integration tests for all routes, and regression tests against versioned model artifacts. Notebook outputs record a final validation accuracy of 72.70% and a combined-gate OOD AUROC of 38.68%; see the audit for important methodology caveats.

## Production build and deployment

There is no build step. Do not deploy `python app.py`: it uses Flask's development server with `DEBUG=True`. A production deployment needs an environment-driven configuration, production WSGI server, request limits/rate limiting, private upload storage with retention, model readiness checks, pinned dependencies, and TLS/reverse-proxy configuration.

## Documentation

- [Master project documentation](docs/PROJECT_DOCUMENTATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Features](docs/FEATURES.md)
- [API reference](docs/API_REFERENCE.md)
- [Data and persistence](docs/DATABASE.md)
- [Authentication and authorization](docs/AUTHENTICATION.md)
- [Setup guide](docs/SETUP_GUIDE.md)
- [Deployment review](docs/DEPLOYMENT.md)
- [Security review](docs/SECURITY_REVIEW.md)
- [Code-quality review](docs/CODE_QUALITY_REVIEW.md)
- [Environment variables](docs/ENVIRONMENT_VARIABLES.md)

## Contributing

Keep application behavior changes separate from model/research changes. Add tests and record the exact data split, random seeds, package versions, artifact hashes, and evaluation results for every model revision. Do not commit uploaded medical images or secrets.
