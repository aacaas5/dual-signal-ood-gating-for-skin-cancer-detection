# Project Documentation

**Project:** VLM - Gated Open-Set Control for CNN-Based Skin Cancer Classification  
**Generated:** 2026-08-29  
**Scope:** Complete code, notebook, artifact, configuration, UI, packaging, and existing-report audit

## 1. Executive summary

This repository is a research prototype that classifies skin-lesion images into basal cell carcinoma, melanoma, or squamous cell carcinoma and attempts to reject unsuitable inputs with a combined OOD gate. The research workflow lives in `Gate_Updated (2).ipynb`; the deployed workflow is a small server-rendered Flask application under `flask_app/flask_app/`.

The architecture is intentionally simple: a multipart image is saved to a public static folder, a process-global detector loads ResNet50 and ViT models, inference calculates class probabilities plus ViT-distance and Energy/ReAct scores, and Flask returns HTML or JSON. There is no database, user system, authentication, authorization, queue, cache, scheduler, webhook, payment system, email/SMS service, container, CI/CD workflow, or production server configuration.

The prototype is not production- or clinical-ready. Critical/high-priority findings include exposed Flask debug mode, public retention of uploaded medical images, misleading "gate-before-classify" semantics, fail-open behavior when artifacts are missing, and an evaluation formula that reverses the direction of a negative energy score. The notebook's final recorded validation accuracy is 72.70%, while the recorded combined-score AUROC is 38.68%; these values are notebook outputs, not independently reproduced results.

## 2. What this project does

The intended user is a researcher, evaluator, or demonstration user who uploads a dermoscopic image. The application:

1. checks that a file field exists and that the filename ends in `.png`, `.jpg`, or `.jpeg`;
2. stores the file with a UUID-prefixed, sanitized filename;
3. performs ResNet50 classification;
4. computes an Energy score after ReAct clipping of ResNet features;
5. computes Euclidean distance from a stored ViT embedding center;
6. accepts the image only when both gate scores meet their thresholds; and
7. renders a result page or returns JSON.

The code describes this as "gate-before-classify," but `model_utils.py` performs classification first and always includes the predicted class and probabilities in its result. The HTML hides classification for rejected inputs; the API does not.

## 3. Technology stack

| Area | Technology | Verified use |
| --- | --- | --- |
| Research | Jupyter/Google Colab | Drive mounting, dataset extraction, EDA, training, benchmarking |
| ML | PyTorch and torchvision | ResNet50 training, feature extraction, inference, Energy scoring |
| Vision embeddings | Hugging Face Transformers | `ViTImageProcessor` and `ViTModel` for `google/vit-base-patch16-224` |
| Data/science | NumPy, pandas, scikit-learn, SciPy, OpenCV | Statistics, split, metrics, features, image preprocessing experiments |
| Visualization | Matplotlib, Seaborn | Notebook plots and confusion matrices |
| Web | Flask, Werkzeug, Jinja | Routes, multipart uploads, template rendering, JSON responses |
| Image I/O | Pillow | Decoding and RGB conversion |
| UI | Bootstrap 5.3, Font Awesome 6.4, custom CSS/JavaScript | CDN-loaded server-rendered pages |
| Persistence | Local filesystem | Models and uploads only; no database |

`flask_app/flask_app/requirements.txt` covers only runtime packages and uses lower bounds rather than reproducible pins. It does not describe the notebook environment.

## 4. Repository structure

```text
repository root
|- Gate_Updated (2).ipynb
|  `- 35 code cells: data loading -> EDA -> training -> OOD evaluation
|- flask_app.zip
|  `- packaged copy of the Flask app and five uploads
|- flask_app/flask_app/
|  |- app.py                 Flask setup, routes, upload orchestration
|  |- config.py              paths, thresholds-related constants, Flask settings
|  |- model_utils.py         detector, model loading, scoring, prediction
|  |- save_models.py         notebook-to-Flask artifact export helper
|  |- requirements.txt       Flask runtime dependencies
|  |- models/
|  |  |- resnet50_skin_cancer.pth
|  |  |- vit_center.npy
|  |  `- thresholds.json
|  |- templates/             index, result, and about pages
|  `- static/
|     |- css/style.css
|     `- uploads/            31 retained, publicly served input images
|- VLM - Gated Open Set Control for CNN.pdf
|  `- pre-existing 143-page thesis/report; reference material, not runtime
`- 21-30-26.mp4             binary video with no runtime reference
```

The ZIP's overlapping source, templates, model artifacts, CSS, and five uploads were SHA-256 compared and are byte-identical to the expanded application. The expanded upload directory contains 31 files, so the ZIP is a packaged subset rather than the sole source of truth.

## 5. Architecture

```mermaid
flowchart LR
    User[Browser or API client] --> Flask[Flask app.py]
    Flask --> Validate[Filename/size checks]
    Validate --> Uploads[static/uploads]
    Flask --> Detector[SkinCancerOODDetector]
    Detector --> ResNet[ResNet50 classifier]
    Detector --> Energy[ResNet features + ReAct + Energy]
    Detector --> ViT[Hugging Face ViT embedding]
    Models[Local weights, center, thresholds] --> Detector
    Hub[Hugging Face Hub / torchvision cache] --> Detector
    ResNet --> Decision[Combined AND gate]
    Energy --> Decision
    ViT --> Decision
    Decision --> HTML[Jinja result]
    Decision --> JSON[API response]
