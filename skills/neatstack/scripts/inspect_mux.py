#!/usr/bin/env python3
"""Read-only inspector for Rex, Herdr App + hc, classic Herdr, and tmux.

Outputs a normalized JSON inventory of spaces/sessions, tabs/windows, panes/blocks,
running processes, working directories, and cleaned terminal screen tails.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
from typing import Any

DEFAULT_LABEL_PATTERNS = [
    re.compile(r"^Window [0-9a-fA-F]{6,}$"),
    re.compile(r"^(shell|zsh|bash|fish|sh|terminal|untitled|new tab|node|python3?)$", re.IGNORECASE),
    re.compile(r"^(tab|window)\s*\d+$", re.IGNORECASE),
    re.compile(r"^\d+$"),
]

# Raw lowercase slug/kebab/snake or single unspaced lowercase names (e.g. "my-repo-session")
SLUG_LABEL_RE = re.compile(r"^[a-z0-9]+(?:[-_./][a-z0-9]+)+$|^[a-z][a-z0-9]{2,}$")

NOISE_LINE_PATTERNS = [
    re.compile(r"^[─━═\-_•·\s]{4,}$"),
    re.compile(r"^[▄▀█▌▐░▒▓\s]{3,}"),
    re.compile(r"^Last login:"),
    re.compile(r"^\? for shortcuts\b"),
    re.compile(r"^esc to (cancel|dismiss)\b"),
    re.compile(r"^└ Tip:"),
    re.compile(r"^>$"),
]


def run_cmd(cmd: list[str], *, timeout: int = 10) -> str:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip()
        raise RuntimeError(detail or f"exit {proc.returncode}: {' '.join(cmd)}")
    return proc.stdout


def is_default_label(label: str | None) -> bool:
    s = (label or "").strip()
    if not s:
        return True
    if any(p.match(s) for p in DEFAULT_LABEL_PATTERNS):
        return True
    if s == s.lower() and SLUG_LABEL_RE.match(s):
        return True
    return False


def clean_lines(raw: str, max_lines: int = 36) -> list[str]:
    out: list[str] = []
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if any(p.search(s) for p in NOISE_LINE_PATTERNS):
            continue
        if len(s) > 160:
            s = s[:157] + "..."
        out.append(s)
    if len(out) <= max_lines:
        return out
    return out[:10] + ["[...]"] + out[-(max_lines - 10) :]


def _inspect_rex_block(base: list[str], sid: str, blk: dict[str, Any]) -> dict[str, Any]:
    bid = blk["block_id"]
    proc_info: dict[str, Any] = {}
    status_info: dict[str, Any] = {}
    title_info: dict[str, Any] = {}
    lines: list[str] = []
    for key, method in (("proc", "process"), ("status", "program_status"), ("title", "title")):
        try:
            val = json.loads(run_cmd(base + ["block", "call", "-s", sid, "-b", bid, method], timeout=5))
            if key == "proc":
                proc_info = val
            elif key == "status":
                status_info = val
            else:
                title_info = val
        except Exception:
            pass
    try:
        lines = clean_lines(run_cmd(base + ["capture", "-s", sid, "-b", bid, "--trim"], timeout=5))
    except Exception:
        pass

    fg = proc_info.get("foreground") or {}
    records = status_info.get("records") or []
    latest = records[-1] if records else {}
    return {
        "id": bid,
        "program": fg.get("name") or blk.get("label") or "",
        "cwd": fg.get("cwd") or "",
        "title": (title_info.get("title") or "").strip(),
        "status": {
            "state": latest.get("state") or "",
            "msg": (latest.get("msg") or "")[:200],
        },
        "screen_lines": lines,
    }


def inspect_rex(host: str | None) -> dict[str, Any]:
    base = ["rex"] + (["-S", host] if host else [])
    ls_out = json.loads(run_cmd(base + ["ls", "--json"]))
    raw_sessions = ls_out.get("sessions", [])

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        view_futs = {
            sess["session_id"]: pool.submit(
                lambda sid=sess["session_id"]: json.loads(run_cmd(base + ["session", "inspect", sid, "--json"]))
            )
            for sess in raw_sessions
        }
        views = {sid: fut.result() for sid, fut in view_futs.items()}

        block_futs: dict[tuple[str, str, str], concurrent.futures.Future[dict[str, Any]]] = {}
        for sess in raw_sessions:
            sid = sess["session_id"]
            for win in views[sid].get("windows", []):
                wid = win["window_id"]
                for layer in win.get("layers", []):
                    for blk in layer.get("blocks", []):
                        bid = blk["block_id"]
                        block_futs[(sid, wid, bid)] = pool.submit(_inspect_rex_block, base, sid, blk)

        spaces: list[dict[str, Any]] = []
        for sess in raw_sessions:
            sid = sess["session_id"]
            tabs: list[dict[str, Any]] = []
            for win in views[sid].get("windows", []):
                wid = win["window_id"]
                wlabel = win.get("label", "")
                panes = [
                    block_futs[(sid, wid, blk["block_id"])].result()
                    for layer in win.get("layers", [])
                    for blk in layer.get("blocks", [])
                ]
                tabs.append(
                    {
                        "id": wid,
                        "label": wlabel,
                        "is_default_label": is_default_label(wlabel),
                        "panes": panes,
                    }
                )
            spaces.append({"id": sid, "label": sess.get("label", ""), "tabs": tabs})

    return {"mux": "rex", "host": host or "local", "spaces": spaces}


def inspect_herdr_app() -> dict[str, Any]:
    app_ls = ""
    if shutil.which("herdr-app"):
        try:
            app_ls = run_cmd(["herdr-app", "ls"], timeout=5)
        except Exception as exc:
            app_ls = f"(herdr-app ls unavailable: {exc})"

    terminals: list[dict[str, Any]] = []
    if shutil.which("hc"):
        try:
            raw_ls = json.loads(run_cmd(["hc", "ls", "--json"], timeout=5))
            items = raw_ls if isinstance(raw_ls, list) else raw_ls.get("terminals", [])
            for t in items:
                tid = t.get("id") or t.get("name") or ""
                if not tid:
                    continue
                detail: dict[str, Any] = {}
                lines: list[str] = []
                try:
                    detail = json.loads(run_cmd(["hc", "get", tid, "--json"], timeout=5))
                except Exception:
                    pass
                try:
                    lines = clean_lines(run_cmd(["hc", "read", "--lines", "60", tid], timeout=5))
                except Exception:
                    pass
                terminals.append(
                    {
                        "id": tid,
                        "name": t.get("name") or "",
                        "labels": detail.get("labels") or t.get("labels") or {},
                        "cwd": (detail.get("foreground") or {}).get("cwd") or t.get("cwd") or "",
                        "status": detail.get("status") or t.get("status") or "",
                        "screen_lines": lines,
                    }
                )
        except Exception as exc:
            return {"mux": "herdr-app", "herdr_app_ls": app_ls, "error": str(exc), "terminals": []}

    return {
        "mux": "herdr-app",
        "herdr_app_ls": app_ls,
        "terminals": terminals,
    }


def inspect_herdr(host: str | None) -> dict[str, Any]:
    base = ["herdr"] + (["--machine", host] if host else [])
    ws_data = json.loads(run_cmd(base + ["workspace", "list", "--json"]))
    workspaces = ws_data.get("result", ws_data)
    if isinstance(workspaces, dict):
        workspaces = workspaces.get("workspaces", [])

    spaces: list[dict[str, Any]] = []
    for w in workspaces:
        wid = w.get("workspace_id") or w.get("id")
        if not wid:
            continue
        t_data = json.loads(run_cmd(base + ["tab", "list", "--workspace", wid, "--json"]))
        t_list = t_data.get("result", t_data)
        if isinstance(t_list, dict):
            t_list = t_list.get("tabs", [])

        p_data = json.loads(run_cmd(base + ["pane", "list", "--workspace", wid, "--json"]))
        p_list = p_data.get("result", p_data)
        if isinstance(p_list, dict):
            p_list = p_list.get("panes", [])

        panes_by_tab: dict[str, list[dict[str, Any]]] = {}
        for p in p_list:
            pid = p.get("pane_id") or p.get("id")
            tid = p.get("tab_id") or ""
            lines: list[str] = []
            if pid:
                try:
                    lines = clean_lines(
                        run_cmd(base + ["pane", "read", "--pane", pid, "--source", "recent", "--lines", "60", "--format", "text"], timeout=5)
                    )
                except Exception:
                    pass
            panes_by_tab.setdefault(tid, []).append(
                {
                    "id": pid,
                    "label": p.get("label") or "",
                    "cwd": p.get("cwd") or "",
                    "agent": p.get("agent") or {},
                    "screen_lines": lines,
                }
            )

        tabs = []
        for t in t_list:
            tid = t.get("tab_id") or t.get("id")
            tlabel = t.get("label") or ""
            tabs.append(
                {
                    "id": tid,
                    "label": tlabel,
                    "is_default_label": is_default_label(tlabel),
                    "panes": panes_by_tab.get(tid, []),
                }
            )
        spaces.append({"id": wid, "label": w.get("label") or "", "tabs": tabs})

    return {"mux": "herdr", "host": host or "local", "spaces": spaces}


def inspect_tmux() -> dict[str, Any]:
    raw_panes = run_cmd(
        ["tmux", "list-panes", "-a", "-F", "#{session_id}\t#{session_name}\t#{window_id}\t#{window_name}\t#{pane_id}\t#{pane_current_command}\t#{pane_current_path}\t#{pane_title}"]
    )
    spaces_map: dict[str, dict[str, Any]] = {}
    for row in raw_panes.splitlines():
        parts = row.split("\t")
        if len(parts) < 8:
            continue
        sid, sname, wid, wname, pid, cmd, cwd, title = parts[:8]
        space = spaces_map.setdefault(sid, {"id": sid, "label": sname, "tabs": {}})
        tab = space["tabs"].setdefault(
            wid,
            {"id": wid, "label": wname, "is_default_label": is_default_label(wname), "panes": []},
        )
        lines: list[str] = []
        try:
            lines = clean_lines(run_cmd(["tmux", "capture-pane", "-t", pid, "-p", "-S", "-60"], timeout=5))
        except Exception:
            pass
        tab["panes"].append(
            {
                "id": pid,
                "program": cmd,
                "cwd": cwd,
                "title": title,
                "screen_lines": lines,
            }
        )

    spaces = []
    for sp in spaces_map.values():
        spaces.append({"id": sp["id"], "label": sp["label"], "tabs": list(sp["tabs"].values())})
    return {"mux": "tmux", "spaces": spaces}


def detect_mux() -> str:
    if os.environ.get("REX_BLOCK"):
        return "rex"
    if os.environ.get("HC_TERMINAL_ID"):
        return "herdr-app"
    if os.environ.get("HERDR_PANE_ID"):
        return "herdr"
    if os.environ.get("TMUX"):
        return "tmux"

    # Probe running servers if env vars are absent
    if shutil.which("rex"):
        try:
            run_cmd(["rex", "ls", "--json"], timeout=3)
            return "rex"
        except Exception:
            pass
    if shutil.which("herdr-app") or shutil.which("hc"):
        try:
            run_cmd(["hc", "ls", "--json"], timeout=3)
            return "herdr-app"
        except Exception:
            pass
    if shutil.which("herdr"):
        try:
            run_cmd(["herdr", "workspace", "list", "--json"], timeout=3)
            return "herdr"
        except Exception:
            pass
    if shutil.which("tmux"):
        try:
            run_cmd(["tmux", "list-sessions"], timeout=3)
            return "tmux"
        except Exception:
            pass

    raise RuntimeError("No supported running multiplexer detected (tried rex, herdr-app/hc, herdr, tmux).")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect open spaces, tabs, and panes across terminal multiplexers.")
    parser.add_argument(
        "--mux",
        choices=["auto", "rex", "herdr-app", "herdr", "tmux"],
        default="auto",
        help="Target multiplexer (default: auto-detect)",
    )
    parser.add_argument("--host", default=None, help="Remote host/machine label (rex -S / herdr --machine)")
    args = parser.parse_args()

    try:
        mux = detect_mux() if args.mux == "auto" else args.mux
        if mux == "rex":
            result = inspect_rex(args.host)
        elif mux == "herdr-app":
            result = inspect_herdr_app()
        elif mux == "herdr":
            result = inspect_herdr(args.host)
        else:
            result = inspect_tmux()
        print(json.dumps(result, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
