# VLM-Gated Open-Set Control for CNN Skin Cancer Classification

An explainable research prototype that combines a ResNet50 skin-lesion classifier with two out-of-distribution (OOD) checks: Vision Transformer feature distance and Energy + ReAct scoring. The gate is intended to reject unfamiliar images instead of forcing every upload into one of the three trained cancer classes.

> [!CAUTION]
> This is an academic research prototype, not a validated medical device. It must not be used to diagnose, screen, triage, or guide treatment. Predictions require review by qualified healthcare professionals.

## Watch the demonstration

[![Open the full application demonstration](docs/assets/demo-result.jpg)](<21-30-26.mp4>)

**[Open or download the full 8 minute 15 second demonstration video](<21-30-26.mp4>)** (MP4, 2560 x 1600, stored with Git LFS).

The recording demonstrates the local Flask interface, image upload, model analysis, three-class probabilities, and the individual ViT and Energy gate decisions.

| Upload and analysis | Accepted result with gate evidence |
| --- | --- |
| [![Upload screen](docs/assets/demo-upload.jpg)](<21-30-26.mp4>) | [![Prediction result](docs/assets/demo-result.jpg)](<21-30-26.mp4>) |

## Why this project exists

A conventional closed-set classifier always chooses a known label, even when the input is unrelated to its training distribution. This project adds a combined acceptance gate around a three-class CNN:

1. Validate and preprocess the uploaded PNG/JPEG image.
2. Compute the ResNet50 class probabilities and Energy + ReAct score.
3. Extract a ViT embedding and measure its distance from the stored training center.
4. Accept the image only when **both** OOD checks pass.
5. Present the class result for accepted images, or an OOD warning for rejected images.

The three in-distribution classes are:

- Basal cell carcinoma (BCC)
- Melanoma
- Squamous cell carcinoma (SCC)

## System at a glance

![System architecture from the research report](docs/assets/system-architecture-figure.png)

*Conceptual architecture reproduced from Figure 6 of the included research report.*

| Layer | Implementation |
| --- | --- |
| Browser UI | Flask/Jinja pages with Bootstrap-style components and JavaScript upload handling |
| Web/API layer | Flask routes for HTML pages, multipart prediction, JSON prediction, and health status |
| Classifier | PyTorch ResNet50 fine-tuned for BCC, melanoma, and SCC |
| OOD gate | Hugging Face ViT distance plus Energy + ReAct scoring |
| Artifacts | ResNet weights, ViT training center, and calibrated thresholds stored under `flask_app/flask_app/models/` |
| Persistence | Uploaded files on local disk; no database is implemented |
| Research workflow | Jupyter/Colab notebook for data exploration, training, calibration, and evaluation |

### Conceptual request workflow

![End-to-end request workflow from the research report](docs/assets/end-to-end-workflow-figure.png)

*Conceptual workflow reproduced from Figure 11 of the included research report.*

Implementation note: the shipped `predict_image()` path currently calculates the ResNet50 classification before evaluating the combined gate. The HTML result hides class output for rejected inputs, but the JSON API still contains classification fields. See the [architecture notes](docs/ARCHITECTURE.md) and [code-quality review](docs/CODE_QUALITY_REVIEW.md) for the verified runtime flow and discrepancies from the report design.

## Implemented features

- Drag-and-drop or file-picker upload for PNG, JPG, and JPEG images.
- Three-class ResNet50 prediction with confidence and per-class probabilities.
- ViT embedding-distance OOD check against a stored training center.
- Energy + ReAct OOD check using the classifier feature representation.
- Conservative combined decision: both checks must pass.
- Human-readable HTML result page and machine-readable JSON endpoint.
- Per-detector scores, thresholds, and pass/fail evidence in every result.
- 16 MiB request-size limit and randomized server-side filenames.
- Lightweight health endpoint.
- Notebook-based exploratory analysis, training, calibration, plots, and OOD benchmarking.

There are no user accounts, authentication, authorization roles, database, background jobs, payment services, email services, containers, or CI/CD workflows in the current implementation.

## Reported research results

These values are preserved notebook/thesis outputs and were **not independently reproduced during the repository audit**.

| Evaluation item | Reported result |
| --- | ---: |
| Dataset | 3,040 images: 1,012 BCC, 1,005 melanoma, 1,023 SCC |
| Split | 2,432 training / 608 validation images |
| Final validation accuracy | 72.70% |
| Best recorded validation accuracy | 77.96% at epoch 9 |
| Combined-gate OOD rejection rate | 91.21% on the reported benchmark |
| Combined-score AUROC | 38.68% |

