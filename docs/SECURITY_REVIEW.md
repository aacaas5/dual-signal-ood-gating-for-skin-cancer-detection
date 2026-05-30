# Security Review

## Scope and posture

Review covered the Flask routes/configuration, templates/JavaScript/CSS, model loaders, export scripts, notebook, requirements, artifacts, uploaded files, package ZIP, and infrastructure absence. This is a static/code-and-artifact review, not a penetration test. No secrets are reproduced here.

## Findings

### Critical - Flask debugger exposed on all interfaces

- **Location:** `config.py:33`; `app.py:134`.
- **Problem:** `DEBUG=True` is passed to a development server bound to `0.0.0.0`.
- **Risk:** network users may reach a debugger capable of arbitrary code execution following an exception; the server is also unsuitable for stable production service.
- **Fix:** default debug off, bind localhost for development, use environment-specific config and a production WSGI server/reverse proxy. Flask's official warning: <https://flask.palletsprojects.com/en/stable/server/>.

### High - Public, indefinite storage of uploaded medical images

- **Location:** `config.py:15`; `app.py:61-65`, `96-100`; `static/uploads/`.
- **Problem:** uploads are saved under the public static tree, retained after success/error, and included in the repository/ZIP.
- **Risk:** privacy breach, unintended redistribution, disk exhaustion, and sensitive-data lifecycle violations.
- **Fix:** private temporary storage outside static, decode/infer, delete in `finally`, authenticate previews if required, establish consent/retention and purge existing data through an approved process.

### High - Missing model artifacts fail open

- **Location:** `model_utils.py:44-50`, `78-85`, `89-101`.
- **Problem:** missing classifier weights use random initialization; missing center uses zeros; missing thresholds use generic defaults.
- **Risk:** the service can appear healthy and emit meaningless medical classifications/gate decisions.
- **Fix:** validate all artifacts, shapes, values, class mapping, versions, and hashes at startup; fail readiness/serve no predictions on any mismatch.

### High - Rejected inputs still receive computed cancer labels

- **Location:** `model_utils.py:137-178`; API serialization at `app.py:102-106`.
- **Problem:** classifier runs before gate and the JSON response always includes classification.
- **Risk:** downstream clients can consume a forced label for an invalid input, contradicting the safety objective.
- **Fix:** execute suitability gate first and use a tagged response schema where rejected results contain no classification.

### Medium - Extension-only file validation

- **Location:** `app.py:34-37`, both upload routes.
- **Problem:** trusted signal is the filename suffix; bytes are saved before Pillow decode.
- **Risk:** arbitrary bytes can be persisted, image parser abuse/decompression bombs can consume resources, and corrupt files create leaked errors.
- **Fix:** stream to private quarantine/temp, validate signature and decoded format, constrain dimensions/pixels, normalize/re-encode if appropriate, and delete failures.

### Medium - No rate, concurrency, timeout, or storage controls

- **Location:** public prediction routes; no middleware/proxy config.
- **Problem:** each request can trigger expensive model work and permanent storage.
- **Risk:** CPU/GPU/RAM/disk denial of service.
- **Fix:** authentication or quotas, reverse-proxy/app rate limiting, request/inference timeouts, bounded worker concurrency, upload quotas, cleanup, and monitoring.

### Medium - Raw exception disclosure

- **Location:** `app.py:77-78`, `108-109`.
- **Problem:** `str(e)` is returned to anonymous clients.
- **Risk:** internal paths, dependency/model details, and operational state leak.
- **Fix:** return stable generic error codes and request IDs; record sanitized structured logs server-side.

### Medium - Unsynchronized lazy initialization

- **Location:** `app.py:24-32`.
- **Problem:** no lock protects first detector creation.
- **Risk:** simultaneous first requests may construct duplicate large models/downloads and exhaust resources.
- **Fix:** initialize during controlled worker startup or use a lock plus readiness state.

### Medium - Unpinned dependency supply chain and remote model revision

- **Location:** `requirements.txt`; `model_utils.py:56`, `74-75`.
- **Problem:** only minimum package versions are declared; remote model revision is not pinned; no hashes/lock/SBOM/scanning.
- **Risk:** builds drift and future upstream changes may alter behavior or introduce incompatibility.
- **Fix:** test and lock exact packages/hashes, pin model revision, prefetch into a verified image/cache, generate SBOM and run vulnerability/license scans.

### Medium - CDN trust without SRI/CSP

- **Location:** all templates.
- **Problem:** third-party CSS/JS is loaded without integrity attributes and no Content-Security-Policy is configured.
- **Risk:** CDN/supply-chain compromise can execute in users' browsers; availability also depends on third parties.
- **Fix:** self-host or add SRI/crossorigin, strict CSP, Referrer-Policy, and other security headers.

### Low - Hardcoded Flask secret

- **Location:** `config.py:32`.
- **Problem:** static predictable secret is checked in.
- **Risk:** no current exploit path is visible because sessions are unused, but future signed state would be forgeable.
- **Fix:** load a strong deployment-specific secret externally and rotate it.

### Low - Unsafe artifact deserialization assumption

- **Location:** `model_utils.py:46`.
- **Problem:** `torch.load` historically uses pickle semantics; current call does not explicitly state `weights_only=True`.
- **Risk:** a replaced/untrusted model artifact could execute code depending on PyTorch version/behavior.
- **Fix:** treat artifacts as trusted signed inputs, specify safe weight-only loading where supported, and verify hash before load.

### Informational - No auth/authorization

All routes are public. This is not automatically a defect for a local demo, but it magnifies abuse/privacy risk if exposed.

## Checked categories with no applicable evidence

- SQL injection/database access: no database/query code.
- SSRF: no user-controlled outbound URL fetch.
- Command injection: no runtime subprocess/shell execution in the Flask app.
- Password/JWT/OAuth weaknesses: those systems do not exist.
- CORS misconfiguration: no CORS extension/header configuration; browsers use same-origin defaults.
- Direct template XSS: Jinja expressions are autoescaped; no `|safe` usage was found.

## Priority order

1. Contain debugger/network exposure.
2. Stop public/indefinite upload storage and purge under an approved privacy process.
3. Fail closed on artifacts/readiness and correct gate/API semantics.
4. Add resource-abuse controls and safe error handling.
5. Lock supply chain/model revision and add browser security headers.
