# Recruiter BFF

A free job search plugin for job seekers. Find out if you're a match before you apply, then walk in prepared.

Paste a job posting and Recruiter BFF checks the key requirements against your resume, scores the match from 1 to 5, names the gaps, and tells you to apply or skip. When you land the interview, it hands you a guide built from your own background. A story bank keeps your best answers, so you don't write them from scratch for every application.

This is the **Claude plugin directory edition**: the eight skills and nothing else. Claude keeps your tracker, contacts, and scan history with its own file tools, carefully and with a read-back after every change, instead of the full edition's small built-in code helpers. The full edition, with versions for **Codex** and **ChatGPT** and a copy-and-paste kit for any AI chat, is on GitHub: https://github.com/kevinmmiddleton/recruiter-bff

## Try it

Say **"set up my job search"** and paste your resume first. Setup gives you an honest read on it, asks only what's missing (the roles you want, where, your pay floor, your dealbreakers), and builds your searches. Then try:

- **"Score this posting against my resume:"** and paste a job posting. You get a 1 to 5 match, the key requirements checked against your background, and a straight apply or skip.
- **"Build my interview guide for [company]"** when you land the interview.
- **"Scan for new roles"** to check your saved searches for fresh postings.

More: "what's in my pipeline", "add a story to my story bank", "who do I know at [company]", and "help me tighten my resume".

## Where it works

**Cowork** (in the Claude desktop app, with a paid Claude plan) and **Claude Code**. Your job search lives in a folder on your computer that Claude can read and write, so connect one when setup asks. In a chat with no folder, it tells you how to switch to Cowork instead of saving your search somewhere it won't be next time.

Scans read your saved **LinkedIn** search in a browser you're signed in to, when Claude has one it can drive. Otherwise, paste the results in.

## The eight skills

| Skill | What it does |
|---|---|
| job-search-setup | Reads your resume, builds your profile and searches |
| evaluate-role | Scores one posting against your background: apply or skip |
| interview-guide-engine | Builds and updates your interview guide, round by round |
| find-jobs | Scans your saved searches and watchlist for fresh roles |
| application-tracker | Keeps your tracker and your follow-ups |
| contacts | Shows who you know at the companies you're pursuing |
| your-materials | Sharpens your resume and LinkedIn |
| job-search-automation | Sets up check-ins and scheduled scans |

## Where does my data go?

Everything lives in plain files in a `job-search/` folder you pick: your resume, your profile, your tracker, your story bank, and a folder per company. There's no Recruiter BFF server, and this plugin sends nothing to me or anyone else. Claude reads these files when you ask, the way it reads anything else you share with it.

Scans and fit checks read job postings and your saved searches on the public web, or in a browser you're signed in to, only when you ask. It never applies to a job, sends a message, or contacts anyone. You decide, and you hit send.

Full privacy policy: https://middleton.io/recruiter-bff/privacy.html

## Help

Something broken or confusing? Open an issue: https://github.com/kevinmmiddleton/recruiter-bff/issues

Made by Kevin Middleton. Free and open source under the MIT license.
