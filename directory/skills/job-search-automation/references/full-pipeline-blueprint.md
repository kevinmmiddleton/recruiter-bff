# Self-Hosted Pipeline Blueprint

What it actually takes to build a job-scan system that runs unattended, twice a day, forever: classifying roles with a model and pushing matches to your phone. This is a real engineering project, not a Cowork feature. The blueprint below is distilled from a working production system so you can judge the effort honestly before committing.

Share this with anyone who asks "could I just automate the whole thing?" The answer is yes, and here's how it fits together.

## How it fits together

A timer starts a small program twice a day. Each run:

1. **Fetch:** a browser the program controls loads your saved search and keeps the page.
2. **Extract:** pull the job cards out of the page (about 200KB of page becomes about 35KB of cards).
3. **Pre-filter (no model):** drop links, companies, and roles already seen.
4. **Classify:** one small AI model request tags each role INCLUDE, EXCLUDE, or STRONG.
5. **Assemble:** rebuild the matches with their real links and write them to a tracker.
6. **Notify:** send the matches to you (text, email, or chat).
7. **Log:** keep a line of numbers per run for checking its health.

## Components, and what each one costs you

**1. An always-on computer.** A cheap mini desktop, a Raspberry Pi, or a small cloud computer. It has to be awake and online when the scheduler fires. This is the piece the lightweight plugin exists to avoid. Cost: hardware you own, or a few dollars a month for a cloud computer.

**2. A scheduler.** The one built into your computer's operating system. Starts the program on a cadence. Watch out for: the machine being asleep, the network not being ready right after it wakes (retry a few times), and runs that overlap.

**3. A fetcher (a browser the program drives).** The hard part. Job boards build their results inside the page and actively discourage scraping, so a plain page fetch comes back empty. You need a real browser that the program drives on its own, with nothing on screen. Expect to handle: login walls, stale sessions, layout changes that break extraction, and the occasional block. Public search URLs (no login) are far more durable than authenticated ones. Budget for this breaking a few times a year. Check the board's terms first: LinkedIn doesn't allow automated access, so the durable choice is the public company job feeds this plugin already uses.

**4. An extractor.** Turn the fetched page into clean records (company, title, location, link). Having more than one way to find the cards keeps it working when one breaks. This step is also the main cost control: it shrinks a ~200KB page to ~35KB of structured text before the model ever sees it.

**5. Deterministic pre-filters.** Before spending a model call, drop anything you've already seen (a running list of links and company and role pairs) and anything on your hard skip list. On a scan that closely follows another, this can remove almost everything, which means zero model calls and near-zero cost. Cheap, deterministic, do it first.

**6. A classifier (a small, cheap AI model).** Send the surviving roles to a small, fast model (e.g., a Haiku-class or Flash-class model) with your preferences as the rule set. Ask only for INCLUDE/EXCLUDE/STRONG plus a reason. That's classification, not generation, so the output is tiny. A clear standing instruction to the model ("classify every role, never refuse, when in doubt INCLUDE") matters. Cost: roughly **$1 to $2 a month** at twice-daily cadence with good pre-filtering. Don't trust links the model repeats back; carry the real ones from the extractor.

**7. A tracker (the running memory).** A database (or even a synced file) holding every role ever processed and every application's status. Feeds the dedup pre-filter and gives you a pipeline view. A small, simple database is plenty; a single computer doesn't need anything fancy.

**8. A notifier.** How matches reach you: a text message, an email, a chat message. On a Mac this can be the Shortcuts app sending an iMessage; elsewhere, an email service or a chat app's message feature. Keep messages short and linkable.

**9. Logging + maintenance.** Append one line per run (sizes, counts, timing) so you can tell at a glance whether it's healthy. Plan to trim the dedup list periodically (it grows forever otherwise) and to fix extraction when the board changes its pages.

## Effort and reality

- **Build:** a weekend or two for someone comfortable writing small programs and driving a browser from one. Longer if the fetching or sign-in fights back.
- **Cost:** about $1 to $2 a month in model costs, plus hardware or a small cloud computer.
- **Maintenance:** the fetcher is the fragile part. Expect to fix extraction a few times a year when the board changes its pages, and to refresh any login session it depends on.
- **The payoff:** scans happen whether you're there or not, and matches land on your phone without you opening anything.

## Cost-control lessons (learned the expensive way)

- **Extract before you classify.** Feeding whole raw pages to a model is the single biggest waste; structured extraction cut input ~5x.
- **Pre-filter deterministically.** Most duplicates can be removed with string matching, no model call. This is what keeps the bill near zero.
- **Use a small model.** Classification doesn't need a frontier model. A Haiku/Flash-class model at low temperature is plenty and ~5x cheaper than a mid-tier one.
- **Cap the cadence.** Twice a day catches essentially everything; a midday scan mostly returns duplicates. Scanning more often doesn't find more.
- **Trim the memory.** The dedup list grows unbounded and inflates every prompt. Archive entries older than ~45 days.

## When this is worth it

Build this if you're searching for months, scanning daily, and the manual "open the board, skim, dedupe in your head" loop is genuinely costing you. If you're searching for a few weeks, reminders and on-demand scans in Cowork will serve you better for a fraction of the effort. Most people never need this, but if you do, this is the whole map.
