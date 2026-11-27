# Herdr App + herdr-core (`hc`) Adapter

## Terminology

- **Space** = sidebar space managed by `herdr-app`
- **Tab** = tab inside a space (`herdr-app`)
- **Terminal / Pane** = persistent terminal managed by `herdr-core` (`hc`), displayed in a pane by `herdr-app`

Do **not** launch bare `herdr-app` to inspect (that opens/raises the GUI window). Always use `herdr-app ls`, `herdr-app status`, and `herdr-app do ...`.

## Inspect

```bash
# Window topology: spaces -> tabs -> panes -> terminal IDs
herdr-app ls
herdr-app status

# Live terminals, metadata, working directories, and screen contents
hc ls --json
hc get <terminal-id> --json
hc read --lines 60 <terminal-id>
```

For remote machines registered in `hc machine ls`, terminal IDs use `<machine>/<terminal-id>` (e.g. `vps/t7`).

## Organize (non-destructive)

1. **Rename a tab:**
   ```bash
   herdr-app do tab.rename --id <tab-id> --name "<New Tab Name>"
   ```

2. **Rename a space:**
   ```bash
   herdr-app do space.rename --id <space-id> --name "<New Space Name>"
   ```

3. **Create a new space (without stealing focus):**
   ```bash
   herdr-app do space.new --name "<Space Name>" --folder <path> --focus false
   ```

4. **Reorder spaces or tabs within a space:**
   ```bash
   herdr-app do space.move --id <space-id> --index 1
   herdr-app do tab.move --id <tab-id> --index 1
   ```

5. **Attach metadata labels on underlying `hc` terminals:**
   ```bash
   hc label <terminal-id> task="<short-label>" space="<space-name>"
   ```

6. **Park or restore panes without killing running terminals (advanced):**
   - `herdr-app do terminal.park --terminal <terminal-id>` removes a terminal's pane while keeping the process running in `hc`.
   - `herdr-app do terminal.keep --terminal <terminal-id> --place tab` gives a running terminal a tab in the currently selected space.
   - Check `herdr-app commands` first to confirm whether your installed version supports direct cross-space tab moves; if not, report any cross-space moves that require `terminal.park` + `space.select` + `terminal.keep` and confirm with the user before changing focus.

## Notes

- Default tab names are numeric (`1`, `2`, ...) and default space names are derived from the first terminal's folder name.
- Check `hc get <t> --json` for `foreground.cwd` and observed agent status (`working`, `done`, `blocked`, `error`). While status is `working`/`blocked`/`error`, `hc read` returns the visible screen without sending scroll input.
- Never call `space.close`, `tab.close`, `pane.close`, or `terminal.kill` unless the user explicitly asks to close items.
