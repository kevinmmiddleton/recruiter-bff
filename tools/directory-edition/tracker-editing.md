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
