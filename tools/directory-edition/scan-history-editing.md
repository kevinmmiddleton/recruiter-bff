## Keeping the file

Do these checks and writes with your own file tools: read the whole file first, write the whole file back, and read it back. If the file can't be read cleanly (the text shows the replacement character �, the header isn't `date_seen,company,role,url,source,tier`, or rows have run together), say so once in one line, count every role as new this time, and write nothing to it.

**Matching a card to a row:** the same link (compare links lowercased, without `https://`, `www.`, an `#anchor`, or a trailing slash; a blank link never matches), or the same company and the same role after the tracker's normalizing. A placeholder company name ("Stealth Startup", "Confidential", "Undisclosed", "Company name withheld") could be any employer: when both have links, only the link decides. A row whose `date_seen` isn't a date counts as old.

## The checks

- **`seen_before`**: for each of the scan's cards (company, role, and link), find the last date a row matching it was shown. Cards shown in the last 30 days are held back: leave them out of this scan, don't record them, and say how many ("already shown in the last 30 days: 2 of 9").
- **`shown_earlier`**: for the rest, cards last shown 31 to 60 days ago stay on the list, tagged "Shown Sep 1, still open," not as brand new.
- **`record`**: after the reply, save only the cards the user was shown in this scan, including the ones `shown_earlier` tagged: update a matching row's `date_seen` to today, add a new row for the rest (`date_seen,company,role,url,source,tier`, quoting any value with a comma), and drop rows more than 60 days old. A missing file starts with the header. Then read it back and say it in one line only if something went wrong ("scan history not saved: the file is open in another app"); the scan itself is fine either way.
- **`set_aside`**: only after the user says yes, for a file that can't be read. Save its text, unchanged, as `scan-history-unreadable-YYYY-MM-DD.csv` in the same folder (add `-2`, `-3` if that name is taken), then start a fresh `scan-history.csv` with just the header and say both names. Never delete either file.

Held-back roles keep their old `date_seen`, so a role still posted 30 days after the user last saw it comes back once, and `shown_earlier` tags it. Show the date math when you hold something back or tag it: today's date and the date it was last shown.
