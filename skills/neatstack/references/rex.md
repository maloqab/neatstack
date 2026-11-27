# Rex Adapter

## Terminology

- **Space** (sidebar group) = Rex **session**
- **Tab** = Rex **window**
- **Pane** = Rex **block**

Add `-S <host-label>` right after `rex` to target a remote host listed by `rex hosts --json`.

## Inspect

```bash
rex ls --json
rex session inspect <session-id> --json
rex block call -s <session-id> -b <block-id> process
rex block call -s <session-id> -b <block-id> pwd
rex block call -s <session-id> -b <block-id> title
rex block call -s <session-id> -b <block-id> program_status
rex capture -s <session-id> -b <block-id> --trim
```

## Organize (non-destructive)

1. **Rename a tab (window):**
   ```bash
   rex window rename -s <session-id> <window-id> "<New Label>"
   ```

2. **Create a new empty space (session) without spawning an extra placeholder shell tab:**
   ```bash
   rex api call session.create '{"label":"<Space Name>"}'
   ```
   Returns `{"session_id": "session:..."}`.

3. **Move a live tab to another space (keeps processes and scrollback intact):**
   ```bash
   rex window move -s <from-session-id> <window-id> --to <to-session-id>
   ```
   Optional: add `--focus` to focus it in the destination space, or `--before <win>` / `--after <win>` / `--index N` to control ordering.

4. **Rename or reorder a space (session):**
   ```bash
   rex session rename <session-id> "<New Space Name>"
   rex session move <session-id> --index 1
   ```

## Notes

- Default tab names look like `Window 4466161e` (8 hex chars from the window UUID).
- Moving a window keeps its `window_id`, `block_id`s, running processes, and scrollback, though an already-running process keeps its initial `REX_SESSION` env var.
- Always rename a window before moving it (or use the new `session_id` afterward).
- Never pass a bare session label when two sessions could share a prefix — prefer full `session:...` and `window:...` IDs from JSON output.
