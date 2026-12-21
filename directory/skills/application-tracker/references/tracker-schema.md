# Tracker Schema and Safe Edits

The full definition of `job-search/job-tracker.csv`, and how to change it safely with your own file tools ("Editing the tracker" below). Read the whole file first, change only what the user asked, and read it back.

## Columns

| Column | Meaning |
|--------|---------|
| `company` | Company name |
| `role` | Role title as posted |
| `location` | Location and work mode (remote, hybrid, onsite) |
| `comp` | Pay as the posting listed it, ranges written with "to" (`$175k to $205k`); blank if not listed |
| `url` | Direct link to the posting |
| `source` | Where the role came from, not how it reached you: `linkedin` (including pasted LinkedIn results), `ats-board`, `watchlist`, `referral`, `recruiter`, the board's name in lowercase, or `pasted` only when the origin is unknown. Write new rows with these values. Older rows may say `LinkedIn`; leave them as they are and count them as the same source. |
| `status` | Where it stands now (see below) |
| `score` | 1 to 5 fit score (5 is exceptional), blank if never scored. Evaluations from `evaluate-role` write the score with one decimal, rounded half up (4.6); quick scans write 4 for STRONG and 3 for INCLUDE. Rows from older versions may have 1 to 3 scan scores. A row whose notes record a fit check ("Evaluated 2026-10-06: 4.6/5," "Fit check: 4.4") counts as a fit check whatever its score looks like: 0.4 trackers and Excel can turn 4.6 into 5. Use the score from the notes then. |
| `date_added` | ISO date the row entered the tracker |
| `date_applied` | ISO date the user applied (blank until then) |
| `last_update` | ISO date anything last happened: a status change, or a message either way |
| `notes` | Free text, newest line last: which resume (primary or alternate), contacts, round notes, promises made |
| `furthest_stage` | The furthest stage this role ever reached. Never lowered, even on a rejection. |
| `next_date` | ISO date of the next thing: an interview, a deadline, a follow-up the user promised. Blank if none. |

`furthest_stage` and `next_date` are new in 1.0. A tracker from an older version won't have them. Add them the next time you write the file (see "Editing the tracker") and fill `furthest_stage` from each row's current status. Older versions kept booked dates only in `notes`, so for active processes (screening, interview, final, offer) it also fills `next_date` when the row's notes hold exactly one full date after today (`2026-10-13` or `10/13/2026`); with none, or more than one, it leaves `next_date` blank. Nothing else changes. Tell the user once: "Your tracker has two new columns now: the furthest stage each role reached, and the date of the next thing. Everything else is the same." If a date was filled, name it in the same line ("I took Fernhill's next date, Tue Oct 13, from your notes; tell me if that's wrong").

## Statuses

