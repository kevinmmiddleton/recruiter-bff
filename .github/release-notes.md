# Recruiter BFF 1.1.3: Directory ready

Recruiter BFF is getting ready for Anthropic's Claude plugin directory: a `directory/` edition with just the skills, plus a documentation link, a help link, and a privacy policy in the plugin's listing details. Every surface now says who it's for: "A free job search plugin for job seekers." Nothing changes in how it works.

**Claude desktop app (paid Claude plan):** download `recruiter-bff.plugin`, then in the Claude app open Customize, then Plugins, click + Add, choose Upload plugin, and pick the file. Updates keep everything you've saved.

**Codex in the ChatGPT desktop app:** open Plugins, click Add, then Add a marketplace, enter `kevinmmiddleton/recruiter-bff`, and install Recruiter BFF. Start a Work chat (not Chat, where the plugin doesn't load), choose a project with your job search folder, and say "set up my job search." To update, open Settings, then Plugins, then the Marketplace tab, and click Upgrade.

**Codex CLI:** run `codex plugin marketplace add kevinmmiddleton/recruiter-bff`, then `codex plugin add recruiter-bff@recruiter-bff`. To update, run `codex plugin marketplace upgrade`.

**ChatGPT or any AI chat (no install):** download `recruiter-bff-no-install-kit.zip` and follow the README inside.

Codex works best on a paid ChatGPT plan. It never applies for you or contacts anyone.
