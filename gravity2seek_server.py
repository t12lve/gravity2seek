"""Gravity2seek — Local MCP bridge from Antigravity (orchestrator) to OpenCode (workers).

Compliance & design principles:
- Strictly local stdio MCP server: no OAuth tokens, no API keys, no model proxying,
  no modification of Antigravity or OpenCode runtimes.
- Requires both applications to be running: Antigravity connects as MCP client, and
  Gravity2seek delegates exclusively to the running OpenCode Desktop background service
  (never spawns `--standalone`).
- Always enforces the exact same `working_directory` on both sides.
- Respects OpenCode's default model and thinking settings by default, while allowing
  explicit per-worker `thinking_strength` (`default`, `none`, `low`, `medium`, `high`, `max`)
  and parallel spawning of 1 to 10 workers (`g2s_spawn`) with compact token-saving reports.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import time
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

SERVER_NAME = "Gravity2seek"
SERVER_VERSION = "1.1.2"
MAX_SPAWN_WORKERS = 10
VALID_THINKING_LEVELS = ("default", "medium", "high", "max")
DEFAULT_THINKING_STRENGTH = "high"
COMPACT_REPORT_LIMIT = 2000
DEFAULT_WAKE_AFTER_SECONDS = int(os.environ.get("OPENCODE_WAKE_AFTER_SECONDS", "90") or "90")
DEFAULT_WAKE_GRACE_SECONDS = 30

mcp = FastMCP(
    name=SERVER_NAME,
    instructions=(
        "Gravity2seek est un pont MCP local permettant a Antigravity (orchestrateur) "
        "de deleguer 1 a 10 taches en parallele a l'instance OpenCode deja en cours "
        "d'execution (avec son modele par defaut, ex. DeepSeek, et le niveau de "
        "reflexion choisi), dans le meme dossier de travail. Passez toujours le chemin "
        "absolu du workspace actif dans `working_directory` et privilegiez le mode "
        "`compact=True` pour economiser les tokens cote Antigravity."
    ),
)


def _find_opencode_cli() -> Path | None:
    """Locate the installed OpenCode CLI binary reliably across platforms and updates."""
    override = os.environ.get("OPENCODE_CLI_PATH")
    if override:
        override_path = Path(override).expanduser()
        if override_path.is_file():
            return override_path

    candidates: list[Path] = []

    # Windows (OpenCode Desktop + staged CLI)
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates.append(
            Path(local_app_data) / "Programs" / "ai.opencode.desktop" / "opencode-cli.exe"
        )

    app_data = os.environ.get("APPDATA")
    if app_data:
        cli_root = Path(app_data) / "rune-opencode.stable" / "cli"
        if cli_root.is_dir():
            staged = sorted(
                cli_root.glob("*/opencode-cli.exe"),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            candidates.extend(staged)

    # macOS / Linux common locations
    home = Path.home()
    candidates.extend(
        [
            Path("/Applications/OpenCode.app/Contents/MacOS/opencode-cli"),
            home / ".local" / "bin" / "opencode-cli",
            home / ".local" / "bin" / "opencode",
            home / ".opencode" / "bin" / "opencode",
        ]
    )

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    on_path = shutil.which("opencode-cli") or shutil.which("opencode")
    if on_path and Path(on_path).is_file():
        return Path(on_path)

    return None


def _normalize_thinking_strength(value: str | None) -> str:
    """Validate and normalize the requested thinking strength (defaults to `high`; never `low`/`none`)."""
    if not value or not value.strip():
        return DEFAULT_THINKING_STRENGTH
    level = value.strip().lower()
    if level in ("none", "low"):
        raise ValueError(
            f"`thinking_strength`={level!r} est desactive. "
            f"Valeurs autorisees : {', '.join(VALID_THINKING_LEVELS)} (defaut : {DEFAULT_THINKING_STRENGTH})."
        )
    if level not in VALID_THINKING_LEVELS:
        raise ValueError(
            f"`thinking_strength` invalide ({value!r}). "
            f"Valeurs autorisees : {', '.join(VALID_THINKING_LEVELS)}."
        )
    return level


def _get_opencode_model_state() -> dict[str, Any]:
    """Read OpenCode's local model.json state (recent models, favorites, variants; no secrets)."""
    xdg_state = os.environ.get("XDG_STATE_HOME")
    state_candidates: list[Path] = []
    if xdg_state:
        state_candidates.append(Path(xdg_state) / "opencode" / "model.json")
    state_candidates.append(Path.home() / ".local" / "state" / "opencode" / "model.json")

    for state_file in state_candidates:
        if not state_file.is_file():
            continue
        try:
            data = json.loads(state_file.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict):
            return data
    return {}


async def _discover_deepseek_free_fallbacks(cli: Path | None) -> list[str]:
    """Discover DeepSeek Flash fallback models dynamically (no non-flash/pro models)."""
    discovered: list[str] = []
    if cli:
        try:
            code, stdout, _, _ = await _run_cli(cli, ["models"], timeout_seconds=10)
            if code == 0:
                lines = [ln.strip() for ln in stdout.splitlines() if ln.strip()]
                flash_lines = [
                    m for m in lines if "deepseek" in m.lower() and "flash" in m.lower()
                ]
                # Priority 1: opencode-go DeepSeek Flash (standard first, then -fast)
                go_flash = sorted(
                    (m for m in flash_lines if m.lower().startswith("opencode-go/")),
                    key=lambda m: (1 if "fast" in m.lower() else 0, m),
                )
                discovered.extend(go_flash)
                # Priority 2: openkodo DeepSeek Flash (newest version first, economy last)
                kodo_flash = sorted(
                    (m for m in flash_lines if m.lower().startswith("openkodo/")),
                    key=lambda m: (1 if "economy" in m.lower() else 0, m),
                    reverse=False,
                )
                # Put newest dated non-economy build first
                kodo_regular = sorted(
                    (m for m in kodo_flash if "economy" not in m.lower()),
                    reverse=True,
                )
                kodo_eco = [m for m in kodo_flash if "economy" in m.lower()]
                discovered.extend(kodo_regular)
                discovered.extend(kodo_eco)
                # Priority 3: opencode DeepSeek Flash Free
                opencode_free = sorted(
                    m
                    for m in flash_lines
                    if m.lower().startswith("opencode/") and "free" in m.lower()
                )
                discovered.extend(opencode_free)
        except Exception:
            pass

    discovered.append("opencode/deepseek-v4.1-flash-free")
    return discovered