```

Deployment is a single Python process. `app.py:24-32` holds one detector in a module-level global. Model loading is deferred until `get_detector()` is called, except direct `python app.py` execution explicitly preloads it at `app.py:130-131`.

## 6. Application entry points

- Research: run notebook cells from top to bottom in Google Colab. Cells 0-2 mount Drive and extract `new_dataset.zip` and `image.zip` into `/content`.
- Web application: `flask_app/flask_app/app.py:124-134` calls `get_detector()` and starts Flask on `0.0.0.0:5000`.
- WSGI import point: `app:app` can be imported from the application directory, although no production WSGI dependency/configuration is included.
- Artifact export: `save_models.py:9-63` defines `save_for_flask_deployment(...)`; the example is only a string and is not invoked.

## 7. Complete feature list

### 7.1 Research data loading and EDA

Notebook cells 4-10 enumerate 3,040 skin-cancer images across three classes and 16,419 OOD benchmark images across 19 categories, visualize distributions and samples, and calculate 29 handcrafted color/texture/shape features for 500 samples. The handcrafted features, hair removal, color constancy, and contrast enhancement are exploratory only; they are not connected to classifier training or Flask inference.

### 7.2 ResNet50 training and evaluation

Notebook cells 11-19 create a stratified 80/20 split (2,432 train, 608 validation), apply online augmentation, freeze ResNet50 except for a dropout/linear head, and train for 20 epochs using SGD, OneCycleLR, cross entropy, and AMP. Stored outputs show best validation accuracy of 77.96% at epoch 9, but no checkpoint restore exists; final evaluation reports 72.70%.

### 7.3 Energy and ReAct OOD benchmarking

Cells 20-27 extract 2,048-dimensional ResNet features, set the ReAct clip at the 90th percentile, and set energy thresholds at the 95th percentile. Stored outputs report Energy + ReAct AUROC 61.47%, FPR95 82.40%, and average OOD rejection 4.16%.

### 7.4 ViT combined gate

Cells 28-34 load `google/vit-base-patch16-224`, compute a 768-dimensional center, set the distance threshold at the 90th percentile, and combine ViT and Energy decisions with logical AND. Stored outputs report 91.21% benchmark rejection but combined-score AUROC 38.68% and FPR95 92.80%. High rejection is not by itself evidence of good discrimination; the repository does not report the gate's ID false-rejection rate using the same Boolean decision.

### 7.5 Browser upload and result rendering

`templates/index.html:60-81` submits a multipart form to `/predict`. JavaScript at lines 147-206 supports click/drag/drop, previews browser-recognized image types, and shows a loading state. The server saves the file, invokes inference, adds a static image URL and timestamp, and renders `result.html`. Classification is displayed only when the gate accepts the image; OOD scores are always displayed.

### 7.6 JSON prediction API

`app.py:81-109` implements the same upload and inference process but returns the detector dictionary directly. Unlike the UI, JSON includes a predicted cancer class and probabilities even for rejected OOD inputs.

### 7.7 About and health pages

`GET /about` renders an explanation of the methods. `GET /health` returns `{"status":"healthy","model_loaded":<boolean>}`. It does not load or test the models and can report healthy when dependencies or artifacts are unusable.

## 8. User roles

No user identity, role, or permission model exists. Conceptual actors are:

- browser visitor: views pages and submits images;
- API client: submits images and receives JSON;
- operator: checks `/health` and starts the process;
- researcher: runs the notebook and exports artifacts.

All routes are public and equivalent from an authorization perspective.

## 9. Frontend architecture

The frontend is server-rendered Jinja, not a separate SPA.

| Page | Components/behavior | Request | Backend | Persistence |
| --- | --- | --- | --- | --- |
| `/` | Upload card, drag/drop, preview, loading button | `POST /predict` | `predict()` | Uploaded file |
| `/predict` result | Image, gate decision, optional classification, scores | Generated by form POST | `predict()` -> detector | Same uploaded file |
| `/about` | Static method/stack explanation | `GET /about` | `about()` | None |

There is no client-side routing, global state, authentication state, API client, caching, component framework, or formal form-validation library. Browser validation is advisory; server validation is authoritative. Bootstrap and Font Awesome depend on third-party CDNs without Subresource Integrity attributes.

## 10. Backend architecture

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Flask route
    participant F as Filesystem
    participant D as Detector
    participant M as ResNet/ViT
    C->>R: multipart POST with file
    R->>R: field, name, extension, size checks
    R->>F: save UUID + secure filename
    R->>D: predict(path)
    D->>M: classification and feature inference
    M-->>D: logits and embeddings
    D->>D: Energy/ReAct + ViT distance + AND gate
    D-->>R: result dictionary
    R-->>C: HTML or JSON
```

