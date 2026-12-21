# Changelog

All notable changes to **Gravity2seek** are documented in this file.

## [1.2.0] - 2026-12-21

### Added
- **Strict `> 9/10` quality gate (`g2s_review_retry`)**: grades each worker out of 10; accepts immediately when `score > 9.0`, or auto-retries via `g2s_followup` with actionable feedback when `score <= 9.0` (capped at `max_attempts=3` by default, max `5`).
- Updated `/g2s` skill to enforce grading, automatic retry loops, and final `/10` scores in user reports.

## [1.1.2] - 2026-12-21

### Added
- **Default auto wake-up watchdog** (`_run_cli_with_watchdog`): nudges the OpenCode background service after `90s` of silence (`OPENCODE_WAKE_AFTER_SECONDS`), waits `30s` grace, then cleanly stops stalled runs and advances to the next Flash fallback model.
- Added automatic wake-up nudge rule (`g2s_status` + `g2s_followup`) to the `/g2s` skill.

### Changed
- **`high` is now the default `thinking_strength`** across `g2s_delegate`, `g2s_spawn`, `g2s_followup`, `/g2s` skill, README, and hero simulator.
- **`low` and `none` are disabled** (rejected with an explicit error).

## [1.1.1] - 2026-12-20

### Fixed
- **Flash-only automatic model fallback chain** (`gravity2seek_server.py`):
  - Tries the most recent Flash model first, then dynamically falls back through:
    1. `opencode-go` DeepSeek Flash
    2. `openkodo` DeepSeek Flash (skipped automatically if not installed)
    3. `opencode/deepseek-v4.1-flash-free`
  - Detects both non-zero exit codes, JSONL `error` events, and empty responses as failures before retrying the next model.
  - Added `model_used`, `fallback_from`, and `model_fallback_chain` fields in reports / `g2s_status`.
- Added optional `OPENCODE_MODEL_CHAIN` environment variable for custom comma-separated fallback ordering.

### Changed
- **Hero page (`docs/` & `site/`)**:
  - Replaced hero banner with a badass anime space whale battle illustration in Antigravity/Gemini colors.
  - Added animated floating space whales (wagging tail, fluttering fin, blinking eye, rising zero-G bubbles), twinkling dual-layer starfield, orbital rings, and kinetic banner energy effects.
  - Applied `unslop-ui` pass: tighter radii (`4px–8px`), removed eyebrows, status dots, pill badges, numbered tabs, decorative icons, and excess copy.

## [1.1.0] - 2026-12-20

### Added
- Initial public release of **Gravity2seek** MCP server (`stdio`) + **`/g2s`** skill.
- `g2s_spawn` supporting **1 to 10 parallel OpenCode/DeepSeek workers** with per-worker `thinking_strength` (`default`, `none`, `low`, `medium`, `high`, `max`).
- `g2s_status`, `g2s_delegate`, `g2s_followup`, `g2s_sessions`, `g2s_inspect_session`.
- Compact token-saving mode (`compact=True`) and plain-language summaries via `/g2s`.
- Bilingual (`EN` / `FR`) README and animated React hero page deployed to GitHub Pages.
