# neatstack

An agent skill that names unnamed terminal tabs and groups them into clean spaces without stopping running processes.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/overview-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/overview-light.svg">
  <img alt="neatstack turning unnamed multiplexer tabs into labeled spaces without killing processes" src="./assets/overview-light.svg" width="100%">
</picture>

When you run several coding agents in parallel (Claude Code, Codex, OpenCode, Antigravity), your sidebar fills up with tabs called `Window 4466161e`, `Tab 3`, or `zsh` stacked inside whichever space was open first.

With `neatstack` installed, tell your agent `/neatstack` (or "organize my Rex tabs"). It inspects each tab's working directory, running process, status, and recent terminal output, shows you a preview table, and renames and groups tabs without closing panes or interrupting live sessions.

## Install

Copy `skills/neatstack` into your agent's skills directory:

```bash
git clone https://github.com/maloqab/neatstack.git
cd neatstack

# Standard agent skills path (Codex, OpenCode, Antigravity, etc.)
mkdir -p ~/.agents/skills
cp -R skills/neatstack ~/.agents/skills/neatstack

# Claude Code
mkdir -p ~/.claude/skills
cp -R skills/neatstack ~/.claude/skills/neatstack
```

### Native Rex hotkey (optional)

Rex supports custom Lua actions in `~/.config/rex/init.lua` with native multi-select confirmation (`rex.ui.pick`). See [`examples/rex-init.lua`](examples/rex-init.lua) and [`skills/neatstack/references/rex.md`](skills/neatstack/references/rex.md) to bind a single-keystroke organizer inside Rex.

## Supported multiplexers

| Multiplexer | Hierarchy | Inspect | Rename | Move live tabs |
| --- | --- | --- | --- | --- |
| **Rex** (`rex`) | Sessions -> Windows -> Blocks | `rex ls`, `session inspect`, `block call`, `capture` | `rex window rename`, `rex session rename` | `rex window move --to` |
| **Herdr App + Core** (`herdr-app` + `hc`) | Spaces -> Tabs -> Panes | `herdr-app ls`, `hc ls`, `hc get`, `hc read` | `herdr-app do space.rename` / `tab.rename`, `hc label` | `tab.move`, `space.move`, `space.new` |
| **Herdr CLI** (`herdr`) | Workspaces -> Tabs -> Panes | `herdr workspace/tab/pane list`, `pane read`, `agent list` | `herdr workspace/tab/pane rename` | `herdr pane move --workspace` |
| **tmux** (`tmux`) | Sessions -> Windows -> Panes | `tmux list-sessions/windows/panes`, `capture-pane` | `tmux rename-session`, `tmux rename-window` | `tmux move-window -s ... -t ...:` |
| **Other terminals** | Discovered via CLI/API | Screen capture, cwd, process inspection | Keeps custom names; renames defaults only | Groups by project or domain |

## Guardrails

- Never closes, kills, or restarts a tab, pane, or space.
- Only renames generic defaults (`Window <hex>`, `shell`, `zsh`, `Tab 1`) unless you ask to rename everything.
- Leaves idle or empty shell prompts untouched instead of inventing names.
- Shows a Before -> After preview table before making changes unless you ask it to apply immediately.

## License

[MIT](LICENSE)
