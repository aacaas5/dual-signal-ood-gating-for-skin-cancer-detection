# Deployment and Infrastructure

## What is implemented

```text
source + checked-in model artifacts
  -> install lower-bounded requirements
  -> python app.py
  -> preload models
  -> Flask development server on 0.0.0.0:5000 with debug enabled
```

There is no Docker, Docker Compose, Kubernetes, Terraform, Serverless, Vercel, Netlify, Railway, Render, AWS/Azure/GCP manifest, GitHub Actions workflow, CI/CD pipeline, WSGI server, reverse proxy, or production monitoring configuration.

## Current runtime dependencies

- local ResNet weights, ViT center, and threshold JSON;
- Hugging Face Transformers plus network/cache access for `google/vit-base-patch16-224`;
- torchvision network/cache access for ImageNet ResNet weights;
- writable `static/uploads` directory;
- sufficient RAM/VRAM for two ResNet50 instances and a base ViT.

## Why the current launcher is not production-safe

`config.DEBUG=True` and `app.run(host='0.0.0.0', ...)` expose Flask's development server/debugger. Flask's official documentation explicitly says not to use the development server in production: <https://flask.palletsprojects.com/en/stable/deploying/>.

## Proposed target architecture (not present in repository)

```mermaid
flowchart LR
    Client --> TLS[Reverse proxy / TLS / body and rate limits]
    TLS --> WSGI[Bounded production WSGI workers]
    WSGI --> App[Flask application factory]
    App --> Models[Read-only versioned model volume]
    App --> Temp[Private ephemeral upload storage]
    App --> Logs[Structured logs/metrics]
    Probe[Readiness probe] --> App
```

Recommended sequence:

1. move debug, secret, host, model/cache/upload paths, and limits to validated environment configuration;
2. fail startup on missing/corrupt artifacts and warm models before readiness;
3. store inputs outside the static root and delete them after inference;
4. add a production WSGI server appropriate to the target OS, with bounded workers/threads and timeouts;
5. place it behind TLS, request-size/rate/concurrency controls, and access logging;
6. pin dependencies and verify artifact hashes in CI/startup;
7. add tests and security scanning before image build/deploy;
8. monitor latency, rejection rates, class distributions, failures, memory, and disk without logging images or sensitive details.

## Scaling considerations

- Each worker gets its own large model set; worker multiplication can exhaust RAM/VRAM.
- First-request lazy loading can race within a threaded process and causes high tail latency.
- GPU serving usually needs a controlled worker/model process rather than arbitrary WSGI replication.
- Synchronous multipart inference ties up a request worker for the full decode/model duration.
- Local uploads do not work well across replicas and currently grow without bound.

## Rollback and model versioning

No model registry or release manifest exists. A safe release should bind code, dependency lock, class mapping, preprocessing version, model hash, center hash, threshold file, calibration dataset manifest, metrics, and approval status into one immutable version. Roll back the complete bundle, not individual files.
