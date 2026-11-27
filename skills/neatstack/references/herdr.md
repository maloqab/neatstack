# Herdr CLI (classic) Adapter

## Terminology

- **Workspace** (`w1`) = sidebar space
- **Tab** (`w1:t1`) = tab inside a workspace
- **Pane** (`w1:p1`) = terminal pane inside a tab

Add `--machine <label-or-id>` right after `herdr` to target a saved SSH machine from `herdr machine list --json`.

## Inspect

```bash
herdr workspace list --json
herdr tab list --workspace <workspace-id> --json
herdr pane list --workspace <workspace-id> --json
herdr agent list --json
herdr pane process-info --pane <pane-id> --json
herdr pane read --pane <pane-id> --source recent --lines 60 --format text
```

## Organize (non-destructive)

1. **Rename a workspace, tab, or pane:**
   ```bash
   herdr workspace rename <workspace-id> "<New Workspace Name>"
   herdr tab rename <tab-id> "<New Tab Name>"
   herdr pane rename <pane-id> "<New Pane Name>"
   ```

2. **Create a new workspace:**
   ```bash
   herdr workspace create --label "<Workspace Name>"
   ```

3. **Move a live pane into another workspace (as a new tab, without stealing focus):**
   ```bash
   herdr pane move <pane-id> --workspace <target-workspace-id> --new-tab --tab-label "<Tab Name>" --no-focus
   ```
   Or create a new workspace in one step:
   ```bash
   herdr pane move <pane-id> --new-workspace --label "<Workspace Name>" --tab-label "<Tab Name>" --no-focus
   ```

## Notes

- Moving a pane to another workspace assigns it a **new** workspace-qualified pane ID (returned in `.result.move_result.pane.pane_id`). Always re-read IDs after a move.
- Never pass `--current` when organizing multiple panes — always use explicit IDs from `workspace list` / `tab list` / `pane list`.
- Never close workspaces, tabs, or panes unless explicitly requested.
