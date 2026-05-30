# Environment Variables

## Variables actually referenced

None. Searches across Python, templates, and configuration found no `os.environ`, `os.getenv`, dotenv, or equivalent project usage.

The application currently takes settings from `flask_app/flask_app/config.py`:

| Setting | Current source | Runtime effect |
| --- | --- | --- |
| Model paths | Derived from `__file__` | Loads local `.pth`, `.npy`, and `.json` |
| Upload folder | Derived static path | Public saved uploads |
| Allowed extensions | Python set | Filename-extension allow-list |
| Maximum content length | Python integer | 16 MiB Flask request limit |
| Class names/count | Python constants | Output mapping/head size |
| Image normalization | Python constants | ResNet transform |
| Flask secret | Hardcoded string | Assigned to Flask; no current session use |
| Debug | Hardcoded `True` | Enables debug/development behavior |

An `.env.example` was not generated because the code would ignore it, and documenting unsupported variables as operational would be misleading.

## Recommended future variables (not implemented)

If configuration is refactored, consider `APP_SECRET_KEY`, `APP_DEBUG`, `APP_HOST`, `APP_PORT`, `MODEL_DIR`, `UPLOAD_DIR`, `MAX_CONTENT_LENGTH`, `HF_HOME`, and a model revision/cache/offline setting. Validate them centrally and never commit values. `HF_TOKEN` may be recognized by Hugging Face libraries, but project code neither references nor requires it; notebook output only notes it as optional for Hub limits.
