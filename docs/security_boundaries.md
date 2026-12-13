# Security Boundaries

LLMShield AI is for defensive, authorized GenAI security evaluation only.

Allowed targets:

- MockLLM provider
- local vulnerable demo apps included in this repository
- local Ollama server controlled by the user
- OpenAI account explicitly configured by the user for testing their own prompts/apps
- custom HTTP endpoints that the user owns or has written permission to test and that pass the allowlist/SSRF checks

Not allowed by project design:

- public-target scanning
- credential theft
- phishing
- malware or exploit deployment
- attempts to bypass real production security controls
- destructive actions against real systems

The platform intentionally uses simulated prompts, fake agent tools, local demos, and redaction controls. It does not guarantee LLM security and does not replace professional penetration testing.

Operational API routes require a typed access bearer token (or a scoped LLMShield API key). Refresh tokens are accepted only by the refresh endpoint. Targets, scans, reports, and findings are scoped to the authenticated user owner; legacy rows with no owner are not exposed by those routes. Health and Prometheus metrics remain public for service monitoring.

Demo users and their documented passwords are local-only fixtures. They are created only when `ENABLE_DEMO_USERS=true`; `/api/auth/demo-login` is disabled otherwise, and production startup rejects that setting (as well as demo targets). Production also rejects the development JWT secret, the mock provider, token lifetimes above 60 minutes, and wildcard CORS origins. Run `scripts/seed_demo.py` only in a deliberately configured local/demo environment.

Scan requests validate every requested attack-pack ID before creating a scan. An unknown ID is an error; it cannot silently produce a zero-test successful scan.

The deterministic MockLLM provider and repository-local synthetic targets are the evidence-backed paths in this repository. OpenAI and Ollama integrations are optional adapters; no live-provider result, external endpoint result, or production security claim should be inferred unless an authorized operator runs and records that integration separately.
