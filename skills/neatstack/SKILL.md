---
name: neatstack
description: Organize a terminal multiplexer sidebar (Rex, Herdr App + hc, Herdr CLI, tmux, or any similar workspace manager) by inspecting open tabs/panes, naming unnamed sessions based on what each is doing, and grouping them into clean spaces without interrupting running processes. Use when the user asks to organize, tidy, clean up, sort, stack, or auto-name their Rex, Herdr, tmux, or terminal sidebar, tabs, windows, or spaces.
---

# neatstack

Inspect every open tab/pane in the active terminal multiplexer, infer what each one is doing from its working directory, running process, status, and terminal scrollback, name unnamed items clearly, and group them into clean spaces/sessions — without closing or interrupting anything.

## Supported multiplexers

Read the matching adapter reference in `references/` before running mutations:

| Multiplexer | Detection | Reference |
| --- | --- | --- |
| **Rex** | `$REX_BLOCK` set or `rex` on `PATH` with running server | `references/rex.md` |
| **Herdr App + herdr-core** | `herdr-app` / `hc` on `PATH` or `$HC_TERMINAL_ID` set | `references/herdr-app.md` |
| **Herdr CLI (classic)** | `$HERDR_PANE_ID` set or `herdr` on `PATH` with running server | `references/herdr.md` |
| **tmux** | `$TMUX` set or `tmux list-sessions` succeeds | `references/tmux.md` |
| **Other terminal / multiplexer** | Inspect its CLI `--help` or skill docs for list/read/rename/move primitives | Follow the same workflow below |

## Workflow

### 1. Snapshot the current sidebar

Run the bundled read-only inspector script first so you see every space, tab, pane, process, directory, and cleaned screen tail in one call:

```bash
python3 scripts/inspect_mux.py --mux auto
```

Pass `--mux rex|herdr-app|herdr|tmux` if more than one multiplexer is running or the user named a specific one. For remote hosts (for example `rex -S <host>` or `herdr --machine <name>`), pass `--host <name>` when supported or inspect via the adapter reference.

If the user uses a multiplexer not covered by `inspect_mux.py`, gather the same four signals manually:
1. Current hierarchy (spaces/sessions → tabs/windows → panes/blocks) and current labels
2. Foreground process + working directory (`cwd`)
3. Any program status / agent title metadata
4. Recent terminal output (strip banners, horizontal rules, and prompt chrome)

### 2. Classify each tab/pane

Apply these rules strictly:

1. **Preserve intentional names.** Only propose a rename when the current label is empty, a default placeholder, or a raw lowercase/slug name:
   - Rex defaults: `Window <hex>` (e.g. `Window 4466161e`), `shell`, `zsh`, `bash`, `fish`
   - Herdr defaults: numeric tab labels (`1`, `2`), bare folder names when a specific task is active, `Tab N`, `shell`
   - tmux defaults: `zsh`, `bash`, `fish`, `sh`, `node`, `python`, `claude`, `codex`
   - Lowercase slugs with no spaces (e.g. `my-app-research`, `api_worker`) should be cleaned into proper Title Case unless the user prefers slugs.
   - Only overwrite an existing human-written Title Case name if the user explicitly asks (e.g. "rename everything").
2. **Skip fresh/empty tabs.** If a tab only shows a shell prompt or a freshly started agent welcome banner with no actual user request or work yet, do **not** invent a name and do **not** move it. Mark it as `Skip (idle/empty)`.
3. **Write crisp, scannable names.**
   - Always use **Title Case with normal spaces**, 2 to 4 short words describing the concrete task or project (e.g. `Auth Redirect Fix`, `Billing API Tests`, `Docs Refresh`). Preserve standard acronyms (`API`, `UI`, `CLI`, `MCP`, `PR`, `VM`, `iOS`, `macOS`).
   - Never emit lowercase, kebab-case, or snake_case titles unless the user explicitly asks for that style. Keep under ~28 characters so labels do not truncate in narrow sidebars.
   - Avoid generic names like `claude`, `agent`, `session`, `work`, or `terminal`.
4. **Route spaces conservatively.**
   - Prefer **existing spaces** first and respect custom user spaces.
   - Only propose moving a tab when its **primary project or domain** unmistakably belongs in another space.
   - Never move a tab because of incidental tool or keyword mentions (for example, mentioning MCP, Figma, GitHub, CSS, or VMs inside a feature task does not make it an infra/tooling tab). When uncertain, keep the tab in its current space.
   - Only propose a **new space** when 2+ tabs clearly share a distinct project/workstream not covered by existing spaces. Aim for a small, durable set of spaces (typically 3–6), never one space per tab.
   - If the user provides their own preferred spaces or rules in the prompt, follow theirs.

### 3. Preview before mutating (unless told to auto-apply)

Present a compact table showing every proposed change and any skipped items:

| Current Space | Tab | Proposed Name | Target Space | Why |
| --- | --- | --- | --- | --- |
| ProjectA | `Window 4466161e` | `CI Flake Fix` | `Infra` *(new)* | Debugging GitHub Actions timeout |
| ProjectA | `Window 2da0c1ca` | `Orderbook Research` | *(stay)* | Analyzing market spread data |
| ProjectA | `Window 3d796fc4` | *(skip)* | *(stay)* | Fresh idle prompt |

Ask for a quick confirmation ("Apply all, or tell me what to adjust?") **unless** the user already asked to apply immediately (e.g. "just organize it", "auto-apply").

### 4. Apply non-destructively

Follow the exact commands in the matching `references/<mux>.md`:
- Rename tabs **before** moving them so IDs and source session lookups stay simple.
- Create new spaces cleanly (avoiding leftover blank placeholder tabs where the multiplexer API supports creating empty sessions, such as Rex's `session.create`).
- Move live tabs/windows/panes using the multiplexer's non-destructive transfer command so running agents and scrollback stay alive.
- **Never** close tabs, kill processes, or delete spaces unless the user explicitly asks you to close idle/finished tabs.

### 5. Verify and report

Re-list the sidebar (`rex ls` / `herdr-app ls` / `herdr workspace list` / `tmux list-windows -a`) to confirm every rename and move succeeded, then print a short final summary of the updated spaces and tabs.