| Status | Meaning |
|--------|---------|
| `prospect` | Found, not acted on yet |
| `applied` | Application sent, no reply yet |
| `screening` | Recruiter screen scheduled or done |
| `interview` | In the interview loop (hiring manager, panel) |
| `final` | Final round |
| `offer` | Offer extended |
| `accepted` | The user accepted an offer. `furthest_stage` stays `offer`; it drops off the active list. |
| `rejected` | The company said no to the user |
| `closed` | The role went away: filled by someone else before the user was considered, cancelled, or frozen. Not a rejection. |
| `hold` | Paused by the company or the user. A hiring pause is not a no. |
| `ghosted` | No reply after a long gap in an active process. Reversible: if they reply, move it back. |
| `withdrawn` | The user pulled out |
| `skipped` | The user chose not to apply (kept so scans don't show it again) |

**Be honest with statuses.** A posting taken down before anyone called is `closed`, not `rejected`. A recruiter saying "we've paused the search" is `hold`. Recording these as rejections makes the search look worse than it is and hides roles that may come back.

**Stages, in order:** `prospect` < `applied` < `screening` < `interview` < `final` < `offer`. `furthest_stage` is the furthest stage that has actually **happened**. A screen that's only scheduled doesn't count yet: when a row moves to `screening` because a screen is booked, `furthest_stage` becomes `applied`; once the screen takes place (the user debriefs, or the row moves on to `interview`), it becomes `screening`. Applying and receiving an offer count the moment they happen. Never lower it: rejected, closed, held, ghosted, withdrawn, and accepted change `status` only. Counting booked rounds as reached inflates the numbers; counting only what happened keeps "where do I usually stall?" honest.

**Active processes** (for follow-ups): `screening`, `interview`, `final`, `offer`. A cold `applied` row is not active: silence on a cold application is normal, so it never gets a follow-up flag.

## The follow-up ladder (active processes only)

Days since `last_update`:

| Days quiet | What to suggest |
|---|---|
| 0 to 6 | Nothing. Give it time. |
| 7 to 13 | **Nudge:** a short, friendly check-in. Offer to draft it. |
| 14 to 29 | **Chase or close:** ask directly where things stand, or decide to let it go. |
| 30 or more | **Mark it ghosted?** Ask first. It's reversible. |

If `next_date` is in the future (an interview is booked, or they said "we'll know by Friday"), the role isn't quiet. Don't flag it until that date has passed.

## Matching a role (the rules every update follows)

Updating the wrong row is worse than updating none. So:

1. **Same company, same role, after normalizing.** Roles: lowercase, drop punctuation, `sr`/`sr.` becomes `senior`, `pm` becomes the user's kind of PM (below), `&` becomes `and`, collapse spaces; keep seniority words, since "Senior Product Manager" and "Product Manager" are different roles. Read `pm` from the profile's target titles: product manager (the default), project manager or program manager for those fields, or leave `pm` as it is if the profile's target titles include more than one kind of PM role, so "Senior PM" is left as it is and gets the close-title question (rule 3 or 4) instead of matching the wrong role. Companies: the same, plus drop trailing legal suffixes (Inc, LLC, Ltd, Corp, Co) and anything in parentheses, so "Fernhill, Inc." matches "Fernhill." 
2. **One match:** update it.
3. **No exact match, but one open role at that company:** if the user named only the company ("I applied to Fernhill"), that's the one: update that open row (never one of the company's finished rows) and name the role in the reply so they can correct it ("Marked Senior PM, Growth at Fernhill as applied"). If they named a role that doesn't match it, ask whether that's the one before updating it. Finished rows (rejected, closed, withdrawn, skipped, ghosted, accepted) are never a fallback: a new role at a company with only finished rows gets its own row.
4. **No exact match and several roles at that company:** don't guess. Show the candidates and ask which one.
5. **Never update by the first word of a title,** and never update every row at a company unless the user asks for exactly that.
6. **A shorter or longer company name** ("Northstar" for "Northstar Learning"): when there's no exact company match, a tracked company whose name starts with the other one at a word boundary is a near match. Show those rows first. Ask which one the user means, and never add a new row until they say it's a different company.

## Rejections, safely

**Recognizing one.** Typical phrases: "will not be moving forward," "decided to pursue other candidates," "after careful consideration," "decided not to advance," "going in a different direction," "no longer under consideration," "position has been filled," "regret to inform," "another candidate," and "unfortunately" near "application" or "candidacy." A confirmation ("thank you for applying," "we received your application") is not a rejection; if an email has both kinds of language, the rejection wins. "The position has been filled" before the user was ever considered is `closed`, not `rejected`. A pause ("on hold," "paused hiring") is `hold`.

Rejection emails are often vague ("we've decided to move forward with other candidates"), and people often apply to several roles at one company. Rules:

- **Only rows applied on or before the rejection.** An application sent after the email's date can't be the one it's rejecting. Skip it.
- **Job ID first.** If the email has a requisition or job ID and it appears in a row's `url` or `notes`, that's the row, even among several open roles at the company.
- **Exact role next.** If the email names the role, match it exactly (rules above). If the title is close but not exact ("Senior Product Manager, Growth" against a "Senior Product Manager" row), show the company's open rows and ask which one; never say nothing is open.
- **Company name from the sender, too.** If the email's company name doesn't match, try the company name in the sender's email address (a careers address at Fernhill Health's own domain), the normalized name, and near matches (rule 6: "Northstar" for "Northstar Learning") before saying "not in the tracker." Only then, if the user wants, add a new row as `rejected`.
- **Generic rejection, one open application at that company:** that's the one. Update it.
- **Generic rejection, several open applications at that company:** put it on a **"which one?"** list and ask. Don't guess.
- **The company is in the tracker only as a prospect** (the user never logged applying): they probably applied and forgot to say so. Ask one question: "I have the Senior PM, Retention role as a prospect. Is that the one you applied to?" On yes, or "you pick," mark that row: set `date_applied` if they know it, `status` to `rejected`, and `furthest_stage` to `applied`. Update that row, so it isn't asked about again.
- **The company isn't in the tracker at all:** if the user wants it recorded, add it as rejected ("Record a role that isn't tracked, as rejected" below).
- Set `status` to `rejected`, update `last_update`, leave `furthest_stage` alone, and add a dated note with the stage it ended at if known ("2026-10-06: rejected after the hiring manager round").

For a batch, finish with a summary that includes days since applying: "Marked 4 rejected (after 6, 11, 19, and 30 days). 1 is on the which-one list: Acme sent a general no, and you have two roles open there."

## Editing the tracker