| Class | Precision | Recall | F1 score |
| --- | ---: | ---: | ---: |
| Basal cell carcinoma | 0.59 | 0.94 | 0.72 |
| Melanoma | 0.88 | 0.85 | 0.86 |
| Squamous cell carcinoma | 0.90 | 0.40 | 0.56 |

The low combined-score AUROC and the normalization direction deserve further investigation before using the gate as evidence of general OOD performance. Calibration also reuses ID samples that include the validation partition. Full methodology and implementation findings are recorded in the [code-quality review](docs/CODE_QUALITY_REVIEW.md) and [security review](docs/SECURITY_REVIEW.md).

## Read the full project documentation

Two PDFs are included for different audiences:

- **[View the complete research thesis/report - 143 pages](https://github.com/aacaas5/dual-signal-ood-gating-for-skin-cancer-detection/blob/main/VLM%20%E2%80%93%20Gated%20Open%20Set%20Control%20for%20CNN.pdf)**: opens the full PDF directly from GitHub and covers the academic motivation, literature review, methodology, requirements, design, implementation, testing, results, and conclusions.
- **[View the code-verified project documentation PDF](https://github.com/aacaas5/dual-signal-ood-gating-for-skin-cancer-detection/blob/main/docs/PROJECT_DOCUMENTATION.pdf)**: opens the concise engineering documentation based on the repository implementation and audit.

### Guide to the research report

| Chapter | What it covers |
| --- | --- |
| 1. Introduction | Problem background, research gap, objectives, scope, and project contribution |
| 2. Literature Review | CNN classification, open-set recognition, ViTs, energy scoring, ReAct, and related work |
| 3. Methodology | Dataset preparation, ResNet50 training, ViT features, thresholds, and evaluation metrics |
| 4. Software Requirements | Functional and non-functional requirements, use cases, and constraints |
| 5. Design | System architecture, component structure, sequence/activity models, and workflow |
| 6. Implementation | Notebook pipeline, Flask application, UI, inference, and artifact handling |
| 7. Testing | Functional tests and reported classifier/OOD evaluation results |
| 8. Conclusion | Findings, limitations, and future improvements |
| 9. References | Research literature and supporting sources |

### Engineering documentation map

| Document | Best used for |
| --- | --- |
| [Master documentation](docs/PROJECT_DOCUMENTATION.md) | Complete implementation overview and onboarding |
| [Architecture](docs/ARCHITECTURE.md) | Components, entry points, runtime data flow, and diagrams |
| [Features](docs/FEATURES.md) | End-to-end feature behavior and file-level traceability |
| [API reference](docs/API_REFERENCE.md) | Routes, requests, response schemas, and error behavior |
| [Data and artifacts](docs/DATABASE.md) | File-backed persistence, model artifacts, and absence of a database |
| [Authentication](docs/AUTHENTICATION.md) | Verified public-access model and missing controls |
| [Setup guide](docs/SETUP_GUIDE.md) | Installation, local execution, verification, and troubleshooting |
| [Deployment review](docs/DEPLOYMENT.md) | Current limitations and a production deployment blueprint |
| [Security review](docs/SECURITY_REVIEW.md) | Prioritized vulnerabilities and mitigations |
| [Code-quality review](docs/CODE_QUALITY_REVIEW.md) | Bugs, methodology risks, dead code, and improvement roadmap |
| [Environment variables](docs/ENVIRONMENT_VARIABLES.md) | Current configuration behavior and recommended variables |

## Repository map

```text
.
|-- Gate_Updated (2).ipynb              # Research, training, calibration, evaluation
|-- 21-30-26.mp4                        # Full application demonstration (Git LFS)
|-- VLM – Gated Open Set Control for CNN.pdf
|                                         # 143-page research report
|-- flask_app/
|   `-- flask_app/
|       |-- app.py                       # Flask routes and upload workflow
|       |-- config.py                    # Classes, paths, thresholds, limits
|       |-- model_utils.py               # Model construction, loading, OOD, inference
|       |-- requirements.txt             # Runtime Python dependencies
|       |-- models/
|       |   |-- resnet50_skin_cancer.pth # Classifier weights (Git LFS)
|       |   |-- vit_center.npy           # Reference ViT feature center
|       |   `-- thresholds.json          # Calibrated gate thresholds
|       |-- templates/                   # Jinja upload, result, and about pages
|       `-- static/                      # CSS and runtime upload directory
|-- flask_app.zip                        # Packaged snapshot of the Flask app
`-- docs/                                # Code-verified engineering documentation
```

## Quick start

### Prerequisites

- Git with [Git LFS](https://git-lfs.com/) enabled.
- Python 3.10-3.12 is the safest target for the declared ML dependency versions.
- Internet access on first inference so Hugging Face can obtain `google/vit-base-patch16-224` if it is not already cached.
- A GPU is optional for inference; notebook training is considerably faster with one.

### 1. Clone and restore large artifacts

```powershell
git clone https://github.com/aacaas5/dual-signal-ood-gating-for-skin-cancer-detection.git
cd dual-signal-ood-gating-for-skin-cancer-detection
git lfs install
git lfs pull
```

If the model or demonstration appears as a small text pointer, `git lfs pull` has not completed.

### 2. Create an environment and install packages

```powershell
cd flask_app\flask_app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Linux/macOS activation:

```bash
source .venv/bin/activate
```

### 3. Run the development application

```powershell
python app.py
```

Open <http://127.0.0.1:5000/>. The checked-in application binds to all interfaces and enables Flask debug mode, so run it only on a trusted development machine.

### 4. Call the JSON API

```powershell
curl.exe -X POST `
  -F "file=@C:\path\to\lesion.jpg" `
  http://127.0.0.1:5000/api/predict
```

## HTTP endpoints

| Method | Path | Result | Authentication |
| --- | --- | --- | --- |
| `GET` | `/` | Upload page | None |
| `POST` | `/predict` | HTML prediction/result flow | None |
| `POST` | `/api/predict` | JSON prediction and OOD evidence | None |
| `GET` | `/about` | Project information page | None |
| `GET` | `/health` | Process/model-reference status | None |

Uploads must use a multipart field named `file`; accepted filename extensions are `png`, `jpg`, and `jpeg`. See the [API reference](docs/API_REFERENCE.md) for the exact JSON schema, validation behavior, and errors.

## Model artifacts and configuration

| Artifact | Purpose |
| --- | --- |
| `models/resnet50_skin_cancer.pth` | Fine-tuned ResNet50 state dictionary |
| `models/vit_center.npy` | Mean ViT embedding used by the distance detector |
| `models/thresholds.json` | ViT, Energy, and ReAct thresholds |

The repository currently references no environment variables. Runtime values such as debug mode, host, artifact paths, upload directory, and model identifier are static Python configuration. Before deployment, move these settings to validated environment-driven configuration as described in [ENVIRONMENT_VARIABLES.md](docs/ENVIRONMENT_VARIABLES.md).

## Testing and reproducibility status

The notebook and thesis contain recorded evaluation outputs, but the repository does not include an executable automated test suite. The documentation audit verified file structure, route behavior, artifact references, and static implementation claims; it did not reproduce full model inference in the available Python 3.14 environment because the declared stack targets an older Python/dependency range and `transformers` was unavailable.

Before changing model behavior, add:

- Unit tests for boundary behavior of both detectors and the combined gate.
- Route tests for missing, empty, invalid, oversized, corrupt, ID, and OOD uploads.
- Regression samples with versioned artifact hashes and expected score tolerances.
- A clean-environment smoke test that verifies external model download/cache behavior.

## Production readiness

There is no build pipeline, production WSGI server, container, or deployment automation. Do not expose `python app.py` to the public internet. A production deployment needs, at minimum, debug mode disabled, a production WSGI server, request rate limits, authentication or network access control, private upload storage with deletion/retention rules, robust readiness checks, pinned dependencies, logging controls, and TLS at a reverse proxy.

## Contributing

Keep web/runtime changes separate from research/model changes. Do not commit patient images, credentials, cache files, or generated uploads. For every model revision, record the exact dataset split, random seeds, package versions, artifact hashes, thresholds, and evaluation results, and add tests that preserve the intended gate semantics.

## License and citation

No software license or formal citation file is currently included. Until the owner adds one, do not assume permission to redistribute or reuse the code, weights, dataset derivatives, figures, or report beyond applicable law. If you build on this work, contact the repository owner for the preferred academic citation.
