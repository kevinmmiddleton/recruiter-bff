"""The directory edition: a copy of Recruiter BFF in directory/ for Anthropic's Claude plugin directory.

The directory takes hooks, scripts, and most file types only from Verified organizations, and the repo root carries
build tools, brand sources, and evals. This edition ships only what the plugin needs at run time: the eight skills,
the manifest, the license, the icon, and its own README (tools/directory-edition/README.md). build.py writes it,
--check fails when it is stale, and --test runs lint(). Edit the sources, never directory/ itself.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "directory"
SRC = ROOT / "tools" / "directory-edition"
ICON_SRC = ROOT / "assets" / "brand" / "png" / "recruiter-bff-app-icon-1024.png"
ICON = "assets/icon.png"

# (file, old, new): text this edition says differently. Each old must still match, or the build stops.
EDITS = [
    ("skills/find-jobs/references/ats-feeds.md",
     "Fetch the endpoint with the host's web fetch or `curl -s` (`curl.exe -s` in Windows PowerShell, where `curl` means something else); these are plain public JSON.",
     "Fetch the endpoint with the host's web fetch tool; these are plain public JSON."),
    ("skills/evaluate-role/SKILL.md",
     "(Greenhouse, Lever, and Ashby pages usually fetch cleanly; in Codex, `curl -sL` when its network access is on)",
     "(Greenhouse, Lever, and Ashby pages usually fetch cleanly)"),
]


def manifest() -> str:
    d = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    d["icon"] = "./" + ICON
    return json.dumps(d, indent=2, ensure_ascii=False) + "\n"


def files() -> dict[str, str]:
    out = {".claude-plugin/plugin.json": manifest(),
           "README.md": (SRC / "README.md").read_text(encoding="utf-8"),
           "LICENSE": (ROOT / "LICENSE").read_text(encoding="utf-8")}
    for p in sorted((ROOT / "skills").rglob("*")):
        if p.is_file() and p.name != ".DS_Store":
            out["skills/" + p.relative_to(ROOT / "skills").as_posix()] = p.read_text(encoding="utf-8")
    for rel, old, new in EDITS:
        if old not in out[rel]:
            raise SystemExit(f"directory edition: {rel}: edit no longer matches; update tools/directory_edition.py")
        out[rel] = out[rel].replace(old, new)
    return out


def write() -> list[str]:
    changed = []
    want = files()
    for rel, text in want.items():
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_text(encoding="utf-8") != text:
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            changed.append(rel)
    icon = OUT / ICON
    icon.parent.mkdir(parents=True, exist_ok=True)
    if not icon.exists() or icon.read_bytes() != ICON_SRC.read_bytes():
        icon.write_bytes(ICON_SRC.read_bytes())
        changed.append(ICON)
    keep = set(want) | {ICON}
    for p in sorted(OUT.rglob("*")):
        if p.is_file() and p.relative_to(OUT).as_posix() not in keep:
            p.unlink()
            changed.append("removed " + p.relative_to(OUT).as_posix())
    return changed


def stale() -> list[str]:
    bad = [rel for rel, text in files().items()
           if not (OUT / rel).exists() or (OUT / rel).read_text(encoding="utf-8") != text]
    if not (OUT / ICON).exists() or (OUT / ICON).read_bytes() != ICON_SRC.read_bytes():
        bad.append(ICON)
    keep = set(files()) | {ICON}
    bad += [p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file() and p.relative_to(OUT).as_posix() not in keep]
    return bad


ALLOWED_EXT = {".md", ".txt", ".json", ".yaml", ".yml", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
FORBIDDEN_NAMES = {"claude.md", "agents.md", "hooks.json", ".mcp.json", ".lsp.json", "package.json", "requirements.txt",
                   "pyproject.toml"}
# install and download text the directory flags for unverified publishers
FORBIDDEN_TEXT = [
    (r"(?i)\b(npx|uvx|bunx|pipx|pip3? install|npm (install|i)\b|brew install|winget|choco install|apt(-get)? install|curl |wget )",
     "install or download command"),
    (r"(?i)\b(codex|claude) (mcp add|plugin (add|marketplace))\b|/plugin (install|marketplace add)\b", "plugin or connector install command"),
    (r"!`", "runs a shell line from a skill"),
    (r"(?i)\bhooks?\.json\b|PreToolUse", "mentions a hook"),
    ("—", "em dash"),
]


def lint() -> list[str]:
    problems = []
    paths = sorted(p for p in OUT.rglob("*") if p.is_file())
    if len(paths) > 512:
        problems.append(f"{len(paths)} files (limit 512)")
    for p in paths:
        rel = p.relative_to(OUT).as_posix()
        data = p.read_bytes()
        if not (p.suffix.lower() in ALLOWED_EXT or rel == "LICENSE"):
            problems.append(f"{rel}: file type not allowed")
        if p.name.lower() in FORBIDDEN_NAMES:
            problems.append(f"{rel}: a file name the directory refuses")
        if data.startswith(b"#!"):
            problems.append(f"{rel}: starts with #!")
        if len(data) > 256 * 1024 and p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            problems.append(f"{rel}: over 256 KiB")
        if p.suffix.lower() == ".md":
            text = data.decode("utf-8")
            for pat, why in FORBIDDEN_TEXT:
                if re.search(pat, text):
                    problems.append(f"{rel}: {why}")
    return problems
