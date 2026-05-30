# Architecture

## System context

The system is a single-process Flask research application backed by local model files and a training/evaluation notebook. It has no database or separate frontend service.

```mermaid
flowchart TB
    Researcher --> Notebook[Gate_Updated notebook]
    Dataset[Drive ZIP datasets] --> Notebook
    Notebook --> Artifacts[ResNet state / ViT center / thresholds]
    Visitor --> Browser[Jinja browser UI]
    Client --> API[JSON API]
    Browser --> Flask
    API --> Flask
    Artifacts --> Detector
    HF[Hugging Face Hub] --> Detector
    Flask --> Detector[SkinCancerOODDetector]
    Flask --> Uploads[Public local uploads]
```

## Component map

| Component | Responsibility | Interfaces |
| --- | --- | --- |
| Notebook | Data discovery, EDA, ResNet training, calibration, OOD evaluation | Drive files in; notebook outputs/artifacts conceptually out |
| `app.py` | Flask setup, routes, upload validation/storage, response choice | HTTP in; detector calls; HTML/JSON out |
| `model_utils.py` | Model lifecycle, preprocessing, classification, scoring, gate | Image path in; result dictionary out |
| `config.py` | Static paths, class list, image normalization, server flags | Imported constants |
| Templates/static | Upload/result/about presentation and browser interaction | Server-rendered HTML/CDN assets |
| Models directory | Runtime state | `.pth`, `.npy`, `.json` |

## Runtime request flow

```mermaid
sequenceDiagram
    Client->>Flask: POST multipart file
    Flask->>Flask: Validate field/name/extension/16 MiB limit
    Flask->>Filesystem: Save UUID-prefixed file
    Flask->>Detector: predict(filepath)
    Detector->>ResNet: Class logits/probabilities
    Detector->>ResNet: 2048-D features
    Detector->>Detector: ReAct clip and Energy score
    Detector->>ViT: 768-D CLS embedding
    Detector->>Detector: Distance and AND decision
    Detector-->>Flask: Result dictionary
    Flask-->>Client: HTML or JSON
```

Important: this is classify-then-gate in the actual implementation. A true gate-before-classify design would run suitability checks first and call the classifier only after acceptance.

## Model lifecycle

`get_detector()` uses a module-global `detector`. Direct script execution preloads before serving; WSGI import leaves loading to the first prediction. There is no synchronization, warmup request, unload path, model version registry, or readiness probe. The detector builds two ResNet50 objects plus a ViT model.

## Data architecture

- Immutable-ish artifacts: model state, center, thresholds.
- Mutable uploads: stored under Flask's public static tree, with no cleanup.
- In-memory state: one detector reference per Python worker/process.
- External caches: standard Hugging Face and PyTorch caches.
- No relational/NoSQL database, cache server, or message broker.

## Deployment architecture present in code

```text
python app.py
  -> preload detector
  -> Flask development server
  -> 0.0.0.0:5000, debug enabled
```

No production architecture is implemented. See `DEPLOYMENT.md` for a proposed target clearly separated from repository facts.

## Major coupling

- Routes import the configuration module and detector class directly.
- The detector expects module-like configuration attributes rather than a typed settings object.
- Model loading, feature extraction, gating, and response construction share one class.
- UI templates depend directly on detector dictionary keys.
- Training and deployment duplicate model/scoring logic, creating drift; BatchNorm buffer loading has already diverged.
