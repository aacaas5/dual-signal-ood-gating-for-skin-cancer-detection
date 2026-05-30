# Features

## Research pipeline

### Dataset discovery and analysis

- **Purpose:** enumerate three ID classes and 19 OOD categories and inspect distribution/image characteristics.
- **Users:** researcher.
- **Start:** notebook cells 0-10.
- **Inputs:** `new_dataset.zip` and `image.zip` from fixed Google Drive paths.
- **Outputs:** in-memory paths/labels/features and embedded/saved figures.
- **Validation/errors:** folder existence is partially checked for ID classes; OOD `train` iteration assumes the path exists. Image exceptions are generally not handled in early EDA.

### Preprocessing and augmentation experiments

Cell 7 defines hair removal, shades-of-gray-style color constancy, and contrast enhancement. Cell 8 defines the actual training and test transforms. The advanced preprocessing function is only demonstrated and is not called by the dataset or Flask app.

### Classification training

- **Entry:** cells 11-17.
- **Data:** stratified 80/20 split with class counts 2,432/608.
- **Model:** ImageNet ResNet50; frozen backbone; dropout plus 3-output linear head.
- **Optimization:** weighted cross entropy with equal weights, SGD, OneCycleLR, 20 epochs, CUDA AMP.
- **Result:** final stored validation accuracy 72.70%; best observed during training 77.96% at epoch 9.
- **Limitations:** no global seeds, checkpointing, independent test set, or executable artifact-export cell.

### Energy/ReAct evaluation

- **Entry:** cells 20-27.
- **Flow:** extract ResNet features -> 90th-percentile activation clip -> FC logits -> negative log-sum-exp -> 95th-percentile energy threshold -> test up to 200 images/category.
- **Outputs:** rejection tables, ROC/PR metrics, figures.
- **Recorded result:** Energy + ReAct AUROC 61.47%, FPR95 82.40%, average rejection 4.16%.

### ViT combined gate evaluation

- **Entry:** cells 28-34.
- **Flow:** load ViT -> compute ID center -> 90th-percentile distance threshold -> require ViT pass and Energy pass.
- **Recorded result:** 91.21% OOD-category rejection; score-based AUROC 38.68%.
- **Caveat:** cell 32's negative-energy normalization is directionally invalid, and calibration uses validation images.

## Web features

### Upload page

- **Purpose/users:** let a demonstration user choose or drag an image.
- **Frontend:** `templates/index.html`, `static/css/style.css`.
- **Backend:** `GET /` -> `index()`.
- **Validation:** file input `accept` and JavaScript `image.*` check; no client size check.
- **Result:** form posts to `/predict` and displays a spinner.

### HTML prediction

- **Start:** `POST /predict`.
- **Authentication/authorization:** none.
- **Validation:** field present, nonempty filename, allowed extension, Flask 16 MiB request limit.
- **Services:** `get_detector()` and detector `predict()`.
- **Persistence:** saves under `static/uploads`; no deletion.
- **Response:** result page with preview, decision, gate scores, and classification only if accepted.
- **Errors:** JSON 400 for validation; JSON 500 with raw exception for inference/storage failure.

### JSON prediction

- **Start:** `POST /api/predict`.
- **Flow:** same as HTML route.
- **Response:** Boolean decision; class/index/confidence/probabilities; ViT/Energy score/threshold/pass; textual decision.
- **Important behavior:** classification fields remain populated on OOD rejection.

### About page

Static Jinja page describing classes, architecture, and gate methods. Some wording ("robust OOD detection") is stronger than the notebook's recorded AUROC/FPR95 evidence supports.

### Health endpoint

Returns process liveness and whether the global detector reference is non-`None`. It is not a model readiness/inference check.

## End-to-end feature matrix

| Feature | UI | Route | Core function | Files/data | External dependency |
| --- | --- | --- | --- | --- | --- |
| Upload | Index form/JS | `/predict`, `/api/predict` | `allowed_file` | `static/uploads` | None |
| Classification | Result conditional block/API JSON | prediction routes | detector `predict` | ResNet `.pth` | PyTorch |
| Energy/ReAct gate | Result score card/API JSON | prediction routes | `compute_energy_with_react` | thresholds JSON | PyTorch/NumPy |
| ViT gate | Result score card/API JSON | prediction routes | `extract_vit_embedding` | center `.npy` | Hugging Face Hub/cache |
| About | About page | `/about` | `about` | template | CDNs |
| Health | None | `/health` | `health` | process global | None |
