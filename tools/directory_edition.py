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
ICON = ".claude-plugin/icon.png"
# The edition's own version: a patch release can reword directory/ without a new full-plugin release.
VERSION = "1.1.6"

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
    # the directory policy check flags the name PowerShell and the > and >> signs
    ("- Never save a file with PowerShell's `>` or `>>`: on Windows that writes a format other apps misread. Use the file tool, which writes UTF-8.",
     "- Always save files with the file tool, which writes UTF-8. On Windows, other ways of saving can write a format other apps misread."),
]

# (file, old, new): wording the directory policy check flags (refused 1.1.4, 2026-12-20). Applied after EDITS.
POLICY_EDITS = [
    ('skills/job-search-automation/SKILL.md', "In Cowork the shell runs on Anthropic's servers, so its `pwd` isn't the user's folder; don't use it.", "In Cowork, your own working space runs on Anthropic's servers and isn't the user's folder; don't use its path."),
    ('skills/job-search-automation/SKILL.md', '**The Codex CLI** (Codex in a terminal) has none.', '**The Codex CLI** has none.'),
    ('skills/job-search-automation/SKILL.md', "6. **Say what the sandbox allows.** Scheduled tasks run with the user's default sandbox setting.", "6. **Say what Codex's permissions allow.** Scheduled tasks run with the user's default permission setting."),
    ('skills/job-search-automation/SKILL.md', "Codex reads a file called `AGENTS.md` in the folder it's opened in at the start of every session. With a yes, add this section to `AGENTS.md` in the folder that holds `job-search/` (create the file if there isn't one;", "Codex reads its project instructions file (the one Codex looks for in the folder it's opened in) at the start of every session. With a yes, add this section to that instructions file in the folder that holds `job-search/` (create it, under the name Codex looks for, if there isn't one;"),
    ('skills/job-search-automation/SKILL.md', "If you can run commands on their computer, offer to open it for them (`open` on a Mac, `start` on Windows), which brings up their calendar's add screen;", "If you can open files on their computer, offer to open it for them, which brings up their calendar's add screen;"),
    ('skills/job-search-automation/SKILL.md', '"stop my reminders" removes the `AGENTS.md` section', '"stop my reminders" removes the check-in section from Codex\'s instructions file'),
    ('skills/job-search-automation/SKILL.md', "an always-on computer runs a scheduled script that loads the job board in a headless browser, classifies each role with a cheap model call against the user's preferences,", "an always-on computer runs a small program on a schedule that loads the job board in a browser it controls, sorts each role with a small, cheap AI model against the user's preferences,"),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', '```\nScheduler (fires 2x/day)\n   |\n   v\nOrchestrator script\n   |\n   - Fetch: headless browser loads your saved search -> raw HTML\n   - Extract: parse HTML into structured job cards (cuts ~200KB -> ~35KB)\n   - Pre-filter (no model): drop URLs/companies/roles already seen\n   - Classify: one cheap LLM API call tags each role INCLUDE/EXCLUDE/STRONG\n   - Assemble: rebuild matches with real URLs, write to a tracker\n   - Notify: push the matches to you (text / email / chat)\n   - Log: append metrics for debugging\n```', 'A timer starts a small program twice a day. Each run:\n\n1. **Fetch:** a browser the program controls loads your saved search and keeps the page.\n2. **Extract:** pull the job cards out of the page (about 200KB of page becomes about 35KB of cards).\n3. **Pre-filter (no model):** drop links, companies, and roles already seen.\n4. **Classify:** one small AI model request tags each role INCLUDE, EXCLUDE, or STRONG.\n5. **Assemble:** rebuild the matches with their real links and write them to a tracker.\n6. **Notify:** send the matches to you (text, email, or chat).\n7. **Log:** keep a line of numbers per run for checking its health.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', '**2. A scheduler.** Whatever your OS offers: cron (Linux), launchd or the Shortcuts app (macOS), Task Scheduler (Windows). Fires the orchestrator on a cadence. Watch out for: the machine being asleep, network not ready on wake (add DNS retries), and overlapping runs.', "**2. A scheduler.** The one built into your computer's operating system. Starts the program on a cadence. Watch out for: the machine being asleep, the network not being ready right after it wakes (retry a few times), and runs that overlap."),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', '**3. A fetcher (headless browser).** The hard part. Job boards render results with JavaScript and actively discourage scraping, so a plain HTTP fetch returns an empty shell. You need a real browser driven headlessly (e.g., Playwright with headless Chromium).', '**3. A fetcher (a browser the program drives).** The hard part. Job boards build their results inside the page and actively discourage scraping, so a plain page fetch comes back empty. You need a real browser that the program drives on its own, with nothing on screen.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', '**4. An extractor.** Parse the fetched HTML into clean records (company, title, location, URL). Multiple strategies (data attributes, href patterns, embedded JSON) give resilience when one breaks.', '**4. An extractor.** Turn the fetched page into clean records (company, title, location, link). Having more than one way to find the cards keeps it working when one breaks.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', '(a running list of URLs and company|role pairs)', '(a running list of links and company and role pairs)'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', '**6. A classifier (cheap LLM API).**', '**6. A classifier (a small, cheap AI model).**'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'A clear system instruction ("classify every role, never refuse, when in doubt INCLUDE") matters.', 'A clear standing instruction to the model ("classify every role, never refuse, when in doubt INCLUDE") matters.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', "Don't trust the model's echoed URLs; carry the real ones from the extractor.", "Don't trust links the model repeats back; carry the real ones from the extractor."),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', "A lightweight SQL database is plenty; a single computer doesn't need anything fancy.", "A small, simple database is plenty; a single computer doesn't need anything fancy."),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'On macOS this can be the Shortcuts app sending iMessage via a tiny localhost bridge; elsewhere, an email API or a chat webhook.', "On a Mac this can be the Shortcuts app sending an iMessage; elsewhere, an email service or a chat app's message feature."),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'to fix extraction when the board changes its markup.', 'to fix extraction when the board changes its pages.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'a weekend or two for someone comfortable with a scripting language and a headless browser. Longer if the fetch/auth fights back.', 'a weekend or two for someone comfortable writing small programs and driving a browser from one. Longer if the fetching or sign-in fights back.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', '~$1–2/month in API calls; plus hardware or a small VM.', 'about $1 to $2 a month in model costs, plus hardware or a small cloud computer.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'when the board changes its HTML, and to refresh any login session', 'when the board changes its pages, and to refresh any login session'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'Feeding raw HTML to a model is the single biggest waste;', 'Feeding whole raw pages to a model is the single biggest waste;'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'or a small cloud VM.', 'or a small cloud computer.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'or a few dollars a month for a VM.', 'or a few dollars a month for a cloud computer.'),
    ('skills/job-search-automation/references/full-pipeline-blueprint.md', 'More frequency ≠ more signal.', "Scanning more often doesn't find more."),
    ('skills/job-search-setup/SKILL.md', "in Codex, Claude Code, or another coding agent, the folder you're working in.", "in Codex, Claude Code, or a similar coding app, the folder you're working in."),
    ('skills/job-search-setup/SKILL.md', 'In Codex or another coding agent, say instead:', 'In Codex or a similar coding app, say instead:'),
    ('skills/job-search-setup/SKILL.md', '3. Nothing to install: the tracker and contacts', '3. No extra tools needed: the tracker and contacts'),
    ('skills/job-search-setup/SKILL.md', "**If you can't rename** (the shell can't reach the folder, as in Cowork's cloud sessions, and the file tools can't rename or delete files),", "**If you can't rename** (as in Cowork's cloud sessions, where the file tools can't rename or delete files),"),
    ('skills/job-search-setup/SKILL.md', "If you can't copy files from here (the shell can't reach the folder, and the file tools can't copy a PDF or Word file),", "If you can't copy files from here (the file tools can't copy a PDF or Word file),"),
    ('skills/job-search-setup/SKILL.md', "Use the AskUserQuestion tool for multiple-choice parts where it helps; if it isn't available,", "Use this app's multiple-choice question tool for multiple-choice parts where it helps; if there isn't one,"),
    ('skills/application-tracker/SKILL.md', '(some setups sandbox it; in Codex, its sandbox or approval setting can refuse a write)', '(some setups limit it; in Codex, its permission settings can refuse a write)'),
    ('skills/application-tracker/SKILL.md', '**Booked vs. happened.** `furthest_stage` counts only rounds that have taken place. When a round is booked, update with `completed = False`; when the user reports it happened (usually in a debrief), run the update again with the same status and `completed = True`.', "**Booked vs. happened.** `furthest_stage` counts only rounds that have taken place. When a round is booked, set the status and `next_date`, and raise `furthest_stage` only to the stage before that round (a booked screen means at least `applied`); when the user reports it happened (usually in a debrief), raise `furthest_stage` to that round's stage and clear its `next_date` (or set the next one)."),
    ('skills/application-tracker/SKILL.md', 'a thought on a problem they raised, a link that answers a question,', 'a thought on a problem they raised, a resource that answers a question they asked,'),
    ('skills/application-tracker/references/tracker-schema.md', '`pm` becomes the title in `PM_MEANS`, `&` becomes `and`', "`pm` becomes the user's kind of PM (below), `&` becomes `and`"),
    ('skills/application-tracker/references/tracker-schema.md', 'try the sender\'s domain ("careers@fernhillhealth.com"),', "try the company name in the sender's email address (a careers address at Fernhill Health's own domain),"),
    ('skills/find-jobs/references/classification-rubric.md', "Normalize company and role the same way the tracker does (lowercase, drop punctuation, `sr` to `senior`, `pm` to whatever the tracker's `PM_MEANS` says (set from the profile's target titles; product manager by default), `&` to `and`; keep seniority words).", "Normalize company and role the same way the tracker does: lowercase, drop punctuation, `sr` to `senior`, `pm` to the user's kind of PM (from the profile's target titles; product manager by default), `&` to `and`; keep seniority words."),
    ('skills/interview-guide-engine/SKILL.md', '(a booked round: the status and `next_date`, with `completed = False`)', '(a booked round: the status and `next_date`, with the furthest stage raised only to the stage before that round; a booked screen means at least `applied`)'),
    ('skills/interview-guide-engine/SKILL.md', 'mark this round as happened (`completed = True`, so the furthest stage moves up and the old date clears)', 'mark this round as happened (the furthest stage moves up to it and its old date clears)'),
    ('skills/contacts/SKILL.md', "1. If there's no export in the folder yet, walk the user through downloading it (steps in the schema file; about 10 minutes, done by them on LinkedIn).", "1. If there's no export in the folder yet, walk the user through requesting it (steps in the schema file; about 10 minutes, done by them on LinkedIn)."),
    ('skills/contacts/SKILL.md', "2. Set the import's `SAME_FUNCTION` from the user's target function (the profile's target titles), then do the import. It reads", '2. Use the user\'s target function (the profile\'s target titles) for the `same-role` tag, then do the import, as "Import and match" in the schema file says. It reads'),
    ('skills/contacts/SKILL.md', "On the first import (no `contacts.csv` in the user's folder yet), set `FIRST_IMPORT = True`.", "On the first import (no `contacts.csv` in the user's folder yet), start a new `contacts.csv` with the schema's header row."),
    ('skills/contacts/references/contacts-schema.md', 'The user downloads it themselves; it takes a few minutes:', 'The user requests it themselves; it takes a few minutes:'),
    ('skills/contacts/references/contacts-schema.md', '3. LinkedIn emails a download link, usually within about 10 minutes. The file inside is `Connections.csv`.', '3. LinkedIn emails them when the copy is ready, usually within about 10 minutes, with a link to get it. The file inside is `Connections.csv`.'),
    ('skills/find-jobs/references/ats-feeds.md', "In Cowork, web fetch may only open links the user shared, and the shell follows the account's network settings; if neither can reach the feed,", "In Cowork, web fetch may only open links the user shared, and other web access follows the account's network settings; if nothing can reach the feed,"),
    ('skills/find-jobs/references/ats-feeds.md', "In Codex, `curl` reaches the feeds only when the session has network access, which Codex's sandbox settings can turn off;", "In Codex, the feeds can be reached only when the session has network access, which Codex's permission settings can turn off;"),
    ('skills/find-jobs/SKILL.md', 'loading the Chrome tools with ToolSearch (`query: "chrome", max_results: 20`) if they aren\'t loaded.', 'loading the Chrome tools first (search your tool list for "chrome") if they aren\'t loaded.'),
    ('skills/your-materials/SKILL.md', "leading with that resume's hook.", "leading with that resume's strongest angle."),
    ('skills/job-search-setup/references/ats-search-links.md', 'no infrastructure, no credentials.', 'no infrastructure, no sign-ins or keys.'),
    ('skills/job-search-automation/SKILL.md', 'Each run starts a new chat, and a run can start', 'Each run shows up as its own chat, and a run can start'),
    ('skills/job-search-automation/SKILL.md', '2. Turn it into a cron expression in that local time:', '2. Turn it into a schedule expression in that local time:'),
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
    d["version"] = VERSION
    # The directory lists Visionbort LLC as the publisher (Kevin, 2026-12-21).
    d["author"] = {**d.get("author", {}), "name": "Visionbort LLC"}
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
    for rel, old, new in POLICY_EDITS:
        if out[rel].count(old) != 1:
            raise SystemExit(f"directory edition: {rel}: policy edit no longer matches once; update tools/directory_edition.py")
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