There are no controller/service/repository layers beyond route functions and `SkinCancerOODDetector`. Error handling consists of `try/except Exception` in both prediction routes, returning the raw exception text with HTTP 500.

## 11. Complete application flow

### Browser flow

User selects image -> browser previews it -> form posts to `/predict` -> Flask validates filename metadata -> file is saved publicly -> `get_detector()` returns or constructs the detector -> ResNet classifies -> ResNet features produce Energy/ReAct score -> ViT produces embedding distance -> both thresholds are applied -> result dictionary receives image URL/time -> Jinja hides or shows classification based on gate -> response is rendered.

### API flow

Client posts multipart image -> identical validation/save/inference path -> all detector fields are serialized -> client receives gate result, classification, probabilities, and scores. No uploaded-file URL or timestamp is returned.

### Model initialization flow

Construct detector -> choose CUDA if available -> build/load classifier -> construct a second ResNet feature extractor -> download/load Hugging Face ViT -> load local ViT center -> load thresholds. Local ResNet weights and ViT center are present and structurally valid. The model state has 320 keys and a `(3, 2048)` final weight matrix; `vit_center.npy` is finite float32 with shape `(768,)`.

## 12. API reference

| Method | Endpoint | Purpose | Authentication | Request | Response |
| --- | --- | --- | --- | --- | --- |
| GET | `/` | Upload page | None | None | HTML |
| POST | `/predict` | Browser prediction | None | multipart `file` | HTML result; JSON on error |
| POST | `/api/predict` | Machine prediction | None | multipart `file` | JSON result/error |
| GET | `/about` | Method description | None | None | HTML |
| GET | `/health` | Process/model-loaded flag | None | None | JSON |

Detailed schemas and errors are in `API_REFERENCE.md`. No versioning, OpenAPI document, content negotiation, CORS configuration, API key, session, or rate limiting exists.

## 13. Database architecture

No database, ORM, schema, migration, relation, index, seed, transaction, or soft deletion exists. Persistence is file-based:

```mermaid
flowchart TD
    Upload[User image] --> Public[static/uploads/UUID_filename]
    Weights[resnet50_skin_cancer.pth] --> Runtime[Detector]
    Center[vit_center.npy] --> Runtime
    Thresholds[thresholds.json] --> Runtime
```

Uploads have no metadata index, ownership, expiry, cleanup, encryption, or retention policy.

## 14. Authentication and authorization

None is implemented. `SECRET_KEY` is assigned, but no sessions, cookies, login, password, registration, OAuth, JWT, role, permission, reset, verification, or logout flow uses it. Every route is public.

## 15. Third-party services

| Integration | Purpose | Configuration | Failure behavior |
| --- | --- | --- | --- |
| Hugging Face Hub | Download ViT processor/config/weights for `google/vit-base-patch16-224` | Hardcoded model ID; standard HF cache; optional `HF_TOKEN` is mentioned only by notebook output, not read by project code | Initialization/request fails and raw error may reach client |
| PyTorch/torchvision model cache | Load ImageNet ResNet50 weights for feature extractor | Hardcoded weights enum; standard torch cache | Initialization/request fails |
| jsDelivr | Bootstrap CSS/JS | Hardcoded URLs in all templates | Page loses layout/interaction styling |
| cdnjs | Font Awesome CSS | Hardcoded URL in all templates | Icons disappear |
| Google Drive/Colab | Notebook dataset source | Fixed `/content/drive/MyDrive/*.zip` paths | Notebook cells fail |

