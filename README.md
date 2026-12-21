<div align="center">

<img src="./assets/logo.jpg" alt="Gravity2seek logo" width="112" style="border-radius: 24px;" />

# Gravity2seek

**Let Antigravity orchestrate 1 to 10 floating DeepSeek whales in OpenCode Desktop.**
**Laissez Antigravity orchestrer 1 à 10 baleines DeepSeek dans OpenCode Desktop.**

<p>
  <a href="https://t12lve.github.io/gravity2seek/"><strong>Live Hero Page (EN / FR)</strong></a> ·
  <a href="#english">English</a> ·
  <a href="#français">Français</a> ·
  <a href="https://github.com/t12lve/gravity2seek/releases">Releases</a>
</p>

<p>
  <img src="https://img.shields.io/badge/MCP-stdio%20server-4285F4?style=flat-square" alt="MCP stdio server" />
  <img src="https://img.shields.io/badge/Skill-%2Fg2s-8B5CF6?style=flat-square" alt="/g2s skill" />
  <img src="https://img.shields.io/badge/Workers-1--10%20parallel-22D3EE?style=flat-square" alt="1-10 parallel workers" />
  <img src="https://img.shields.io/badge/API%20Keys%20%2F%20OAuth-0-E879F9?style=flat-square" alt="Zero API keys or OAuth" />
  <img src="https://img.shields.io/badge/License-MIT-0EA5E9?style=flat-square" alt="MIT License" />
</p>

<img src="./assets/hero-banner.jpg" alt="Gravity2seek — epic anime space whales clashing in Antigravity & Gemini gradient" width="100%" />

</div>

---

## English

**Gravity2seek** is a lightweight, local `stdio` **MCP server** + **`/g2s` skill** that lets **Antigravity** (using whatever model and thinking level is active in your window) delegate work to **1 to 10 parallel OpenCode Desktop workers** (e.g. DeepSeek), inside the **exact same working directory**, while keeping Antigravity token usage ultra-lean.

### Why Gravity2seek?
- **Zero API keys, zero OAuth sharing** — Antigravity remains unmodified, OpenCode keeps its own authentication, and Gravity2seek never proxies models or reads tokens.
- **Both apps stay running** — Gravity2seek delegates strictly to your running OpenCode Desktop background service (never spawns `--standalone`).
- **1 to 10 parallel workers (`g2s_spawn`)** — dispatch up to 10 OpenCode/DeepSeek sessions in a single MCP call with per-worker `thinking_strength` (`high` by default, `medium`, `max`, `default` — never `low` or `none`).
- **Same workspace enforced** — every call requires and validates `working_directory` and passes it as `cwd` to OpenCode.
- **Token economy by design** — `compact=True` returns concise summaries (no raw thinking dumps) so Antigravity saves context for orchestration.
- **Live visibility** — sessions are prefixed `[G2S]` and stay visible in your OpenCode Desktop window.
- **Plain-language reporting** — the `/g2s` skill guides Antigravity to reply clearly and concisely without noisy JSON dumps.

### Quick Install
**Requirements:** Python 3.10+ (`pip install "mcp>=1.0.0"`), **Antigravity**, and **OpenCode Desktop** both running.

1. **Register the MCP server** in `~/.gemini/config/mcp_config.json`:
```json
{
  "mcpServers": {
    "gravity2seek": {
      "command": "python",
      "args": ["/path/to/gravity2seek/gravity2seek_server.py"]
    }
  }
}
```
Optional env vars inside `"env"`:
- `OPENCODE_CLI_PATH`: explicit path to `opencode-cli` if installed in a custom location.
- `OPENCODE_DEFAULT_MODEL`: fallback `provider/model` when overriding `thinking_strength` without `model.json`.

2. **Install the `/g2s` trigger skill**:
```bash
mkdir -p ~/.gemini/config/skills/g2s
cp skills/g2s/SKILL.md ~/.gemini/config/skills/g2s/SKILL.md
```

3. **Use `/g2s` in Antigravity**:
- `/g2s` — asks how many DeepSeek workers (`1–10`) and which `thinking_strength` to spawn.
- `/g2s 4 high — generate unit tests for the 4 modules`
- `/g2s 3 (1:max, 2-3:medium) — audit architecture then patch helpers`

### MCP Tools
| Tool | Description |
| --- | --- |
| `g2s_status` | Verifies OpenCode Desktop is running, version, local URL, and detected default model. |
| `g2s_spawn` | Launches **1 to 10 parallel workers** in `working_directory` with per-worker `thinking_strength` and compact reporting. |
| `g2s_delegate` | Sends a single task to OpenCode in the shared workspace. |
| `g2s_followup` | Continues an existing `session_id` for fixes or review iterations. |
| `g2s_review_retry` | Grades a worker `/10` and auto-retries with feedback whenever `score <= 9.0` (up to `max_attempts`). |
| `g2s_sessions` | Lists recent OpenCode sessions for the active workspace. |
| `g2s_inspect_session` | Reads the latest messages of a session for targeted review. |

---

## Français

**Gravity2seek** est un serveur **MCP local (`stdio`)** accompagné du **skill `/g2s`** permettant à **Antigravity** (avec le modèle et le niveau de réflexion actifs dans la fenêtre) de piloter **1 à 10 workers OpenCode Desktop en parallèle** (ex. DeepSeek), dans **le même dossier de travail**, tout en économisant un maximum de tokens côté Antigravity.

### Principes & avantages
- **Zéro clé API, zéro OAuth partagé** — Antigravity reste non modifié et OpenCode conserve sa propre authentification.
- **Les deux applications doivent être en route** — délégation exclusive au service local d'OpenCode Desktop déjà démarré (jamais de mode `--standalone`).
- **1 à 10 workers en parallèle (`g2s_spawn`)** — un seul appel MCP orchestre jusqu'à 10 sessions OpenCode/DeepSeek avec un `thinking_strength` par worker (`high` par défaut, `medium`, `max`, `default` — jamais `low` ni `none`).
- **Même dossier de travail garanti** — chaque appel exige et valide `working_directory`, transmis comme `cwd` à OpenCode.
- **Économie de tokens intégrée** — mode `compact=True` par défaut (pas de blocs de *thinking* renvoyés à Antigravity).
- **Visibilité en direct** — les sessions `[G2S] ...` apparaissent directement dans votre fenêtre OpenCode Desktop.
- **Comptes-rendus vulgarisés** — le skill `/g2s` impose des retours clairs, courts et accessibles.

### Installation rapide
**Prérequis :** Python 3.10+ (`pip install "mcp>=1.0.0"`), **Antigravity** et **OpenCode Desktop** tous deux en cours d'exécution.

1. Ajoutez l'entrée `gravity2seek` dans `~/.gemini/config/mcp_config.json` (voir bloc JSON ci-dessus).
2. Copiez `skills/g2s/SKILL.md` dans `~/.gemini/config/skills/g2s/SKILL.md`.
3. Tapez `/g2s` dans Antigravity (ou `/g2s 4 high — ...`) pour lancer vos baleines !

---

<div align="center">
  <sub>MIT License · Built for Antigravity × OpenCode Desktop · No API keys, no OAuth, just floating chibi whales.</sub>
</div>