async def _get_model_fallback_chain(cli: Path | None = None) -> list[str]:
    """Build ordered Flash fallback chain.

    If `OPENCODE_MODEL_CHAIN` env var is set (comma-separated `provider/model`),
    use that exact order exclusively. Otherwise: recent Flash models from
    OpenCode state -> opencode-go DeepSeek Flash -> openkodo DeepSeek Flash
    -> opencode DeepSeek Flash Free.
    """
    chain: list[str] = []

    def _push(model_id: str | None) -> None:
        if not model_id or not isinstance(model_id, str):
            return
        cleaned = model_id.strip().split("#", 1)[0]
        if cleaned and "/" in cleaned and cleaned not in chain:
            chain.append(cleaned)

    # 1. Explicit ordered chain override (strict)
    env_chain = os.environ.get("OPENCODE_MODEL_CHAIN", "").strip()
    if env_chain:
        for item in env_chain.split(","):
            _push(item)
        if chain:
            return chain

    # 2. Optional single env override
    env_model = os.environ.get("OPENCODE_DEFAULT_MODEL", "").strip()
    if env_model:
        _push(env_model)

    # 3. Recent DeepSeek Flash models from OpenCode state, newest -> oldest
    state = _get_opencode_model_state()
    recent = state.get("recent") if isinstance(state.get("recent"), list) else []
    for entry in recent:
        if isinstance(entry, dict) and entry.get("providerID") and entry.get("modelID"):
            mid = f"{entry['providerID']}/{entry['modelID']}"
            if "flash" in mid.lower():
                _push(mid)

    # 4. Dynamic DeepSeek Flash fallbacks
    for fb in await _discover_deepseek_free_fallbacks(cli):
        _push(fb)

    return chain


def _detect_active_model_id() -> str | None:
    """Return the most recently used OpenCode `provider/model` from local state (no secrets)."""
    env_model = os.environ.get("OPENCODE_DEFAULT_MODEL", "").strip()
    if env_model:
        return env_model.split("#", 1)[0]

    state = _get_opencode_model_state()
    for pool_name in ("recent", "favorite"):
        pool = state.get(pool_name) if isinstance(state.get(pool_name), list) else []
        for entry in pool:
            if isinstance(entry, dict) and entry.get("providerID") and entry.get("modelID"):
                return f"{entry['providerID']}/{entry['modelID']}"
    return None


def _format_model_with_thinking(base_model: str, thinking_strength: str) -> str:
    """Attach `#<thinking_strength>` when a non-default thinking strength is requested."""
    if thinking_strength == "default":
        return base_model
    return f"{base_model}#{thinking_strength}"


def _attempt_has_error(code: int, parsed: dict[str, Any]) -> bool:
    """Detect CLI or provider/model errors even when JSONL exits with code 0."""
    if code != 0:
        return True
    extra = parsed.get("extra_output") or []
    if any(isinstance(line, str) and line.startswith("ERROR:") for line in extra):
        return True
    if not parsed.get("response") and not parsed.get("tools_used"):
        return True
    return False


def _validate_working_dir(working_directory: str) -> Path:
    """Validate and normalize the shared working directory."""
    if not working_directory or not working_directory.strip():
        raise ValueError(
            "Le parametre `working_directory` est obligatoire et doit correspondre "
            "au dossier de travail actif d'Antigravity."
        )
    path = Path(working_directory).expanduser().resolve()
    if not path.exists():
        raise ValueError(f"Le dossier de travail n'existe pas : {path}")
    if not path.is_dir():
        raise ValueError(f"Le chemin indique n'est pas un dossier : {path}")
    return path


