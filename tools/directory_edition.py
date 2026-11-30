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
    ("skills/contacts/references/contacts-schema.md", " Run Python the way `../application-tracker/references/tracker-schema.md` says (which Python to use, and what to do if the shell can't see the folder). Through the file tools, copy every file the import reads: `Connections.csv`, the tracker, the profile, and `contacts.csv` if the folder has one. Without `contacts.csv` in the copy, the import would start a new one, and writing that back would replace the user's. A long export may need more than one file-tool read; check the copy has every line before you run it.", ""),
    ("skills/job-search-setup/SKILL.md", """3. In Codex, check once that Python works (`python3 --version`, then `python --version`, then `py -3 --version` on Windows), and treat an error like "The file cannot be accessed by the system" as no Python there (it's a Microsoft Store shortcut), then try the next one: the tracker and contacts need it. If none prints a version, tell the user before the first tracker change: on a Mac, run `xcode-select --install` or install Python from python.org; on Windows, install it from python.org or the Microsoft Store. Until then, list tracker changes in your reply so they can be added once Python works.""",
     "3. Nothing to install: the tracker and contacts are plain CSV files you change with your file tools, as `application-tracker` says."),
    ("skills/evaluate-role/references/scoring-rubric.md", """ If you compute it in code, use `Decimal(str(round(x, 2))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)`; Python's `round(x, 1)` gives 4.8 for 4.85.""",
     " Work it out by hand and show the math; plain rounding tools can give 4.8 for 4.85."),

    # no "save code and run it" in this edition: the CSV files are edited with Claude's own file tools
    ('skills/application-tracker/references/tracker-schema.md', "# Tracker Schema and Snippets", "# Tracker Schema and Safe Edits"),
    ('skills/application-tracker/references/tracker-schema.md', "The full definition of `job-search/job-tracker.csv`, plus Python you can adapt for safe edits. Always change the CSV through the `csv` module from the shell. Never hand-type rows.",
     "The full definition of `job-search/job-tracker.csv`, and how to change it safely with your own file tools (\"Editing the tracker\" below). Read the whole file first, change only what the user asked, and read it back."),
    ('skills/application-tracker/references/tracker-schema.md', "The `load` snippet below adds them the next time the file is written and fills",
     "Add them the next time you write the file (see \"Editing the tracker\") and fill"),
    ('skills/application-tracker/references/tracker-schema.md', "The save prints any it filled. Nothing else changes.", "Nothing else changes."),
    ('skills/application-tracker/references/tracker-schema.md', "Set `PM_MEANS` in the load snippet from the profile's target titles: `\"product manager\"` (the default), `\"project manager\"` or `\"program manager\"` for those fields, or `None` if the profile's target titles include more than one kind of PM role, so",
     "Read `pm` from the profile's target titles: product manager (the default), project manager or program manager for those fields, or leave `pm` as it is if the profile's target titles include more than one kind of PM role, so"),
    ('skills/application-tracker/references/tracker-schema.md', "run the update with `role = \"\"` and `confirmed_row = True` (`None` would also match the company's finished rows) and name",
     "update that open row (never one of the company's finished rows) and name"),
    ('skills/application-tracker/references/tracker-schema.md', "The snippets print CHECK FIRST with those rows.", "Show those rows first."),
    ('skills/application-tracker/references/tracker-schema.md', "Run the rejection snippet with `include_prospects = True` and `role` set to that row's title, so it isn't asked about again.",
     "Update that row, so it isn't asked about again."),
    ('skills/application-tracker/references/tracker-schema.md', "add it as rejected with the snippet below.", "add it as rejected (\"Record a role that isn't tracked, as rejected\" below)."),
    ('skills/contacts/references/contacts-schema.md', "Change it through the snippets below, run from the shell, never by hand and never with CSV code of your own.",
     "Change it with your own file tools as the steps below say: read the whole file, change only what's asked, write it all back, and read it back."),
    ('skills/find-jobs/references/scan-history.md', "Set `PM_MEANS` the way the tracker's load snippet says, from the profile's target titles (`None` if the profile's target titles include more than one kind of PM role), so the two agree.",
     "Read `pm` from the profile's target titles the way the tracker does, so the two agree."),
    ('skills/find-jobs/references/scan-history.md', "A file the snippet can't read never stops a scan", "A file that can't be read never stops a scan"),
    ('skills/application-tracker/SKILL.md', "the matching rules, and the Python snippets are in", "the matching rules, and how to edit it safely are in"),
    ('skills/application-tracker/SKILL.md', "The snippets add them on the next write", "Add them on the next write"),
    ('skills/application-tracker/SKILL.md', "**Edit with Python, never by hand.** Hand-typed CSV rows break on commas and quotes. Use the snippets (they load, change, and save the whole file in one step, and keep any columns the user added).",
     "**Edit carefully, with your file tools.** Unquoted commas and quotes break CSV rows. Follow \"Editing the tracker\" in `references/tracker-schema.md`: read the whole file, change only what's asked, keep every row and any columns the user added, and write the whole file back."),
    ('skills/application-tracker/SKILL.md', "ask the user to close it, then run the snippet again.", "ask the user to close it, then try again."),
    ('skills/application-tracker/SKILL.md', "If a snippet says the file isn't CSV UTF-8", "If the file isn't CSV UTF-8"),
    ('skills/application-tracker/SKILL.md', "the snippets convert them on the next write", "convert them on the next write"),
    ('skills/application-tracker/SKILL.md', "If a snippet says a row has more values than the header,", "If a row has more values than the header,"),
    ('skills/application-tracker/SKILL.md', "then run the snippet again.", "then make the change."),
    ('skills/application-tracker/SKILL.md', "(the snippet prints an ASK line)", ""),
    ('skills/contacts/SKILL.md', "and the import code are in", "and the import steps are in"),
    ('skills/contacts/SKILL.md', "then run the import.", "then do the import."),
    ('skills/find-jobs/SKILL.md', "Run the `seen_before` snippet on what's left", "Do the `seen_before` check on what's left"),
    ('skills/find-jobs/SKILL.md', "then run the `record` snippet on the roles you showed.", "then do `record` for the roles you showed."),
    ('skills/find-jobs/SKILL.md', " (set the snippet's `TODAY` to the conversation's date, and its `PM_MEANS` to match the tracker's)", " (use today's date from the conversation)"),
    ('skills/find-jobs/SKILL.md', "If the snippet says it can't read the file,", "If the file can't be read,"),
    ('skills/find-jobs/SKILL.md', "If the save fails, the snippet says so; mention it", "If the save fails, mention it"),
    ('skills/job-search-setup/SKILL.md', "and adapt every snippet's paths the same way.", "and adapt every path the same way."),
    ("skills/find-jobs/references/ats-feeds.md",
     "Fetch the endpoint with the host's web fetch or `curl -s` (`curl.exe -s` in Windows PowerShell, where `curl` means something else); these are plain public JSON.",
     "Fetch the endpoint with the host's web fetch tool; these are plain public JSON."),
    ("skills/evaluate-role/SKILL.md",
     "(Greenhouse, Lever, and Ashby pages usually fetch cleanly; in Codex, `curl -sL` when its network access is on)",
     "(Greenhouse, Lever, and Ashby pages usually fetch cleanly)"),
]

