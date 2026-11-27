# neatstack

An agent skill for turning unnamed, sprawling terminal/agent tabs into a clean, labeled stack of spaces — without interrupting running programs or coding agents.

Works out of the box with:

| Multiplexer | Hierarchy | Inspect | Rename | Move Live Tabs Across Spaces |
| --- | --- | --- | --- | --- |
| **Rex** (`rex`) | Sessions (spaces) → Windows (tabs) → Blocks (panes) | `rex ls`, `session inspect`, `block call`, `capture` | `rex window rename`, `rex session rename` | `rex window move --to` (zero interruption) |
| **Herdr App + Core** (`herdr-app` + `hc`) | Spaces → Tabs → Panes (`hc` terminals) | `herdr-app ls`, `hc ls`, `hc get`, `hc read` | `herdr-app do space.rename` / `tab.rename`, `hc label` | Reorder via `tab.move` / `space.move`, create via `space.new` |
| **Herdr CLI** (`herdr`) | Workspaces → Tabs → Panes | `herdr workspace/tab/pane list`, `pane read`, `agent list` | `herdr workspace/tab/pane rename` | `herdr pane move --workspace` |
| **tmux** (`tmux`) | Sessions → Windows → Panes | `tmux list-sessions/windows/panes`, `capture-pane` | `tmux rename-session`, `tmux rename-window` | `tmux move-window -s ... -t ...:` |
| **Any other multiplexer / terminal** | Auto-discovered via CLI/API | Screen capture + cwd + process inspection | Preserves custom names; renames defaults only | Groups by project/domain |

## Why?

When you run multiple coding agents (Claude Code, Codex, Antigravity, OpenCode, etc.) in parallel, your sidebar quickly fills up with tabs named `Window 4466161e`, `Tab 3`, or `zsh` — all dumped inside whichever space you happened to open first.

Ask any agent equipped with `neatstack`:

> "/neatstack" / "Organize my Rex tabs" / "Name my unnamed Herdr tabs and group them into spaces"

The agent inspects every open tab's working directory, running process, status, and recent terminal output, proposes clean names and space groupings, and applies them safely — **never closing panes, killing processes, or overwriting names you intentionally set**.

## Installation

### Claude Code / Codex / OpenCode / Antigravity / Hermes

Copy or symlink `skills/neatstack` into your agent's skills directory:

```bash
# Generic standard location (~/.agents/skills)
mkdir -p ~/.agents/skills
cp -R skills/neatstack ~/.agents/skills/neatstack

# Claude Code
mkdir -p ~/.claude/skills
cp -R skills/neatstack ~/.claude/skills/neatstack
```

### Optional: Native Rex Hotkey & Command Palette Action

Rex supports custom Lua actions in `~/.config/rex/init.lua` with native multi-select confirmation (`rex.ui.pick`). See [`examples/rex-init.lua`](examples/rex-init.lua) and [`skills/neatstack/references/rex.md`](skills/neatstack/references/rex.md) for wiring up a single-keystroke sidebar organizer directly inside Rex.

## Safety Guarantees

- **Non-destructive:** Never closes, kills, or restarts any tab, pane, or space.
- **Respects user intent:** Only renames default/generic labels (`Window <hex>`, `shell`, `zsh`, `Tab 1`, etc.) unless the user explicitly asks to rename everything.
- **Skips blank tabs:** Fresh or empty prompts with no task yet are left untouched rather than given made-up names.
- **Preview by default:** Shows a concise Before → After table before applying changes, unless the user explicitly asks to apply immediately.

## License

MIT
