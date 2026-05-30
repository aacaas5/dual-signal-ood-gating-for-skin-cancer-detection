# Code Quality Review

## Overall assessment

The repository is understandable as a small academic prototype, but the notebook and deployment app duplicate key logic and lack reproducibility/testing boundaries. `SkinCancerOODDetector` is a reasonable focal abstraction, while route duplication, static configuration, fail-open defaults, and notebook global state make behavioral drift likely.

## Dependency analysis

### Flask runtime manifest

| Category | Dependency | Verified purpose | Observation |
| --- | --- | --- | --- |
| Framework | Flask | routes, templates, JSON, request handling | Used |
| Upload/security utility | Werkzeug | `secure_filename` | Used directly and transitively by Flask |
| Deep learning | torch | models/tensors/inference/artifact I/O | Used |
| Vision | torchvision | ResNet50 and transforms | Used |
| Transformer | transformers | ViT processor/model | Used |
| Imaging | Pillow | decode/RGB conversion | Used |
| Numerical | NumPy | center, clipping, distance | Used |

No apparently unused manifest dependency was found. Directly declaring Werkzeug is defensible because it is imported directly. Risks are unbounded upper versions, no lock/hashes, no Python version, no CPU/GPU profile, and no production WSGI dependency. The audit interpreter satisfies several lower bounds but lacks Transformers, demonstrating that the repository does not itself provision an environment.

### Notebook-only dependencies

The notebook additionally imports pandas, Matplotlib, Seaborn, tqdm, OpenCV, scikit-learn, and SciPy, none of which is recorded in a research manifest. Google Colab supplies many implicitly. This prevents deterministic local recreation.

### Deprecated API

Notebook cell 14 imports `GradScaler` and `autocast` from `torch.cuda.amp`. Current PyTorch documentation marks those CUDA-specific entry points deprecated in favor of `torch.amp`: <https://docs.pytorch.org/docs/stable/amp.html>.

## Confirmed bugs/correctness issues

### 1. Runtime is not gate-before-classify

- **Area:** `model_utils.py:137-158`.
- **Problem:** classification completes before OOD decision.
- **Consequence:** compute is not saved on rejection and API consumers receive unsafe forced labels.
- **Fix:** split gate/classifier operations and return a rejected variant without label fields.

### 2. Feature-extractor BatchNorm buffers drift from classifier/calibration

- **Area:** `model_utils.py:55-65` versus notebook cell 20.
- **Problem:** runtime copies only named parameters from the loaded classifier into a fresh ImageNet ResNet. BatchNorm `running_mean`, `running_var`, and `num_batches_tracked` are buffers, not named parameters. Notebook training calls `resnet.train()`, so even a frozen backbone can update those buffers; notebook feature extraction then loads all non-FC state including buffers.
- **Consequence:** deployed Energy features/scores may differ from the features used to derive `react_threshold` and `energy_threshold`.
- **Fix:** reuse a single backbone or load a filtered complete `state_dict`, then regression-test scores.

### 3. Combined score reverses negative Energy direction

- **Area:** notebook cell 32.
- **Problem:** `energy / energy_threshold_react` divides two negative values. As energy rises toward zero (more OOD under the gate rule), the ratio decreases. Taking `max` with distance therefore does not produce a coherent anomaly score.
- **Consequence:** reported combined AUROC/AUPR/FPR95 do not validly characterize the Boolean combined gate.
- **Fix:** transform each signal to a directionally consistent calibrated score (for example margin relative to threshold or empirical CDF) using training-only calibration, then validate the composite.

### 4. Calibration leakage

- **Area:** notebook cells 20-21 and 29 after split in cell 11.
- **Problem:** feature thresholds and ViT center/threshold use `all_paths`, which includes validation images.
- **Consequence:** operating thresholds are not evaluated on an independent ID set.
- **Fix:** fit center/clipping/thresholds only on training/calibration data and reserve untouched ID/OOD test data.

### 5. Best model is not restored

- **Area:** cells 15-17.
- **Problem:** best validation accuracy is epoch 9 (77.96%), but training continues and final epoch is evaluated (72.70%) with no checkpoint.
- **Consequence:** deployed/exported model can be worse than the best observed state; validation is also used for model selection and final reporting.
- **Fix:** checkpoint by prespecified metric and evaluate once on an independent test split.

### 6. Imbalance branch is incomplete

