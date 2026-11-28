-- Example snippet for ~/.config/rex/init.lua
-- Adds "Organize Sidebar…" to Rex's Command Palette and binds Option+Cmd+O.
--
-- Pair this with a local organizer script that accepts:
--   plan --save                         -> prints JSON { changes = [...], plan_path = "..." }
--   apply --plan <path> --select <ids>  -> applies only the ticked changes
--
-- Reload with: rex config check && rex config reload

local organize_script = (os.getenv("HOME") or "") .. "/.config/rex/organize.py"

local function format_exec_error(label, r, err, timeout_s)
  if r == nil then
    return label .. " failed to start: " .. tostring(err)
  end
  local detail = (r.stderr and r.stderr ~= "" and r.stderr)
    or (r.stdout and r.stdout ~= "" and r.stdout)
    or nil
  if detail then
    return label .. " failed: " .. detail
  end
  if r.timed_out then
    return label .. " timed out after " .. tostring(timeout_s) .. "s"
  end
  local code = r.code or r.exit_code or r.status
  if code ~= nil then
    return label .. " failed (exit " .. tostring(code) .. ", no output - likely timed out after " .. tostring(timeout_s) .. "s)"
  end
  return label .. " timed out after " .. tostring(timeout_s) .. "s"
end

rex.action{
  name        = "organize_sidebar",
  title       = "Neatstack: Organize Sidebar…",
  description = "Inspect all tabs, propose names for unnamed tabs, and sort them into spaces.",
  category    = "Workspace",
  keywords    = "neatstack tidy rename sort spaces tabs cleanup ai",
  run = function(ctx, args)
    local plan_timeout = 60
    local r, err = rex.exec(
      { "/usr/bin/python3", organize_script, "plan", "--save" },
      { timeout = plan_timeout }
    )
    if r == nil or not r.ok then
      error(format_exec_error("organize_sidebar", r, err, plan_timeout), 0)
    end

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

    local apply_timeout = 30
    local ar, aerr = rex.exec(
      {
        "/usr/bin/python3",
        organize_script,
        "apply",
        "--plan", plan.plan_path,
        "--select", table.concat(chosen, ","),
      },
      { timeout = apply_timeout }
    )
    if ar == nil or not ar.ok then
      error(format_exec_error("apply", ar, aerr, apply_timeout), 0)
    end

    return rex.json.decode(ar.stdout) or { applied = #chosen }
  end,
}

rex.bind("alt+cmd+o", "organize_sidebar")