async def _run_cli(
    cli: Path,
    args: list[str],
    cwd: Path | None = None,
    timeout_seconds: int = 300,
) -> tuple[int, str, str, int]:
    """Execute opencode-cli with closed stdin so it never blocks waiting for TTY input."""
    start = time.monotonic()
    proc = await asyncio.create_subprocess_exec(
        str(cli),
        *args,
        cwd=str(cwd) if cwd else None,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout_b, stderr_b = await asyncio.wait_for(
            proc.communicate(), timeout=timeout_seconds
        )
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise TimeoutError(
            f"OpenCode n'a pas repondu dans le delai imparti ({timeout_seconds}s)."
        ) from None

    duration_ms = int((time.monotonic() - start) * 1000)
    stdout = stdout_b.decode("utf-8", errors="replace")
    stderr = stderr_b.decode("utf-8", errors="replace")
    return proc.returncode or 0, stdout, stderr, duration_ms


async def _run_cli_with_watchdog(
    cli: Path,
    args: list[str],
    cwd: Path | None = None,
    timeout_seconds: int = 300,
    wake_after_seconds: int = DEFAULT_WAKE_AFTER_SECONDS,
) -> tuple[int, str, str, int, int, bool]:
    """Run opencode-cli with an automatic wake-up watchdog when output goes silent.

    If OpenCode produces no stdout/stderr for `wake_after_seconds`:
    1. Sends a lightweight wake-up check (`service status`) to nudge the service.
    2. Waits up to `DEFAULT_WAKE_GRACE_SECONDS` more for new output.
    3. If still silent, terminates the stalled process and returns `stalled=True`
       so the caller can retry or advance to the next fallback model.

    Returns: `(exit_code, stdout, stderr, duration_ms, wake_count, stalled)`.
    """
    start = time.monotonic()
    wake_after = max(5, min(int(wake_after_seconds), timeout_seconds))
    last_activity = start
    wake_count = 0
    stalled = False
    stdout_lines: list[str] = []
    stderr_lines: list[str] = []

    proc = await asyncio.create_subprocess_exec(
        str(cli),
        *args,
        cwd=str(cwd) if cwd else None,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    async def _drain(stream: asyncio.StreamReader | None, bucket: list[str]) -> None:
        nonlocal last_activity
        if stream is None:
            return
        while True:
            chunk = await stream.readline()
            if not chunk:
                break
            last_activity = time.monotonic()
            bucket.append(chunk.decode("utf-8", errors="replace"))

    drain_out = asyncio.create_task(_drain(proc.stdout, stdout_lines))
    drain_err = asyncio.create_task(_drain(proc.stderr, stderr_lines))

    try:
        nudged_for_current_idle = False
        while proc.returncode is None:
            await asyncio.sleep(0.5)
            now = time.monotonic()

            if now - start >= timeout_seconds:
                stalled = True
                proc.kill()
                await proc.wait()
                break

            idle_for = now - last_activity
            if not nudged_for_current_idle and idle_for >= wake_after:
                # Wake / nudge the running OpenCode background service
                wake_count += 1
                nudged_for_current_idle = True
                await _check_opencode_service(cli)
            elif nudged_for_current_idle:
                if idle_for < wake_after:
                    # Output resumed after wake-up nudge
                    nudged_for_current_idle = False
                elif idle_for >= wake_after + DEFAULT_WAKE_GRACE_SECONDS:
                    stalled = True
                    proc.kill()
                    await proc.wait()
                    break

        await asyncio.gather(drain_out, drain_err, return_exceptions=True)
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
        for task in (drain_out, drain_err):
            if not task.done():
                task.cancel()

    duration_ms = int((time.monotonic() - start) * 1000)
    code = -1 if stalled else (proc.returncode or 0)
    return code, "".join(stdout_lines), "".join(stderr_lines), duration_ms, wake_count, stalled


async def _check_opencode_service(cli: Path) -> tuple[bool, str | None, str | None]:
    """Verify that the OpenCode background service is currently running."""
    code, stdout, stderr, _ = await _run_cli(cli, ["service", "status"], timeout_seconds=10)
    out = stdout.strip()
    if code == 0 and out.startswith("http"):
        return True, out, None
    detail = (stderr or stdout).strip() or "Service OpenCode inactif."
    return False, None, detail


async def _require_running_opencode() -> tuple[Path, str]:
    """Ensure OpenCode CLI exists and the background service is active."""
    cli = _find_opencode_cli()
    if not cli:
        raise RuntimeError(
            "Impossible de trouver `opencode-cli`. Verifiez qu'OpenCode Desktop est installe "
            "(ou definissez OPENCODE_CLI_PATH)."
        )
    running, url, detail = await _check_opencode_service(cli)
    if not running or not url:
        raise RuntimeError(
            "OpenCode n'est pas en cours d'execution. Lancez OpenCode Desktop avant "
            f"d'appeler Gravity2seek. (Detail : {detail})"
        )
    return cli, url


def _parse_opencode_jsonl(raw_stdout: str) -> dict[str, Any]:
    """Parse JSONL events produced by `opencode run --format json`."""
    session_id: str | None = None
    text_chunks: list[str] = []
    thinking_chunks: list[str] = []
    tools_used: list[dict[str, Any]] = []
    non_json_lines: list[str] = []
    stop_reason: str | None = None
    tokens: dict[str, int] = {
        "input": 0,
        "output": 0,
        "reasoning": 0,
        "cache_read": 0,
        "cache_write": 0,
    }
    total_cost: float = 0.0

    for raw_line in raw_stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            non_json_lines.append(line)
            continue

        if not isinstance(event, dict):
            continue

        if not session_id and isinstance(event.get("sessionID"), str):
            session_id = event["sessionID"]

        ev_type = event.get("type")
        part = event.get("part") if isinstance(event.get("part"), dict) else {}

        if not session_id and isinstance(part.get("sessionID"), str):
            session_id = part["sessionID"]

        if ev_type == "text":
            txt = part.get("text")
            if isinstance(txt, str) and txt:
                text_chunks.append(txt)
        elif ev_type in ("reasoning", "thinking"):
            txt = part.get("text") or part.get("thinking")
            if isinstance(txt, str) and txt:
                thinking_chunks.append(txt)
        elif ev_type in ("tool_use", "tool"):
            state = part.get("state") if isinstance(part.get("state"), dict) else {}
            tool_entry: dict[str, Any] = {
                "tool": part.get("tool") or part.get("name") or "unknown",
                "status": state.get("status") or part.get("status"),
            }
            if state.get("title"):
                tool_entry["title"] = state["title"]
            elif isinstance(state.get("input"), dict):
                for key in ("filePath", "path", "command", "pattern", "query"):
                    if key in state["input"]:
                        val = str(state["input"][key])
                        tool_entry[key] = val[:160]
                        break
            tools_used.append(tool_entry)
        elif ev_type == "step_finish":
            stop_reason = part.get("reason") or stop_reason
            cost = part.get("cost")
            if isinstance(cost, (int, float)):
                total_cost += float(cost)
            tk = part.get("tokens")
            if isinstance(tk, dict):
                tokens["input"] += int(tk.get("input") or 0)
                tokens["output"] += int(tk.get("output") or 0)
                tokens["reasoning"] += int(tk.get("reasoning") or 0)
                cache = tk.get("cache")
                if isinstance(cache, dict):
                    tokens["cache_read"] += int(cache.get("read") or 0)
                    tokens["cache_write"] += int(cache.get("write") or 0)
        elif ev_type == "error":
            err = event.get("error") or part.get("error") or event
            non_json_lines.append(f"ERROR: {err}")

    return {
        "session_id": session_id,
        "response": "\n".join(text_chunks).strip(),
        "thinking": "\n".join(thinking_chunks).strip() if thinking_chunks else None,
        "tools_used": tools_used,
        "stop_reason": stop_reason,
        "tokens": tokens,
        "cost": round(total_cost, 6),
        "extra_output": non_json_lines if non_json_lines else None,
    }


def _compact_tools(tools_used: list[dict[str, Any]], max_items: int = 12) -> list[str]:
    """Compress tool events into a short, deduplicated list to save orchestrator tokens."""
    seen: set[str] = set()
    out: list[str] = []
    for entry in tools_used:
        name = str(entry.get("tool") or "tool")
        detail = (
            entry.get("filePath")
            or entry.get("path")
            or entry.get("command")
            or entry.get("pattern")
            or entry.get("title")
        )
        label = f"{name}:{detail}" if detail and str(detail) != name else name
        if label not in seen:
            seen.add(label)
            out.append(label[:100])
        if len(out) >= max_items:
            break
    return out


def _truncate_report(text: str, limit: int = COMPACT_REPORT_LIMIT) -> str:
    """Cap overly verbose worker output in compact mode."""
    if len(text) <= limit:
        return text
    return (
        text[:limit].rstrip()
        + "\n... [tronque pour economie de tokens — utilisez g2s_inspect_session si besoin]"
    )


def _format_worker_report(
    *,
    ok: bool,
    cwd: Path,
    service_url: str,
    parsed: dict[str, Any],
    duration_ms: int,
    thinking_strength: str,
    model_override: str | None,
    compact: bool,
    include_thinking: bool,
    code: int,
    stderr: str,
    title: str | None = None,
    agent: str | None = None,
    fallback_session_id: str | None = None,
) -> dict[str, Any]:
    """Build either a token-efficient compact report or a full detailed report."""
    session_id = parsed["session_id"] or fallback_session_id

    if compact:
        report: dict[str, Any] = {
            "ok": ok,
            "session_id": session_id,
            "thinking": thinking_strength,
            "duration_ms": duration_ms,
            "report": _truncate_report(parsed["response"]),
        }
        compact_tools = _compact_tools(parsed["tools_used"])
        if compact_tools:
            report["tools"] = compact_tools
        tk = parsed["tokens"]
        report["tokens"] = {"out": tk["output"], "reasoning": tk["reasoning"]}
        if include_thinking and parsed["thinking"]:
            report["thinking_trace"] = _truncate_report(parsed["thinking"], 1200)
        if not ok:
            report["exit_code"] = code
            if stderr.strip():
                report["stderr"] = stderr.strip()[:600]
            if parsed["extra_output"]:
                report["extra_output"] = parsed["extra_output"][:5]
        return report

    report = {
        "ok": ok,
        "working_directory": str(cwd),
        "opencode_service_url": service_url,
        "session_id": session_id,
        "thinking_strength": thinking_strength,
        "model_arg": model_override,
        "duration_ms": duration_ms,
        "stop_reason": parsed["stop_reason"],
        "report": parsed["response"],
        "tools_used": parsed["tools_used"],
        "tokens": parsed["tokens"],
        "cost": parsed["cost"],
    }
    if title:
        report["title"] = title
    if agent:
        report["agent"] = agent
    if include_thinking and parsed["thinking"]:
        report["thinking"] = parsed["thinking"]
    if parsed["extra_output"]:
        report["extra_output"] = parsed["extra_output"]
    if not ok:
        report["exit_code"] = code
        report["stderr"] = stderr.strip()
    return report


def _extract_json_payload(raw: str) -> Any:
    """Extract JSON from CLI output that might contain leading non-JSON lines."""
    text = raw.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        for idx, ch in enumerate(text):
            if ch in "{[":
                try:
                    return json.loads(text[idx:])
                except json.JSONDecodeError:
                    continue
    return None


async def _execute_single_task(
    *,
    cli: Path,
    service_url: str,
    cwd: Path,
    task: str,
    title: str | None,
    agent: str,
    thinking_strength: str,
    files: list[str] | None,
    auto_approve: bool,
    include_thinking: bool,
    archived: bool,
    compact: bool,
    timeout_seconds: int,
    prefix: str = "[G2S]",
) -> dict[str, Any]:
    """Run a single OpenCode task with automatic fallback:
    last used model -> next most recent -> opencode-go / opencode deepseek free.
    """
    clean_title = (title or task.strip().splitlines()[0])[:64].strip()
    if not clean_title.startswith("[G2S"):
        clean_title = f"{prefix} {clean_title}"

    chain = await _get_model_fallback_chain(cli)
    candidates: list[str | None] = list(chain) if chain else [None]

    last_code = 1
    last_stderr = ""
    last_parsed: dict[str, Any] = _parse_opencode_jsonl("")
    last_model_arg: str | None = None
    total_duration_ms = 0
    total_wakes = 0
    failed_models: list[str] = []

    for candidate in candidates:
        model_arg = (
            _format_model_with_thinking(candidate, thinking_strength)
            if candidate
            else None
        )
        args: list[str] = ["run", "--format", "json", "--title", clean_title]
        if model_arg:
            args.extend(["--model", model_arg])
        if agent and agent.strip():
            args.extend(["--agent", agent.strip()])
        if auto_approve:
            args.append("--auto")
        if include_thinking:
            args.append("--thinking")
        if archived:
            args.append("--archived")
        if files:
            for file_path in files:
                resolved_file = Path(file_path)
                if not resolved_file.is_absolute():
                    resolved_file = (cwd / resolved_file).resolve()
                args.extend(["--file", str(resolved_file)])
        args.append(task)

        code, stdout, stderr, duration_ms, wake_count, stalled = await _run_cli_with_watchdog(
            cli, args, cwd=cwd, timeout_seconds=timeout_seconds
        )
        total_duration_ms += duration_ms
        total_wakes += wake_count
        parsed = _parse_opencode_jsonl(stdout)

        last_code = code
        last_stderr = stderr or ("OpenCode stalled after wake-up nudge." if stalled else "")
        last_parsed = parsed
        last_model_arg = model_arg

        if not _attempt_has_error(code, parsed):
            report = _format_worker_report(
                ok=True,
                cwd=cwd,
                service_url=service_url,
                parsed=parsed,
                duration_ms=total_duration_ms,
                thinking_strength=thinking_strength,
                model_override=model_arg,
                compact=compact,
                include_thinking=include_thinking,
                code=code,
                stderr=last_stderr,
                title=clean_title,
                agent=agent,
            )
            if model_arg:
                report["model_used"] = model_arg
            if total_wakes:
                report["wake_count"] = total_wakes
            if failed_models:
                report["fallback_from"] = failed_models
            return report

        failed_models.append(model_arg or "default")

    report = _format_worker_report(
        ok=False,
        cwd=cwd,
        service_url=service_url,
        parsed=last_parsed,
        duration_ms=total_duration_ms,
        thinking_strength=thinking_strength,
        model_override=last_model_arg,
        compact=compact,
        include_thinking=include_thinking,
        code=last_code,
        stderr=last_stderr,
        title=clean_title,
        agent=agent,
    )
    if total_wakes:
        report["wake_count"] = total_wakes
    if failed_models:
        report["fallback_from"] = failed_models
    return report


@mcp.tool()
async def g2s_status(working_directory: str | None = None) -> str:
    """Verifie que OpenCode Desktop est en route et pret a recevoir des taches de Gravity2seek.

    Args:
        working_directory: Dossier de travail optionnel pour verifier aussi les sessions recentes.
    """
    cli = _find_opencode_cli()
    if not cli:
        return json.dumps(
            {
                "ok": False,
                "server": SERVER_NAME,
                "version": SERVER_VERSION,
                "error": "opencode-cli introuvable. Installez ou lancez OpenCode Desktop.",
            },
            ensure_ascii=False,
        )

    ver_code, ver_out, _, _ = await _run_cli(cli, ["--version"], timeout_seconds=10)
    running, service_url, detail = await _check_opencode_service(cli)

    result: dict[str, Any] = {
        "ok": running,
        "server": SERVER_NAME,
        "version": SERVER_VERSION,
        "opencode_version": ver_out.strip() if ver_code == 0 else "unknown",
        "opencode_service_running": running,
        "opencode_service_url": service_url,
        "detected_default_model": _detect_active_model_id(),
        "model_fallback_chain": await _get_model_fallback_chain(cli),
        "wake_after_seconds": DEFAULT_WAKE_AFTER_SECONDS,
        "max_parallel_workers": MAX_SPAWN_WORKERS,
    }
    if not running:
        result["error"] = (
            "OpenCode Desktop ne semble pas demarre. Ouvrez OpenCode Desktop puis reessayez."
        )
        result["detail"] = detail
        return json.dumps(result, ensure_ascii=False)

    if working_directory:
        try:
            cwd = _validate_working_dir(working_directory)
            result["working_directory"] = str(cwd)
            code, out, _, _ = await _run_cli(
                cli, ["session", "list", "--format", "json", "-n", "5"], cwd=cwd, timeout_seconds=15
            )
            if code == 0:
                sessions = _extract_json_payload(out)
                if isinstance(sessions, list):
                    result["recent_sessions_count"] = len(sessions)
        except Exception as exc:
            result["working_directory_error"] = str(exc)

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
async def g2s_delegate(
    working_directory: str,
    task: str,
    title: str | None = None,
    agent: str = "build",
    thinking_strength: str = "high",
    files: list[str] | None = None,
    auto_approve: bool = True,
    include_thinking: bool = False,
    archived: bool = False,
    compact: bool = True,
    timeout_seconds: int = 300,
) -> str:
    """Delegue une tache unique depuis Antigravity vers l'instance OpenCode en cours d'execution.

    Args:
        working_directory: Chemin absolu du dossier de travail partage (obligatoire).
        task: Brief precis et concis de la tache a confier a OpenCode (DeepSeek).
        title: Titre court affiche dans OpenCode Desktop (prefixe automatiquement par [G2S]).
        agent: Agent OpenCode (`build` pour modifier, `plan` ou `explore` pour lecture seule).
        thinking_strength: Niveau de reflexion (`high` par defaut, `medium`, `max` ou `default` ; `low`/`none` desactives).
        files: Liste optionnelle de chemins de fichiers a joindre (-f).
        auto_approve: Approuve automatiquement les permissions non refusees (--auto).
        include_thinking: Si True, inclut les blocs de reflexion (desactive par defaut pour economiser des tokens).
        archived: Si True, masque la session de la liste OpenCode Desktop.
        compact: Si True (defaut), renvoie une reponse compacte pour economiser les tokens d'Antigravity.
        timeout_seconds: Delai max en secondes (10 a 1800, defaut 300).
    """
    cwd = _validate_working_dir(working_directory)
    if not task or not task.strip():
        raise ValueError("Le parametre `task` ne peut pas etre vide.")
    level = _normalize_thinking_strength(thinking_strength)
    timeout = max(10, min(int(timeout_seconds), 1800))
    cli, service_url = await _require_running_opencode()

    report = await _execute_single_task(
        cli=cli,
        service_url=service_url,
        cwd=cwd,
        task=task,
        title=title,
        agent=agent,
        thinking_strength=level,
        files=files,
        auto_approve=auto_approve,
        include_thinking=include_thinking,
        archived=archived,
        compact=compact,
        timeout_seconds=timeout,
    )
    if compact:
        report["working_directory"] = str(cwd)
    return json.dumps(report, ensure_ascii=False)


@mcp.tool()
async def g2s_spawn(
    working_directory: str,
    tasks: list[dict[str, Any]],
    default_thinking_strength: str = "high",
    auto_approve: bool = True,
    archived: bool = False,
    compact: bool = True,
    timeout_seconds: int = 300,
) -> str:
    """Lance de 1 a 10 workers OpenCode (DeepSeek) EN PARALLELE dans le meme dossier de travail.

    Ideal pour l'economie de tokens cote Antigravity : un seul appel MCP orchestre jusqu'a
    10 workers simultanes avec leur propre niveau de reflexion et renvoie un compte-rendu
    consolide compact.

    Chaque element de `tasks` est un objet :
    - `task` (str, requis) : brief concis de la sous-tache (attribuer des fichiers distincts si ecriture)
    - `title` (str, optionnel) : titre court affiche dans OpenCode Desktop
    - `thinking_strength` (str, optionnel) : `default` | `none` | `low` | `medium` | `high` | `max`
    - `agent` (str, optionnel) : `build` (defaut), `explore` ou `plan`
    - `files` (list[str], optionnel) : fichiers a joindre (-f)

    Args:
        working_directory: Chemin absolu du dossier de travail partage (obligatoire).
        tasks: Liste de 1 a 10 sous-taches a executer en parallele dans OpenCode.
        default_thinking_strength: Niveau de reflexion par defaut si non precise sur un worker.
        auto_approve: Approuve automatiquement les permissions non refusees (--auto).
        archived: Si True, masque les sessions de la liste OpenCode Desktop.
        compact: Si True (defaut), renvoie un rapport consolide compact pour economiser les tokens.
        timeout_seconds: Delai max par worker en secondes (10 a 1800, defaut 300).
    """
    cwd = _validate_working_dir(working_directory)
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("`tasks` doit contenir entre 1 et 10 taches.")
    if len(tasks) > MAX_SPAWN_WORKERS:
        raise ValueError(
            f"Maximum {MAX_SPAWN_WORKERS} workers simultanes autorises (recu : {len(tasks)})."
        )

    base_level = _normalize_thinking_strength(default_thinking_strength)
    timeout = max(10, min(int(timeout_seconds), 1800))

    # Validate every task upfront before spawning anything
    validated: list[dict[str, Any]] = []
    for idx, spec in enumerate(tasks, start=1):
        if not isinstance(spec, dict):
            raise ValueError(f"La tache #{idx} doit etre un objet JSON.")
        t_text = spec.get("task")
        if not isinstance(t_text, str) or not t_text.strip():
            raise ValueError(f"La tache #{idx} doit definir un champ `task` non vide.")
        t_level = _normalize_thinking_strength(spec.get("thinking_strength") or base_level)
        t_agent = str(spec.get("agent") or "build").strip() or "build"
        t_title = spec.get("title")
        t_files = spec.get("files") if isinstance(spec.get("files"), list) else None
        validated.append(
            {
                "index": idx,
                "task": t_text,
                "title": str(t_title) if t_title else None,
                "agent": t_agent,
                "thinking_strength": t_level,
                "files": [str(f) for f in t_files] if t_files else None,
            }
        )

    cli, service_url = await _require_running_opencode()
    wall_start = time.monotonic()

    async def _run_one(item: dict[str, Any]) -> dict[str, Any]:
        idx = item["index"]
        try:
            rep = await _execute_single_task(
                cli=cli,
                service_url=service_url,
                cwd=cwd,
                task=item["task"],
                title=item["title"],
                agent=item["agent"],
                thinking_strength=item["thinking_strength"],
                files=item["files"],
                auto_approve=auto_approve,
                include_thinking=False,
                archived=archived,
                compact=compact,
                timeout_seconds=timeout,
                prefix=f"[G2S #{idx}]",
            )
            return {"worker": idx, **rep}
        except Exception as exc:
            return {
                "worker": idx,
                "ok": False,
                "thinking": item["thinking_strength"],
                "error": str(exc),
            }

    results = await asyncio.gather(*(_run_one(item) for item in validated))
    total_ms = int((time.monotonic() - wall_start) * 1000)
    succeeded = sum(1 for r in results if r.get("ok"))

    payload: dict[str, Any] = {
        "ok": succeeded == len(results),
        "working_directory": str(cwd),
        "spawned": len(results),
        "succeeded": succeeded,
        "failed": len(results) - succeeded,
        "wall_duration_ms": total_ms,
        "workers": results,
    }
    return json.dumps(payload, ensure_ascii=False)


@mcp.tool()
async def g2s_followup(
    working_directory: str,
    session_id: str,
    message: str,
    thinking_strength: str = "high",
    files: list[str] | None = None,
    auto_approve: bool = True,
    include_thinking: bool = False,
    compact: bool = True,
    timeout_seconds: int = 300,
) -> str:
    """Poursuit une session OpenCode existante (retours, corrections, revue) dans le meme dossier.

    Args:
        working_directory: Chemin absolu du dossier de travail partage (obligatoire).
        session_id: Identifiant de la session OpenCode a poursuivre (ex: ses_...).
        message: Retour, precision ou demande de correction d'Antigravity vers OpenCode.
        thinking_strength: Niveau de reflexion (`default`, `none`, `low`, `medium`, `high`, `max`).
        files: Fichiers supplementaires optionnels a joindre (-f).
        auto_approve: Approuve automatiquement les permissions non refusees (--auto).
        include_thinking: Inclut les blocs de reflexion si True.
        compact: Si True (defaut), renvoie une reponse compacte pour economiser les tokens.
        timeout_seconds: Delai max en secondes (10 a 1800, defaut 300).
    """
    cwd = _validate_working_dir(working_directory)
    if not session_id or not session_id.strip():
        raise ValueError("Le parametre `session_id` est obligatoire.")
    if not message or not message.strip():
        raise ValueError("Le parametre `message` ne peut pas etre vide.")

    level = _normalize_thinking_strength(thinking_strength)
    timeout = max(10, min(int(timeout_seconds), 1800))
    cli, service_url = await _require_running_opencode()

    model_arg = None
    if level != "default":
        base_model = _detect_active_model_id()
        if base_model:
            model_arg = _format_model_with_thinking(base_model, level)
    args: list[str] = ["run", "--format", "json", "--session", session_id.strip()]
    if model_arg:
        args.extend(["--model", model_arg])
    if auto_approve:
        args.append("--auto")
    if include_thinking:
        args.append("--thinking")
    if files:
        for file_path in files:
            resolved_file = Path(file_path)
            if not resolved_file.is_absolute():
                resolved_file = (cwd / resolved_file).resolve()
            args.extend(["--file", str(resolved_file)])

    args.append(message)

    code, stdout, stderr, duration_ms, wake_count, stalled = await _run_cli_with_watchdog(
        cli, args, cwd=cwd, timeout_seconds=timeout
    )
    parsed = _parse_opencode_jsonl(stdout)

    report = _format_worker_report(
        ok=(code == 0 and not stalled),
        cwd=cwd,
        service_url=service_url,
        parsed=parsed,
        duration_ms=duration_ms,
        thinking_strength=level,
        model_override=model_arg,
        compact=compact,
        include_thinking=include_thinking,
        code=code,
        stderr=stderr or ("OpenCode stalled after wake-up nudge." if stalled else ""),
        fallback_session_id=session_id.strip(),
    )
    if wake_count:
        report["wake_count"] = wake_count
    return json.dumps(report, ensure_ascii=False)


QUALITY_PASS_THRESHOLD = 9.0


@mcp.tool()
async def g2s_review_retry(
    working_directory: str,
    session_id: str,
    score: float,
    feedback: str,
    attempt: int = 1,
    max_attempts: int = 3,
    thinking_strength: str = "high",
    auto_approve: bool = True,
    compact: bool = True,
    timeout_seconds: int = 300,
) -> str:
    """Note le travail d'un worker DeepSeek (/10) et exige une amelioration si score <= 9/10.

    - Si `score > 9.0` : travail accepte immediatement (aucun nouvel appel OpenCode).
    - Si `score <= 9.0` et `attempt < max_attempts` : relance automatiquement la session
      avec le `feedback` d'Antigravity pour corriger et depasser 9/10.
    - Si `score <= 9.0` et `attempt >= max_attempts` : arrete la boucle et signale
      qu'une intervention humaine ou d'Antigravity est requise.

    Args:
        working_directory: Chemin absolu du dossier de travail partage.
        session_id: Identifiant de la session OpenCode evaluee.
        score: Note attribuee par Antigravity entre 0 et 10.
        feedback: Points precis et actionnables a corriger pour depasser 9/10.
        attempt: Numero de la tentative actuelle (defaut 1).
        max_attempts: Nombre maximal de tentatives par worker (defaut 3, max 5).
        thinking_strength: Niveau de reflexion pour la nouvelle tentative (`high` defaut, `medium`, `max`, `default`).
        auto_approve: Approuve automatiquement les permissions non refusees (--auto).
        compact: Renvoie un compte-rendu compact pour economiser les tokens.
        timeout_seconds: Delai max en secondes (10 a 1800, defaut 300).
    """
    _validate_working_dir(working_directory)
    if not session_id or not session_id.strip():
        raise ValueError("Le parametre `session_id` est obligatoire.")
    s = float(score)
    if s < 0.0 or s > 10.0:
        raise ValueError("`score` doit etre compris entre 0 et 10.")

    cur_attempt = max(1, int(attempt))
    cap = max(1, min(int(max_attempts), 5))

    if s > QUALITY_PASS_THRESHOLD:
        return json.dumps(
            {
                "ok": True,
                "passed": True,
                "action": "accepted",
                "session_id": session_id.strip(),
                "score": s,
                "threshold": QUALITY_PASS_THRESHOLD,
                "attempt": cur_attempt,
            },
            ensure_ascii=False,
        )

    if cur_attempt >= cap:
        return json.dumps(
            {
                "ok": False,
                "passed": False,
                "action": "max_attempts_reached",
                "session_id": session_id.strip(),
                "score": s,
                "threshold": QUALITY_PASS_THRESHOLD,
                "attempt": cur_attempt,
                "max_attempts": cap,
                "feedback": feedback.strip(),
            },
            ensure_ascii=False,
        )

    if not feedback or not feedback.strip():
        raise ValueError(
            "Le parametre `feedback` est obligatoire lorsque `score <= 9.0` "
            "pour indiquer a DeepSeek comment s'ameliorer."
        )

    next_attempt = cur_attempt + 1
    retry_prompt = (
        f"Revue qualite Antigravity — note actuelle : {s}/10 "
        f"(seuil exige : > {QUALITY_PASS_THRESHOLD}/10, tentative {next_attempt}/{cap}).\n"
        f"Points a corriger absolument :\n{feedback.strip()}\n\n"
        "Corrige tout proprement, verifie ton travail, puis reponds en 5 lignes max."
    )

    raw_followup = await g2s_followup(
        working_directory=working_directory,
        session_id=session_id.strip(),
        message=retry_prompt,
        thinking_strength=thinking_strength,
        auto_approve=auto_approve,
        compact=compact,
        timeout_seconds=timeout_seconds,
    )
    data = json.loads(raw_followup)
    data.update(
        {
            "passed": False,
            "action": "retried",
            "previous_score": s,
            "threshold": QUALITY_PASS_THRESHOLD,
            "attempt": next_attempt,
            "max_attempts": cap,
        }
    )
    return json.dumps(data, ensure_ascii=False)


@mcp.tool()
async def g2s_sessions(working_directory: str, limit: int = 10) -> str:
    """Liste les sessions OpenCode recentes pour le dossier de travail partage.

    Args:
        working_directory: Chemin absolu du dossier de travail partage.
        limit: Nombre maximal de sessions a retourner (defaut 10, max 50).
    """
    cwd = _validate_working_dir(working_directory)
    cli, _ = await _require_running_opencode()
    n = max(1, min(int(limit), 50))

    code, stdout, stderr, _ = await _run_cli(
        cli, ["session", "list", "--format", "json", "-n", str(n)], cwd=cwd, timeout_seconds=20
    )
    sessions = _extract_json_payload(stdout) if code == 0 else None

    result: dict[str, Any] = {
        "ok": code == 0,
        "working_directory": str(cwd),
        "sessions": sessions if sessions is not None else [],
    }
    if code != 0:
        result["stderr"] = stderr.strip()

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
async def g2s_inspect_session(
    working_directory: str,
    session_id: str,
    last_messages: int = 6,
) -> str:
    """Lit les derniers echanges d'une session OpenCode pour qu'Antigravity puisse en faire la revue.

    Args:
        working_directory: Chemin absolu du dossier de travail partage.
        session_id: Identifiant de la session OpenCode a inspecter.
        last_messages: Nombre de derniers messages a retourner (defaut 6, max 30).
    """
    cwd = _validate_working_dir(working_directory)
    if not session_id or not session_id.strip():
        raise ValueError("Le parametre `session_id` est obligatoire.")

    cli, _ = await _require_running_opencode()
    code, stdout, stderr, _ = await _run_cli(
        cli, ["session", "export", session_id.strip()], cwd=cwd, timeout_seconds=20
    )
    if code != 0:
        return json.dumps(
            {
                "ok": False,
                "working_directory": str(cwd),
                "session_id": session_id.strip(),
                "error": (stderr or stdout).strip(),
            },
            ensure_ascii=False,
        )

    payload = _extract_json_payload(stdout)
    if not isinstance(payload, dict):
        return json.dumps(
            {
                "ok": True,
                "working_directory": str(cwd),
                "session_id": session_id.strip(),
                "raw_excerpt": stdout[:3000],
            },
            ensure_ascii=False,
        )

    info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
    messages = payload.get("messages") if isinstance(payload.get("messages"), list) else []
    keep = max(1, min(int(last_messages), 30))

    summarized: list[dict[str, Any]] = []
    for msg in messages[-keep:]:
        if not isinstance(msg, dict):
            continue
        m_info = msg.get("info") if isinstance(msg.get("info"), dict) else {}
        parts = msg.get("parts") if isinstance(msg.get("parts"), list) else []
        texts: list[str] = []
        tools: list[str] = []
        for p in parts:
            if not isinstance(p, dict):
                continue
            ptype = p.get("type")
            if ptype == "text" and isinstance(p.get("text"), str):
                texts.append(p["text"])
            elif ptype in ("tool", "tool_use"):
                tname = p.get("tool") or p.get("name") or "tool"
                tools.append(str(tname))
        entry: dict[str, Any] = {
            "role": m_info.get("role") or msg.get("role"),
            "text": "\n".join(texts).strip(),
        }
        if m_info.get("modelID"):
            entry["model"] = m_info.get("modelID")
        if m_info.get("variant"):
            entry["variant"] = m_info.get("variant")
        if tools:
            entry["tools"] = tools
        summarized.append(entry)

    return json.dumps(
        {
            "ok": True,
            "working_directory": str(cwd),
            "session_id": info.get("id") or session_id.strip(),
            "title": info.get("title"),
            "total_messages": len(messages),
            "messages": summarized,
        },
        ensure_ascii=False,
    )


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