- **Area:** notebook cell 12.
- **Problem:** if imbalance exceeds 10%, the `else` branch does not assign `balanced_paths` or `balanced_labels`.
- **Consequence:** cell 13 raises `NameError` for changed data.
- **Fix:** implement resampling or explicitly fall back to original training lists.

### 7. Inconsistent exception policy biases benchmarks

- **Area:** cells 23, 25, 29, 31, 32.
- **Problem:** failures may return `None`, be skipped, become zero embeddings, count as accepted in denominators, or count as rejected depending on method.
- **Consequence:** methods are not evaluated on identical samples/policies and metrics can be biased.
- **Fix:** build one validated evaluation manifest, record every failure, and apply one declared policy.

### 8. Health status is unconditional

- **Area:** `app.py:118-121`.
- **Problem:** status always says healthy and only reports whether an object exists.
- **Consequence:** orchestrators/operators may route traffic to an unusable process.
- **Fix:** separate liveness and readiness and validate dependencies/artifacts/warmup.

## Suspected risks requiring runtime tests

- Multi-threaded first requests may duplicate detector construction due to unsynchronized global lazy loading.
- Large-dimension or decompression-bomb images may cause high memory/CPU before model inference despite the byte-size limit.
- Multiple WSGI workers may exceed memory/VRAM because each owns all models.
- Relative export directory in `save_models.py` may write outside the actual nested app depending on current working directory.

## Dead, unused, duplicate, or suspicious code/artifacts

| Evidence | Assessment |
| --- | --- |
| `redirect` import in `app.py:4` | Unused import |
| `REACT_PERCENTILE` in `config.py:29` | Runtime unused; JSON value is authoritative |
| `save_model_artifacts` and `save_for_flask_deployment` | Duplicate export implementations |
| Notebook `advanced_preprocess` | Demonstrated but unused for training/inference |
| Notebook handcrafted features/PCA/t-SNE | Exploratory only, not classifier inputs |
| Notebook `mean_feat`/`std_feat` | Computed but unused |
| Warnings globally suppressed | Can hide deprecations/data/runtime problems |
| Broad/bare exception blocks | Hide sample failures and undermine metrics |
| `__pycache__` files in app and ZIP | Generated artifacts should not be source |
| 31 uploads in static tree | Runtime/user data mixed with source |
| `21-30-26.mp4` | No code/documentation reference; purpose unverified |
| `flask_app.zip` | Duplicate package; overlapping content verified identical |

No deletion was performed.

## Testing analysis

No automated tests, framework config, fixtures, mocks, or coverage data exist. The thesis PDF lists test cases/results, but executable evidence is absent from the repository.

Highest-value test plan:

1. unit-test gate boundaries, score direction, output schema, full state loading, and artifact validation;
2. Flask client tests for every route, file error, 413, corrupt/spoofed image, and OOD response;
3. concurrency test detector initialization;
4. golden-image regression tests recording model/artifact hashes and expected tolerance ranges;
5. research tests for leakage-free splits, equal sample manifests, error accounting, and metric formulas;
6. privacy tests asserting uploads are deleted/private and errors contain no internals.

## Architecture and maintainability

### Strengths

- Small, navigable runtime codebase.
- Model responsibilities are mostly localized in one class.
- UI and JSON endpoints share the detector result schema.
- Class mapping, thresholds, and artifact paths are centralized.
- File naming uses sanitization plus UUID collision resistance.

### Must fix

- Correct gate ordering, metric math, leakage, BatchNorm state consistency, fail-open artifacts, public uploads, and debug deployment.
- Add a test baseline before changing model behavior.

### Should fix

- Replace notebook globals with modules/configured experiments.
- Use an application factory, typed config/result models, centralized upload/error handling, and structured logging.
- Pin separate runtime/research dependencies and model revision.
- Version complete model bundles with provenance and integrity metadata.
- Deduplicate artifact export and route upload logic.

### Nice to have

- Add type hints/docstrings with shapes and units.
- Add pre-commit formatting/linting and notebook output-cleaning policy.
- Improve accessibility and self-host UI dependencies.
- Add experiment tracking, model/data cards, and an operator runbook.

## Performance and scalability

Inference is synchronous and runs a classifier ResNet, feature ResNet, and base ViT per image. Classification and gating duplicate backbone work, while rejected images still pay classification cost. Each process owns all models. There is no batching, caching, queue, timeout, backpressure, or GPU scheduling. The safest initial optimization is architectural: gate first, reuse feature computation where scientifically valid, pre-warm once, and bound concurrency based on measured memory/latency.