Change the tracker with your own file tools: read the whole file, make the one change the user asked for, write the whole file back, and read it back. Never type a new file from memory, and never write a row you haven't checked against the header.

**Before every write**

1. **Find the file.** `job-search/job-tracker.csv`, or `job-search/applications.csv` in a 0.4 folder that hasn't been renamed (see Step 0 of `job-search-setup`). Paths are relative to the folder that holds `job-search/`. A missing tracker is never an empty one: if neither file is there, don't write anything except on the create step below.
2. **Read all of it** with the file tool, every line. A long file may need more than one read; don't write until you have every row.
3. **Check it reads cleanly.** Stop and tell the user, writing nothing, if:
   - the text shows the replacement character (�): the file isn't UTF-8 (Excel's plain CSV, on a Mac or Windows). Ask them to open it in Excel, choose File, Save As, CSV UTF-8, close it, and tell you.
   - the header has a column with no name or the same name twice: a spreadsheet app split values into extra columns (LibreOffice with Semicolon or Tab ticked). Ask them to reopen it with only Comma ticked and save it.
   - a row has more values than the header has columns, or rows have run together into the header: say which row looks wrong (each row on its own line, any comma inside a value in quotes) and offer once to fix it. On a yes, save a backup first (`job-search/job-tracker-backup-YYYY-MM-DD.csv`, next to the tracker), show the row before and after, then fix only that row.
4. **Keep what's there.** Every row, every column (including ones the user added by hand, in their place), and the order of rows. Change only the cells the user's request touches.

**Writing a value**

- A value holding a comma, a quote, or a line break goes in double quotes, and a quote inside it is doubled (`"Said ""we'll know Friday"", 2026-10-13"`). Notes often need this.
- Dates are YYYY-MM-DD. If a spreadsheet app rewrote them (`9/15/2026`, month first), write them back as YYYY-MM-DD and tell the user once.
- Use today's date from the conversation for `last_update`, `date_added`, and dated notes.
- New notes go on the end of `notes`, dated: `2026-10-06: rejected after the hiring manager round`. Separate them from earlier notes with ` | `.
- **Older trackers** with no `furthest_stage` or `next_date` columns: add both at the end of the header and every row on the next write, fill `furthest_stage` from each row's status (the furthest of the stages that has happened; a `screening` row counts as `applied` until the screen happens), and fill `next_date` only as the Columns section says.

**After every write**

Read the file back. Check the header is the same, the row count is what you expect (one more for an add, the same for an update), and the row you changed says what you meant. Then tell the user exactly what changed, in plain words. If the write fails, the file is usually open in a spreadsheet app (on Windows it locks the file): ask them to close it and try again. If it isn't open anywhere, the session may not be allowed to write to that folder; say what the error said.

### Create the file if it's missing

Only on the user's clear yes, and only after checking their own folder has no tracker under either name. Write the header row exactly:

`company,role,location,comp,url,source,status,score,date_added,date_applied,last_update,notes,furthest_stage,next_date`

### Add prospects (from a scan or an evaluation)

For each role: skip it if a row has the same company and the same role after normalizing (rule 1 of "Matching a role"), and say it's already tracked with its status. Otherwise add a row at the end with `status=prospect`, the score, `source`, `url`, `location`, `comp`, `date_added` today, `last_update` today, `furthest_stage=prospect`, and the rest blank. A different role at a company already tracked is a new row. A near match on the company (rule 6) is a question, not a new row.

### Update a status (one role)

Find the row with the matching rules above. Then set `status` and `last_update`, raise `furthest_stage` only if the new stage has happened and is further than the old one (never lower it), set `next_date` when there's a date, and add a dated note. Moving to `applied`: set `date_applied`. A prospect that moves straight to a screen or later with no `date_applied`: ask when they applied before you write. If the role isn't tracked at all (the user applied outside a scan), add it first, then update it.

### Apply a rejection safely

Follow "Rejections, safely" above to pick the row: only rows applied on or before the rejection, job ID first, then the exact role, then the company from the sender, and the "which one?" list when it's unclear. Set `status=rejected` and `last_update`, leave `furthest_stage` alone, and add a dated note with the stage it ended at if known. For a prospect the user confirms they applied to, also set `date_applied` if they know it and `furthest_stage=applied`.

### Record a role that isn't tracked, as rejected

Add a row with `status=rejected`, `date_applied` if the user knows it, `furthest_stage=applied`, `last_update` today, and a dated note ("2026-10-06: applied and rejected, logged after the fact").

### Read back: counts, the follow-up ladder, and furthest stages

Count rows by status. For each active process (screening, interview, final, offer), work out the days since `last_update` and place it on the follow-up ladder above, skipping any whose `next_date` is still ahead. Show the date math: name today's date and the date you counted from, so the user can check it.
