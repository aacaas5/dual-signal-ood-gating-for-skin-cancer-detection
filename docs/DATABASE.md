# Data and Persistence

## Database status

No database technology or ORM is present. There are no tables, collections, models, migrations, keys, relations, indexes, constraints, transactions, timestamps, soft deletes, or seed scripts.

## Filesystem persistence

| Data | Path | Format | Writer | Reader | Lifecycle |
| --- | --- | --- | --- | --- | --- |
| ResNet state | `flask_app/flask_app/models/resnet50_skin_cancer.pth` | PyTorch state dictionary | export helpers | detector | Checked in; no version metadata |
| ViT center | `.../models/vit_center.npy` | NumPy float32 `(768,)` | export helpers | detector | Checked in |
| Thresholds | `.../models/thresholds.json` | JSON floats | export helpers | detector | Checked in |
| Uploads | `.../static/uploads/<uuid>_<safe-name>` | User image bytes | both prediction routes | Pillow and Flask static server | Indefinite; no cleanup |
| Notebook results | Embedded in `.ipynb` | JSON outputs/images | Jupyter | Jupyter/auditor | Historical, not runtime |

## Relationship overview

```mermaid
flowchart LR
    Request --> UploadFile
    UploadFile --> Prediction
    ResNetArtifact --> Prediction
    ViTCenter --> Prediction
    Thresholds --> Prediction
```

No durable prediction record links an upload to a result. A result timestamp exists only in rendered HTML and is not stored.

## Integrity observations

- Model artifacts have expected structural shapes and finite values.
- Artifact provenance, dataset version, training commit, package versions, metrics, and hashes are not stored in a manifest.
- Export writes are not atomic and may overwrite working artifacts.
- Runtime does not validate threshold types/ranges or center shape before accepting traffic.
- Uploads are not encrypted, access-controlled, deduplicated, expired, or quarantined.