No OpenAI/VLM API is used; "VLM" refers to the project concept, while the actual embedding model is ViT.

## 16. Important functions and services

| Item | Location | Inputs -> outputs | Dependencies and side effects | Error cases/callers |
| --- | --- | --- | --- | --- |
| `get_detector()` | `app.py:26-32` | none -> singleton detector | Mutates module global; loads large models/downloads | Called by both prediction routes and direct startup; initialization errors propagate |
| `allowed_file()` | `app.py:34-37` | filename -> bool | Extension-only check | Called by both POST routes |
| `predict()` route | `app.py:46-78` | multipart file -> HTML/JSON error | Writes file, runs inference | 400 validation; raw 500 exception |
| `api_predict()` | `app.py:81-109` | multipart file -> JSON | Writes file, runs inference | Same as UI route |
| `SkinCancerOODDetector.__init__` | `model_utils.py:16-31` | config module -> initialized detector | GPU selection, model/file/network I/O | Missing dependencies/downloads/artifact mismatch |
| `_load_resnet()` | `model_utils.py:33-69` | configured path -> classifier/extractor/FC | Loads pickle-based PyTorch state and pretrained weights | Missing weights silently use random classifier |
| `_load_vit()` | `model_utils.py:71-85` | model ID/center path -> ViT and center | Hugging Face download/cache, NumPy load | Missing center silently uses zeros |
| `_load_thresholds()` | `model_utils.py:87-101` | JSON path -> three floats | File read | Missing keys/files silently use defaults; no schema validation |
| `extract_vit_embedding()` | `model_utils.py:103-112` | Pillow image -> 768-vector | ViT inference | Decode/model/device errors propagate |
| `compute_energy_with_react()` | `model_utils.py:114-126` | 2048-vector -> float | Clip, FC forward pass | Shape/device/numeric errors propagate |
| detector `predict()` | `model_utils.py:128-180` | image path -> result dict | Decodes image and runs all models | Corrupt/oversized/model errors propagate |
| `save_for_flask_deployment()` | `save_models.py:9-63` | model, center, thresholds, output dir -> files | Overwrites artifacts | No validation/atomic writes |

Notebook functions include `hair_removal` (cell 7), `color_constancy` (cell 7), handcrafted feature extractors (cell 9), two dataset classes (cells 12 and 20), energy helpers/benchmark (cells 21 and 23), `compute_ood_metrics` (cell 25), `extract_vit_embedding` (cell 28), and `combined_gate_vit_energy` (cell 30).

## 17. Environment variables

The application references no environment variables. All paths/settings are Python constants in `config.py`, and model IDs are hardcoded in `model_utils.py`. No `.env` or `.env.example` exists; creating a variable list would invent unsupported configuration. Recommended future variables are documented separately but clearly marked as proposals.

## 18. Installation

