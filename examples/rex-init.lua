-- Example snippet for ~/.config/rex/init.lua
-- Adds "Organize Sidebar…" to Rex's Command Palette and binds Option+Cmd+O.
--
-- Pair this with a local organizer script that accepts:
--   plan --save                         -> prints JSON { changes = [...], plan_path = "..." }
--   apply --plan <path> --select <ids>  -> applies only the ticked changes
--
-- Reload with: rex config check && rex config reload

local organize_script = (os.getenv("HOME") or "") .. "/.config/rex/organize.py"

rex.action{
  name        = "organize_sidebar",
  title       = "Neatstack: Organize Sidebar…",
  description = "Inspect all tabs, propose names for unnamed tabs, and sort them into spaces.",
  category    = "Workspace",
  keywords    = "neatstack tidy rename sort spaces tabs cleanup ai",
  run = function(ctx, args)
    local r, err = rex.exec(
      { "/usr/bin/python3", organize_script, "plan", "--save" },
      { timeout = 25 }
    )
    if r == nil then error("organize_sidebar failed to start: " .. tostring(err), 0) end
    if not r.ok then error("organize_sidebar failed: " .. (r.stderr ~= "" and r.stderr or r.stdout), 0) end

    local plan, derr = rex.json.decode(r.stdout)
    if plan == nil then error("invalid plan JSON: " .. tostring(derr), 0) end

    local changes = plan.changes or {}
    if #changes == 0 then
      rex.ui.pick{
        title = "Sidebar is already organized",
        items = {
          { id = "ok", title = "Nothing to rename or move", icon = "star" },
        },
      }
      return { applied = 0 }
    end

    local items = {}
    for _, c in ipairs(changes) do
      table.insert(items, {
        id       = c.id,
        title    = c.title,
        subtitle = c.subtitle,
        detail   = c.detail,
        icon     = (c.kind == "rename") and "tag" or "folder",
        selected = true,
      })
    end

    local chosen, why = rex.ui.pick{
      title       = "Organize Sidebar (" .. tostring(#items) .. " proposed)",
      placeholder = "Untick anything to skip, then press Cmd+Return",
      multiple    = true,
      confirm     = "Apply",
      items       = items,
    }
    if chosen == nil or #chosen == 0 then
      return { cancelled = why or "empty" }
    end

    local ar, aerr = rex.exec(
      {
        "/usr/bin/python3",
        organize_script,
        "apply",
        "--plan", plan.plan_path,
        "--select", table.concat(chosen, ","),
      },
      { timeout = 20 }
    )
    if ar == nil then error("apply failed to start: " .. tostring(aerr), 0) end
    if not ar.ok then error("apply failed: " .. (ar.stderr ~= "" and ar.stderr or ar.stdout), 0) end

    return rex.json.decode(ar.stdout) or { applied = #chosen }
  end,
}

rex.bind("alt+cmd+o", "organize_sidebar")