# applied to every Markdown file in the edition
COMMON = [
    ("Use the file tool, or Python with `encoding=\"utf-8\"` (`Set-Content -Encoding utf8` if it has to be PowerShell), and read files with `Get-Content -Encoding UTF8`.",
     "Use the file tool, which writes UTF-8."),
]

# (file, first line of the section to replace, first line after it or None for the end): replaced with a page from SRC
SECTIONS = [
    ("skills/application-tracker/references/tracker-schema.md", "## Snippets", None, "tracker-editing.md"),
    ("skills/contacts/references/contacts-schema.md", "## Import and match", None, "contacts-import.md"),
    ("skills/find-jobs/references/scan-history.md", "## The snippet", None, "scan-history-editing.md"),
]


def _section(text: str, rel: str, start: str, end, page: str) -> str:
    lines = text.split("\n")
    i = [n for n, l in enumerate(lines) if l == start]
    if len(i) != 1:
        raise SystemExit(f"directory edition: {rel}: section start matches {len(i)} lines: {start!r}")
    j = len(lines) if end is None else next(n for n in range(i[0] + 1, len(lines)) if lines[n] == end)
    new = (SRC / page).read_text(encoding="utf-8").rstrip("\n").split("\n")
    return "\n".join(lines[:i[0]] + new + ([""] + lines[j:] if end is not None else [""]))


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
    for rel, start, end, page in SECTIONS:
        out[rel] = _section(out[rel], rel, start, end, page)
    for rel in out:
        if rel.endswith(".md"):
            for old, new in COMMON:
                out[rel] = out[rel].replace(old, new)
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