```powershell
cd flask_app\flask_app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The runtime dependency file does not pin exact versions. The audit environment had Flask, PyTorch, torchvision, Pillow, and NumPy, but lacked `transformers`; therefore full app import/inference was not possible without changing the environment. Python AST parsing succeeded for all four Python source files.

## 19. Local development

Run `python app.py` from `flask_app/flask_app`. First initialization may download ViT and torchvision assets. Use only on a trusted machine because debug mode is enabled and the server binds to every interface. There is no hot-reload-specific configuration beyond Flask debug behavior.

## 20. Testing

There are no test files, test framework configuration, fixtures, mocks, or coverage configuration in the repository. The existing thesis describes functional test cases, but no executable suite is included. Static verification performed for this audit:

- recursively inventoried non-generated files;
- parsed all Python files with `ast` successfully;
- inspected all 35 notebook code cells and stored text outputs;
- validated model artifact keys/shapes and finite center/threshold values;
- verified ZIP overlap by SHA-256;
- extracted and inspected the existing 143-page PDF;
- confirmed installed-package constraints and that `transformers` is absent in the audit interpreter.

Missing coverage includes route success/error cases, content validation, detector thresholds, artifact absence/corruption, API schema, concurrent first load, OOD/ID regression sets, and privacy/retention behavior.

## 21. Production build

No compilation or asset build exists. Templates use CDN assets directly. The artifact set is already checked in. A reproducible ML build is not possible from the repository alone because training datasets are absent, notebook dependencies are not pinned, and random seeds/model checkpoint metadata are incomplete.

## 22. Deployment

Only Flask's development launcher exists. There is no Dockerfile, Compose, Kubernetes, Terraform, cloud manifest, reverse-proxy config, WSGI server dependency, or CI/CD workflow. The documented production path must therefore be considered a target architecture rather than a verified command: environment-driven configuration -> pinned install -> artifact integrity check -> production WSGI server -> reverse proxy/TLS -> private object storage/retention -> monitoring.

## 23. Security analysis

| Severity | Finding | Evidence | Recommended fix |
| --- | --- | --- | --- |
| Critical | Network-exposed Flask debugger | `config.py:33`, `app.py:134` | Disable debug by default; use environment config and production WSGI |
| High | Uploaded medical images are public and retained indefinitely | `config.py:15`, `app.py:65/100`, Flask static route | Store outside static root, restrict access, delete after inference, define consent/retention |
| High | Missing artifacts silently enable random/default inference | `model_utils.py:45-50`, `79-85`, `89-101` | Fail startup/readiness and verify hashes/schema |
| High | Gate is applied after classification and API exposes rejected classifications | `model_utils.py:137-178`, `app.py:104-106` | Gate first; omit/nullable classification on rejection |
| Medium | Extension-only upload validation | `app.py:34-37` | Decode/verify before durable storage; enforce pixels/MIME and decompression limits |
| Medium | No rate/concurrency limits | both public POST routes | Add proxy/app rate limits, request timeouts, bounded workers |
| Medium | Raw exception disclosure | `app.py:77-78`, `108-109` | Log a request ID server-side; return generic error |
| Medium | Lazy singleton initialization has no lock | `app.py:24-32` | Load once at startup or protect with lock/process lifecycle |
| Medium | Third-party CDN assets lack SRI/CSP | template heads/scripts | Self-host or add integrity/crossorigin plus CSP |
| Low | Hardcoded Flask secret | `config.py:32` | Generate externally even though sessions are currently unused |

No SQL injection, SSRF, OAuth flaw, password-storage flaw, or database access-control issue applies because those facilities do not exist. Jinja autoescaping mitigates direct filename/result XSS in normal template expressions.

## 24. Known and potential issues

### Confirmed implementation/research issues

- The runtime performs classification before gating and returns labels for rejected API inputs.
- Runtime energy features do not copy BatchNorm buffers from the trained model: `_load_resnet()` copies named parameters only (`model_utils.py:59-62`), while the notebook uses `load_state_dict` for all non-FC state in cell 20. Updated running statistics can therefore differ from calibration.
- Notebook cell 32 calculates `energy / energy_threshold_react` even though both values are negative; higher, more OOD energy produces a smaller ratio. `max(...)` is not a directionally valid combined anomaly score, invalidating that combined-score AUROC interpretation.
- ViT center and energy/ReAct thresholds are calibrated from all 3,040 ID images, including the later validation subset (cells 20-21 and 29), causing evaluation leakage.
- No best checkpoint is saved/restored; epoch 20 is evaluated after epoch 9 recorded the best validation accuracy.
- If the dataset becomes more than 10% imbalanced, notebook cell 12 enters an unfinished branch without assigning `balanced_paths`/`balanced_labels`, causing cell 13 to fail.
- Energy benchmark errors return `None`; cell 23 leaves failed images in the denominator without rejecting them, while cell 31 rejects exceptions and metric collection skips them. Methods are not compared under one error policy.
- The health endpoint is a liveness hint, not readiness: it does not verify model files or inference.

### Discrepancies and suspicious/stale items

- Notebook preprocessing functions are demonstrated but unused by the training transform and runtime, contrary to broad report wording that preprocessing is incorporated.
- `config.REACT_PERCENTILE` is unused by runtime; the actual clip value comes from `thresholds.json`.
- `redirect` is imported in `app.py` but unused.
- `save_model_artifacts()` in `model_utils.py` duplicates `save_for_flask_deployment()`.
- `mean_feat` and `std_feat` in notebook cell 21 are computed but unused.
- Embedded notebook outputs contain mojibake, broad `except:` blocks, and suppressed warnings.
- `21-30-26.mp4` has no source-code reference or documented role.
- `__pycache__`, a packaged ZIP, and user uploads are committed as project artifacts; no `.gitignore` exists.

## 25. Code-quality recommendations

### Must fix

1. Correct the gate/classification ordering and API contract.
2. Make artifact absence/corruption a startup failure and implement real readiness.
3. Correct combined anomaly-score math and eliminate calibration leakage before reporting metrics.
4. Copy the complete non-FC state, including BatchNorm buffers, into the energy feature extractor or reuse one authoritative backbone.
5. Disable debug/network exposure and remove public upload retention.

### Should fix

1. Add application factory/config classes, structured logging, typed result schema, central upload service, and uniform error handlers.
2. Pin/lock dependencies and create separate runtime and research environments.
3. Add unit, integration, security, concurrency, and model-regression tests.
4. Save/restore the best checkpoint and capture seeds, dataset manifests, metrics, and artifact hashes.
5. Replace deprecated `torch.cuda.amp` notebook APIs with `torch.amp` equivalents.

### Nice to have

1. Extract notebook code into importable modules and keep the notebook as orchestration/visualization.
2. Remove duplicate/dead helpers and imports.
3. Add accessible progressive enhancement and locally hosted UI dependencies.
4. Add model cards, data cards, and experiment tracking.

## 26. Improvement roadmap

1. **Safety containment:** debug off, localhost by default, private temporary uploads, generic errors, artifact fail-fast.
2. **Scientific correction:** training-only calibration, valid combined score, ID/OOD operating-point analysis, checkpoint selection, reproducible seeds.
3. **Contract hardening:** gate-first result schema, explicit rejected response, validated image decoder, readiness endpoint.
4. **Engineering baseline:** application factory, config from environment, locks/startup loading, structured logs, test suite, dependency lock.
5. **Productionization:** production WSGI/container, TLS proxy, limits, observability, retention/privacy controls, CI security/test gates.
6. **Clinical governance:** external validation, subgroup/failure analysis, calibration, human oversight, regulatory and privacy review.

## 27. Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| `ModuleNotFoundError: transformers` | Runtime requirements not installed | Activate venv and install `requirements.txt` |
| First prediction is slow/fails | ViT/ResNet download or cache/network issue | Pre-cache exact models; verify outbound network and disk |
| Model loads on CPU | CUDA unavailable/incompatible | Confirm PyTorch CUDA build/driver; CPU is supported but slower |
| HTTP 413 | File exceeds 16 MiB | Upload a smaller image; add explicit 413 handler for UI quality |
| JSON 500 after upload | Corrupt/spoofed image, artifact problem, download failure | Check server logs; current response may expose raw detail |
| `/health` says loaded false | No prediction in WSGI-imported process | This is current lazy behavior, not necessarily failure |
| Notebook cannot find data | Colab Drive ZIPs/paths absent | Provide `new_dataset.zip` and `image.zip` at expected Drive paths |

## 28. Glossary

- **ID:** In-distribution input expected by the model.
- **OOD:** Out-of-distribution input outside the intended training domain.
- **Energy score:** Here, negative log-sum-exp of logits; lower is treated as more ID-like.
- **ReAct:** Activation clipping intended to reduce OOD overconfidence.
- **ViT:** Vision Transformer used for CLS-token embeddings.
- **Gate:** Boolean policy requiring both ViT and Energy checks to pass.
- **FPR95:** False-positive rate at approximately 95% true-positive rate.
- **AUROC/AUPR:** Threshold-independent ranking metrics.

## 29. Final architecture summary

The repository is a two-part research prototype: a stateful Colab notebook produces model/calibration artifacts, and a stateless-in-HTTP but stateful-in-process Flask app consumes them. The only durable application data is local files. The major technical boundary is `SkinCancerOODDetector`, which currently combines classification and gating in one synchronous method. The fastest path to a trustworthy system is to make the gate a true precondition, validate and isolate uploads, fail closed on artifacts, correct/reproduce the evaluation, and then add production lifecycle and testing controls.

## Verification checklist

- [x] Entire relevant repository inspected; generated bytecode treated as non-source
- [x] Purpose, entry points, frontend, backend, and data flow documented
- [x] All five routes verified from decorators
- [x] File persistence documented; no database invented
- [x] Authentication/authorization absence verified
- [x] External services and configuration verified
- [x] Environment-variable usage searched and documented safely
- [x] Security, quality, bugs, dead/suspicious code, dependencies, tests, setup, and deployment reviewed
- [x] Existing README state reviewed and README created
- [x] Important claims checked against source, notebook cells/outputs, artifacts, ZIP, and existing PDF
- [x] No application behavior changed and no secrets reproduced beyond identifying the hardcoded-secret defect
