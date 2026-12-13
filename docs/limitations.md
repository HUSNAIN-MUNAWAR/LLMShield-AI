# Limitations

- Does not guarantee security.
- Does not fully prevent prompt injection.
- Does not replace professional penetration testing.
- Does not scan third-party systems without authorization.
- OpenAI and Ollama adapters are scaffolds; MockLLM is the default functional provider.
- Checked-in tests and runtime evidence use only the deterministic local MockLLM and synthetic repository targets. They do not constitute live OpenAI/Ollama or external-target evidence; those paths remain unverified until an authorized operator supplies the provider and records a separate run.
- Frontend controls are wired conceptually through API client functions, but some pages use seeded/demo preview data for screenshot readiness.
- Demo users/passwords and demo-target seeding are disabled in production configuration; local fixtures must never be reused as deployed credentials.
