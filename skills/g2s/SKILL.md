---
name: g2s
description: >-
  Orchestrate 1 to 10 parallel DeepSeek/OpenCode workers via the Gravity2seek MCP
  server while minimizing Antigravity token usage and reporting back in plain,
  accessible language. Activate when the user invokes /g2s or asks to delegate
  tasks to OpenCode / DeepSeek via Gravity2seek.
---

# Gravity2seek Orchestrator (`/g2s`)

Use the `gravity2seek` MCP server to delegate work from Antigravity to the
currently running **OpenCode Desktop** instance in the exact same
`working_directory`.

## 1. Collect Spawn Parameters (if not already given)

The user may specify parameters inline, e.g.:
- `/g2s 3 high — refactor modules A, B and C`
- `/g2s 5 (1:max, 2-5:medium) — audit and fix tests`

If the **worker count (1–10)** or **thinking strength** (`high` default, `medium`,
`max`, `default`) is missing, ask briefly before spawning:
- **Nombre de DeepSeek à lancer** : `1` à `10`
- **Thinking strength** : `high` (défaut recommandé), `medium`, `max` ou `default`
  — **jamais `low` ni `none`**.

## 2. Token-Economy Rules (Antigravity Side)

Always minimize Antigravity context and turns:
1. **Do not read large files upfront** just to summarize them for OpenCode.
   Pass file paths, the clear objective, and acceptance criteria — let OpenCode
   read the files directly inside `working_directory`.
2. **One call for all workers**: use `g2s_spawn` (1 to 10 tasks in parallel)
   with `compact: true` instead of sequential `g2s_delegate` calls.
3. **Disjoint file ownership**: when 2+ workers edit files (`agent: "build"`),
   assign each worker distinct files/modules to prevent concurrent write
   conflicts. Use `agent: "explore"` or `"plan"` for read-only analysis.
4. **Short briefs, short returns**: end each worker's task brief with:
   > « Réponds en 5 lignes max : fichiers modifiés, vérifications faites, blocages éventuels. »
5. **Only inspect on demand**: keep `include_thinking: false`; call
   `g2s_inspect_session` or `g2s_followup` only if a worker fails or needs a fix.

## 3. Execution Flow

1. If unsure whether OpenCode Desktop is running, call `g2s_status`.
2. Call `g2s_spawn` (or `g2s_delegate` for a single quick task) with:
   - `working_directory`: exact absolute path of the active workspace
   - `tasks`: 1 to 10 concise task objects (`task`, `title`, `thinking_strength`, `agent`, optional `files`)
   - `compact: true`
3. If a worker reports a blocker, stall, or incomplete result (long wait without
   a final reply), **automatically wake OpenCode** once: call `g2s_status` to
   confirm the service is alive, then send a short nudge via `g2s_followup` on
   its `session_id` (e.g. « Où en es-tu ? Résume et termine la tâche. ») before
   escalating to the user.

## 4. Quality Gate (Strict `> 9/10`)

After each worker returns a result, **Antigravity must grade it out of 10** on:
- Exactitude & respect strict du brief
- Qualité / propreté du code ou de la réponse
- Vérifications effectuées & absence de régression

Then call `g2s_review_retry` (or `g2s_followup`):
- **`score > 9/10`** (ex. `9.5/10` ou `10/10`) → accepté.
- **`score <= 9/10`** → **DeepSeek doit recommencer et faire mieux**.
  Envoie un `feedback` précis, court et actionnable pour corriger chaque point
  manquant (jusqu'à **3 tentatives max** par worker, en `high` ou `max` si
  nécessaire, afin d'éviter toute boucle infinie).
- Si après 3 tentatives la note reste `<= 9/10`, signale-le clairement à
  l'utilisateur avec la note finale et les points restants.

## 5. Vulgarized Report to the User

When reporting back to the user:
- Write in **clear, plain, accessible language** (vulgarisé, sans jargon inutile
  ni dump JSON brut).
- Summarize briefly:
  - Ce qui a été fait (en termes simples)
  - La **note finale `/10`** de chaque worker (et le nombre d'essais si relancé)
  - Les fichiers touchés (liens cliquables)
  - S'il reste un point d'attention ou une étape suivante.
