# tmux Adapter

## Terminology

- **Session** = space / top-level group
- **Window** = tab inside a session
- **Pane** = split inside a window

## Inspect

```bash
tmux list-sessions -F '#{session_id}|#{session_name}|#{session_windows}'
tmux list-windows -a -F '#{session_name}|#{window_id}|#{window_index}|#{window_name}|#{window_active}'
tmux list-panes -a -F '#{session_name}|#{window_id}|#{pane_id}|#{pane_current_command}|#{pane_current_path}|#{pane_title}'
tmux capture-pane -t <pane-id> -p -S -60
```

## Organize (non-destructive)

1. **Rename a window (tab):**
   ```bash
   tmux rename-window -t <window-id> "<New Name>"
   ```
   Tip: if `automatic-rename` immediately overwrites the name, disable it for that window:
   ```bash
   tmux set-window-option -t <window-id> automatic-rename off
   ```

2. **Rename a session (space):**
   ```bash
   tmux rename-session -t <session-id> "<New Space Name>"
   ```

3. **Create a new detached session:**
   ```bash
   tmux new-session -d -s "<Space Name>"
   ```

4. **Move a live window to another session:**
   ```bash
   tmux move-window -s <window-id> -t "<Target Space>:"
   ```

## Notes

- Default window names in tmux are usually the foreground command (`zsh`, `bash`, `node`, `claude`, `python3`, `vim`).
- `tmux new-session -d -s "<Space Name>"` creates an initial shell window; avoid killing it unless you verify it is completely empty after moving real windows into the session.
- Never call `kill-pane`, `kill-window`, or `kill-session` unless explicitly asked.
