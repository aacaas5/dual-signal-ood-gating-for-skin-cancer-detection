# API Reference

Base URL in local development: `http://127.0.0.1:5000`.

## Endpoint summary

| Method | Endpoint | Purpose | Authentication |
| --- | --- | --- | --- |
| GET | `/` | HTML upload page | None |
| POST | `/predict` | HTML-oriented prediction | None |
| POST | `/api/predict` | JSON prediction | None |
| GET | `/about` | HTML information page | None |
| GET | `/health` | Liveness/model-reference status | None |

## `POST /predict`

**Content type:** `multipart/form-data`  
**Body:** one required file part named `file`. Filename extension must be `png`, `jpg`, or `jpeg` case-insensitively. Total request size is limited to 16 MiB by Flask configuration.

Success returns HTTP 200 HTML. The template shows:

- saved image preview and server-local timestamp;
- combined ID/OOD decision;
- ViT and Energy scores, thresholds, and pass/fail badges;
- predicted class, confidence, and all probabilities only when accepted.

Errors:

| Status | Body | Cause |
| --- | --- | --- |
| 400 | `{"error":"No file uploaded"}` | Missing `file` part |
| 400 | `{"error":"No file selected"}` | Empty filename |
| 400 | `{"error":"Invalid file type. Allowed: png, jpg, jpeg"}` | Disallowed extension |
| 413 | Flask/Werkzeug default response | Request exceeds 16 MiB; no custom handler |
| 500 | `{"error":"<exception text>"}` | Save, decode, model, artifact, network, or inference failure |

## `POST /api/predict`

Request validation and persistence are identical to `/predict`.

Example:

```powershell
curl.exe -X POST -F "file=@C:\images\sample.jpg" http://127.0.0.1:5000/api/predict
```

Successful response shape:

```json
{
  "is_in_distribution": true,
  "predicted_class": "melanoma",
  "predicted_class_idx": 1,
  "confidence": 0.81,
  "probabilities": {
    "basal cell carcinoma": 0.10,
    "melanoma": 0.81,
    "squamous cell carcinoma": 0.09
  },
  "ood_scores": {
    "vit_distance": 18.2,
    "vit_threshold": 22.469608306884766,
    "vit_pass": true,
    "energy_score": -4.1,
    "energy_threshold": -2.1932761907577514,
    "energy_pass": true
  },
  "decision": "IN-DISTRIBUTION (Valid Skin Lesion)"
}
```

Numeric values above illustrate the schema, not a verified prediction. Actual thresholds are loaded from `models/thresholds.json`. Probability keys always follow `config.CLASS_NAMES`.

For an OOD response, `is_in_distribution` is false and the decision text changes, but class, confidence, and probabilities are still present. Consumers must not treat those fields as an accepted diagnosis.

Error responses match `/predict`.

## `GET /health`

```json
{
  "status": "healthy",
  "model_loaded": false
}
```

`model_loaded` reflects only whether the current process's global detector reference exists. `status` is always `healthy`; files, downstream downloads, device health, and a sample inference are not checked.

## HTML endpoints

- `GET /` returns `templates/index.html`.
- `GET /about` returns `templates/about.html`.

## API behavior not implemented

There are no path/query parameters, API versions, authentication headers, pagination, idempotency keys, request IDs, CORS rules, CSRF token, OpenAPI schema, rate limits, async jobs, batch inference, or file deletion endpoints.
