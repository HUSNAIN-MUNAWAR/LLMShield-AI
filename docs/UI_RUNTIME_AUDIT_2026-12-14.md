# Bounded UI runtime audit — 2026-12-14

Scope: scan configuration/results/auth UI and the corresponding backend contracts in this repository only.

## Finding and fix

The `/scans` page contained an unhandled `Run MockLLM scan` button and a timer that advanced a seeded 64% progress value independently of the authenticated scan API. This could present fabricated progress as a live worker result. The page now mounts the existing `ScanRunner`, which calls the authenticated target, attack-pack, scan-create, and scan-run endpoints. The runner now disables duplicate submissions, reports load/run failures, validates that a target and at least one attack pack are selected, and distinguishes `completed`, `failed`, and non-terminal API statuses.

## Verification boundary

- Frontend browser inspection, Next.js build, and TypeScript typecheck were not claimed. The checkout contains a partial `frontend/node_modules` tree, but the required Next/TypeScript executables are unavailable; no packages were installed.
- Backend tests, Ruff, Python formatting, compilation, repository validation, and static source checks are the applicable verification gates for this bounded source change.
- No numeric UI score, live-deployment claim, or real-provider inference claim is made by this note.
