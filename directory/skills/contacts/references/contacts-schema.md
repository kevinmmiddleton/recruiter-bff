# Contacts: File Format and Import

`job-search/contacts.csv` holds the people who matter to this search: people at companies the user is pursuing, people who've helped their career, and anyone they've reached out to. It's not a copy of their whole network. Change it with your own file tools as the steps below say: read the whole file, change only what's asked, write it all back, and read it back.

## Columns

| Column | Meaning |
|---|---|
| `name` | Full name |
| `company` | Where they work now |
| `title` | Their title |
| `tags` | Any of: `recruiter`, `same-role` (works in the user's own function), `engineering`, `design`, `leader`, `helped-me`, `referrer` (separated by `;`). Older files may say `product`, which means the same thing as `same-role`. |
| `closeness` | `close` (would pick up the phone), `friendly` (worked together or know well), `loose` (met, shared contact), `never-spoke` (connected, no real contact) |
| `linkedin_url` | Their profile link, if known |
| `last_contact` | ISO date of the last real exchange either way. Blank means never. |
| `next_move` | One of: `reply`, `follow up`, `ask for an intro`, `ask for a referral`, `nudge`, `keep warm`, `thank`, `none` |
| `next_date` | ISO date for the next move, if any |
| `notes` | Dated lines, newest last: what was said, what was asked, what was promised |
| `source` | `linkedin-export`, `added`, or `gratitude-list` |

**Honest warmth:** a connection with no logged contact is `never-spoke`, however familiar the name. Closeness changes only when the user says so or a real exchange is logged. If the user says they know someone but doesn't know when they last spoke, set the closeness and leave `last_contact` blank with a note ("date unknown"); blank means "never" only for `never-spoke`.

**Check-in rhythm** (for `keep warm`): about every 30 days for `close`, 90 for `friendly`, 180 for `loose`. Never schedule check-ins for `never-spoke`. Each person has two clocks worth showing together: the opportunity ("Fernhill: screening, 6 days") and the relationship ("last spoke 29 days ago," or "never spoke").

**Logging a touch:** the date, the channel (email, LinkedIn, text, call, in person), and the direction ("they reached out" or "I reached out").

## Getting the LinkedIn connections export

The user requests it themselves; it takes a few minutes:

1. On LinkedIn: **Me > Settings & Privacy > Data privacy > Get a copy of your data.**
2. Choose **"Want something in particular?"**, tick **Connections**, and request the archive.
3. LinkedIn emails them when the copy is ready, usually within about 10 minutes, with a link to get it. The file inside is `Connections.csv`.
4. Save it into the folder you use for your job search (anywhere in it is fine; `job-search/` is tidy).

The file starts with a few lines of notes from LinkedIn, then a header row: `First Name, Last Name, URL, Email Address, Company, Position, Connected On`. Email is usually blank. Company and Position are whatever each person last put on their profile, so they can be out of date.

## Import and match

Matches the export against the companies the user is pursuing and adds only those people to `contacts.csv`. Exact matches after cleanup; no fuzzy guessing. Do it with your own file tools, reading every file in full first.

1. **Read the export.** Find `Connections.csv` (in `job-search/`, or wherever the user saved it). Skip LinkedIn's note lines above the header: the header row starts with `First Name`. No such row means it isn't LinkedIn's connections file; say so and stop. A long export may need more than one read; don't match until you have every line.
2. **List the companies the user is pursuing:** every tracker row whose status is `prospect`, `applied`, `screening`, `interview`, `final`, `offer`, or `hold`, plus each bold company name under `## Companies to Watch` in `search-profile.md`. No tracker? Match against the companies to watch only, and say so.
3. **Clean every company name the same way** before comparing: lowercase, drop anything in parentheses, `&` becomes `and`, drop punctuation, drop a leading "the", then drop up to three trailing legal suffixes (inc, incorporated, llc, ltd, limited, corp, corporation, co, company, plc, gmbh, sa, ag, nv). Never drop words in the middle: "Fernhill Labs" is not "Fernhill". If the user says two spellings are the same company ("Alphabet" for "Google"), treat them as one.
4. **Read `contacts.csv` if the user's folder has one.** A missing contacts file is never an empty one: check the user's own folder before you start a new one, and never write a new file over the real one. Keep every row and every column the user added.
5. **Match and add.** For each connection whose cleaned company is on the list, add a row unless a row with the same name (ignoring case) at the same cleaned company is already there:
   - `name`: first and last name; `company`: the spelling the tracker or profile uses; `title`: their Position
   - `tags` from the title: `recruiter` (recruiting, talent acquisition or partner, sourcing, people ops, HR business partner, human resources, staffing); `same-role` (the user's own function, from the profile's target titles; for product management: product manager, head of product, VP or director of product, CPO, product owner or lead, but not product design or product marketing); `engineering` (engineer, developer, CTO); `design` (design, UX); `leader` (VP, director, head of, chief, founder, CEO, COO, CPO, GM, partner), unless already a recruiter. Separate tags with `;`.
   - `closeness=never-spoke`, `linkedin_url` from the export, `next_move=none`, `source=linkedin-export`, and the note `YYYY-MM-DD: from LinkedIn export (connected <Connected On>)` with today's date
6. **Write the whole file back,** with the header first (`name,company,title,tags,closeness,linkedin_url,last_contact,next_move,next_date,notes,source`, then any columns the user added), and quote any value holding a comma, a quote, or a line break. Read it back and check the row count went up by exactly the number you added.
7. **Report:** how many connections you read and how many you added, by company. Then list **near misses** to ask about: a connection's cleaned company that starts with a tracked company's cleaned name and a space ("Fernhill Partners" for "Fernhill"). Never add those without a yes.

Small startups often aren't in an export at all, and titles are whatever people last put on their profile. Re-run the import when the user gets a fresh export or the tracker grows.

After the import, walk through the matches with the user, company by company, recruiters first, then people in the user's own function, then leaders, then everyone else: "Do you actually know Priya? How well?" Set `closeness` from their answers. Everyone they don't recognize stays `never-spoke`.

## Adding and updating by hand

For people from the gratitude list, a new conversation, or an intro: read `contacts.csv` in full (no file? check the user's own folder before starting one), add or update the one row with your file tools (same columns, including any the user added; quote any value with a comma), write the whole file back, and read it back to confirm. If the text shows the replacement character (�), the file isn't UTF-8: ask the user to save it from their spreadsheet app as CSV UTF-8 before you write. Log every real exchange as a dated note and update `last_contact`.
