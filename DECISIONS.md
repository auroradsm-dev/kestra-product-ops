# Decisions

## 001: Rename the repo to kestra-product-ops
Date: 25 Nov 2026
Decision: rename kestra-app-monitor to kestra-product-ops.
Why: this is not only a monitoring feature anymore. It includes product
workflows and automation. I am building the DevOps and Product team I don't have.

## 002: How I use AI on this project
Date: 25 Nov 2026
Decision: I have used AI to help me grasp concepts I am not familiar with.
If something is unclear to me, the LLM explains it in as many steps as I need.
I make all the decisions about what to build and how. AI helps me execute
while I learn along the way. I am not an engineer: Claude acts as my code
reviewer and sometimes tech lead.

## 003: Supabase guard runs every 6 hours, not every hour
Date: 25 Nov 2026
Decision: ping every 6 hours.
Why: the product is in production but has no traffic yet, so hourly is
overkill for now, and hourly could mean an alert every hour during an outage.
It is easy to change when needed.
Trade off I accept: a pause could go unnoticed for up to 6 hours.
With no users yet, that affects nobody.
What would change my mind: the first real users.

## 004: A heartbeat gap is not proof of downtime
Date: 25 Nov 2026
The alert assumed the database was down. In fact the guard itself wasn't
running: I had only run it locally on my Mac. The database was fine all along.
Lesson: the alert measures missed pings, not real downtime.

## 005: One Kestra instance for everything
Date: 25 Nov 2026
Decision: run everything on one Kestra instance with Postgres.
Why: it all shares the same plumbing. Same catalog, same database,
same sync from GitHub.

## 006: CI validates flows against a throwaway Kestra
Date: 25 Nov 2026
Decision: on each push, CI starts a temporary Kestra, validates every flow
against it, then throws it away.
Options I considered: wait for my own server (week 2), or a basic YAML check only.
Why: fully self contained, no server exposed.
Trade off I accept: each run downloads the full Kestra image and takes a few minutes.

## 007: Geekasong checks: 1500 ms limit, and a health check room
Date: 25 Nov 2026
Decision: site and rooms checks both allow 1500 ms.
Why: measured about 70 ms for the site and 120 ms for a room. 1500 ms leaves
room for slow networks without hiding a real problem.
Side effect I accept: each check wakes a room called kestra-healthcheck.
No player sees it and it goes back to sleep.
Lesson: I checked each page's real title before using it as expected text.
Mypetravel's title is "My Pet Travel", so a guess would have alerted on a healthy site.

## 008: A failing check reports, it does not fail
Date: 30 Nov 2026
Decision: check_endpoint always succeeds and returns ok true or false, with a reason.
The parent flow sends one alert listing everything that is broken.
Why: one alert per run instead of one per broken check, and every result is kept as data
for uptime figures and triage later.
Trade off I accept: the parent needs one extra step to decide if anything is broken.

## 009: Checks run one after another, not all at once
Date: 30 Nov 2026
Decision: health_check runs the checks one at a time.
Why: less pressure on the machine, lower risk of failures caused by the monitor itself,
and timings are not skewed by checks competing for the machine.
Trade off I accept: a run takes about 20 seconds instead of 5. Fine for an hourly check.

## 010: Results database: limited user, values as parameters
Date: 30 Nov 2026
Decision: check results go into a separate monitor database. The flows use a user
that can only add and read results. Values are sent as parameters, never pasted into SQL.
Why: a broken or hijacked flow cannot touch Kestra's own data, and a quote mark in a
result cannot break or inject into a query.
Also: if storing a result fails, the check fails. A monitor that silently stops
recording is worse than one that complains.

## 011: A broken site is a broken flow
Date: 30 Nov 2026
Decision: health_check goes red when any check fails, and publishes what is broken
as an output. The alert flow reads it, so one alert carries the reason.
Why: I want outages visible at a glance in the execution history, not only in the database.
Finding: the Kestra docs don't say if trigger.outputs is filled for FAILED runs.
I tested it: it is.

## 012: Certificate alert at 14 days left
Date: 30 Nov 2026
Decision: alert when a certificate has fewer than 14 days left.
Why: Netlify and Cloudflare renew automatically, well before expiry. Under 14 days
means renewal has failed, and there is still time to fix it.
Lesson: my monitor caught a real misconfiguration on its first SSL run. The catalog in
Kestra said "geekasong" while GitHub said "Geekasong": hand edits in two places drift.
Syncing from GitHub (week 3) fixes that.

## 013: Database guard is checked through a /health endpoint
Date: 30 Nov 2026
Decision: the Mypetravel Worker has a /health endpoint that answers "heartbeat fresh" (200)
or "heartbeat stale" (503). The catalog checks it like any other page.
Why: no database keys in Kestra or the catalog; a /health endpoint is a standard pattern
other tools can use too; and it reuses the whole check, store and alert chain for free.

## 014: Backups parked until there are real users
Date: 30 Nov 2026
Decision: no backups or restore drills for now.
Why: no traffic, no marketing, no user data worth protecting. Building it now would be for show.
What would change my mind: the first real users, or starting to market Mypetravel.
Trade off I accept: a strong portfolio piece waits.

## 015: Kestra moves to a Hetzner server
Date: 30 Nov 2026
Decision: a Hetzner CPX22 in Helsinki (2 vCPU, 4 GB, EU), about 20 euros a month,
billed by the hour so I can stop any time.
Why: the monitor only worked while my Mac was awake, so "every hour" was not really true.
Unlike backups (014), this matters today.
Security from day one: login by SSH key with a passphrase, no password. A firewall with
only ports 22, 80 and 443 open, so Kestra's own port is never exposed.
Options I considered: smaller plans (1 to 2 GB, too small for Kestra and Postgres),
Arm plans (not available), staying on the Mac.

## 016: The server is built by an Ansible playbook, not by hand
Date: 30 Nov 2026
Decision: infra/ansible/base.yml sets up the server: updates, automatic security
updates, Docker, my own user, and SSH hardening (no root login, no passwords).
Why: the server can be rebuilt from the repo in one command. A second run changes
nothing (changed=0), which proves the server matches the code.
How I avoided locking myself out: first run without the hardening, proved my own user
could log in and use sudo, then switched root off and checked root was refused.
The server's IP stays out of GitHub: inventory.ini is git ignored, an example file is committed.

## 017: Kestra will live at ops.geekasong.com
Date: 30 Nov 2026
Decision: Kestra is reached at ops.geekasong.com, DNS on Cloudflare, proxy off for now.
Why: Cloudflare DNS is quick and free, and HTTPS certificates work smoothly with it.
The address reveals nothing beyond a login page.

## 018: Kestra runs on the server behind Caddy, secrets from my Mac
Date: 30 Nov 2026
Decision: infra/ansible/kestra.yml installs Kestra, Postgres and Caddy on the server.
Caddy gets the HTTPS certificate for ops.geekasong.com and is the only way in;
Kestra's own port is never published.
Secrets: generated fresh for the server, kept in ~/.kestra-ops/server.env on my Mac,
copied by Ansible to a root only file. They never go into Git. The server only gets
the secrets it needs (Gemini, ntfy, monitor database); Tavily and OpenAI stay local.
The monitor database builds itself the first time Postgres starts, from db/monitor.sql.

## 019: GitHub is the source of truth; the server uses the full Kestra image
Date: 30 Nov 2026
Decision: deploy_from_github pulls flows and the catalog from GitHub into the server.
No hand edits in the UI. The server runs the full Kestra image, like CI.
Why: hand edits in two places drifted before (decision 012). The slim image only had the
plugins my Mac had picked up along the way; a fresh server had none, so the first sync
failed on the Postgres plugin. Full image = same plugins everywhere, no surprises.

## 020: Dead man's switch on healthchecks.io
Date: 30 Nov 2026
Decision: after its checks, health_check pings healthchecks.io. No ping for 90 minutes
(1 hour plus 30 minutes grace) means an email.
Why: a monitor cannot report its own death. If the server, Docker or Kestra stops,
my own alerts stop too, and silence looks like "all good". This covers that.
The ping means "the monitor ran", not "the apps are fine": a broken site still pings,
and alerts separately.

## 021: The server pulls from GitHub every 15 minutes
Date: 30 Nov 2026
Decision: deploy_from_github runs every 15 minutes and applies changes. A failed deploy alerts me.
Options I considered: a GitHub webhook (deploys within seconds, cleaner history, event driven),
or both (webhook plus a nightly safety net).
Why: small environment, few gaps, one developer: me. Waiting up to 15 minutes costs nothing,
nothing new is opened to the internet, and it catches up by itself if the server was down.
Risk I accept, and how: whoever can push to my repo can run code on my server, so my
GitHub account has two factor authentication.
What would change my mind: more people pushing, or deploys that need to land within seconds.

## 022: Change Watch and PM workflows first; pipeline and triage paused
Date: 30 Nov 2026
Decision: next is Change Watch, then the PM workflows (Market Watch, Voice of the Customer,
weekly report, PRD Evidence Pack). The release pipeline, incident triage and release notes
are paused together.
Why: with no users, the pipeline is mostly convenience; I deploy rarely and the hourly checks
catch a bad deploy. Triage's best feature (linking a failure to the deploy that caused it)
needs the pipeline's deploy records, so it waits too. Change Watch protects against the real
product risk (stale travel rules), and the PM workflows show how I work as a product manager.
Trade off I accept: deploys stay manual. Change Watch ends at a pull request I merge and deploy myself.
What would change my mind: frequent deploys, or real users who would notice a broken hour.
Scope: phase 1 covers the routes the app supports today (EU, Malta, Finland). Phase 2 is
every EU import rule, by adding sources to
the catalog, not new flows. Exporting from the EU is phase 3, a bigger and separate job.
Airlines are out of the watcher: their rules depend on the booking (aircraft, cabin or hold,
route), so a page watcher would give half answers. Instead, the app gives the user a task to
check their airline's pet policy once the ticket is booked. That is an app feature, not Kestra.

## 024: Rule Builder goes on the roadmap; Change Watch stays South Africa to EU
Date: 1 Dec 2026
Decision: Change Watch covers the current route only: South Africa to the EU (plus Finland and Malta).
A Rule Builder (rules for more origin countries) goes on the roadmap, built on the same
fetch, compare, judge, propose and approve loop once Change Watch works.
First countries for the Rule Builder: South Africa, United Kingdom, Canada, Australia and
the UAE. The US is out (rules vary by state), Bali later (Indonesian sources I can't check).
Why: prove the loop on rules I know before scaling. This route already had two quiet changes
in one morning: the South African department was renamed, and the EU replaced its list regulation.

## 025: Change Watch sources for South Africa to EU

**Decision:** Change Watch follows five official pages: the EU country list (Regulation 2026/636), the EU approved labs page (old and new), Finland's Ruokavirasto page for pets travelling with their owner, and the Western Cape Department of Agriculture pet export page.

**Why:**
- Malta is out for now. I couldn't find an official pet page from its Veterinary Regulation Directorate, and I won't watch a page that isn't official.
- South Africa has no national pet export page, so the Western Cape stands in for now. The site will show a disclaimer saying so.
- The EU still has an old labs page that cites the repealed 577/2013. We watch it as well as the new one, so we see if it gets updated, redirected or removed.

**Trade off:** a provincial page can miss national changes. The disclaimer tells users about that gap.

## 026: A changed page is a ping, not a failure

**Decision:** when Change Watch sees a page change, or can't reach a page, it pings my phone. The run stays green.

**Why:**
- A change is news, not something broken. Red runs are for when my apps or my flows break (decision 011).
- If changes showed up red, they would mix with health alerts, and I would start ignoring red.
- The first time a page is seen, it saves a copy and stays quiet, so a new source doesn't ping me.

**Tested:** I edited the saved copy for Finland by hand, ran it, and got the ping.

## 027: The AI must quote the page, and code checks the quote

**Decision:** when a page changes, Gemini checks whether my rules files are now out of date. Every finding must include a quote copied word for word from the changed sentences. Python checks the quote is really there. If it isn't, the finding is dropped.

**Why:**
- AI can make things up. A rule change in a pet travel app without proof is how a dog gets refused at a border.
- I don't trust the AI to follow "no quote, no change". The code enforces it.
- If the AI fails or breaks, I still get the change alert with the quotes. The AI can add to an alert, never block it.

**Tested:** faked a change on the Finland page. The AI said the rules still match, which is correct: the live page says 1 to 5 days, and so do my rules.

**Also:** pages are tried 3 times before I'm told one is unreachable. The Western Cape page gave a one off 404.

## 028: Drop the South Africa export page

**Decision:** Change Watch no longer watches the Western Cape Department of Agriculture page. This replaces the Western Cape stand in from decision 025.

**Why:**
- The site blocks my server. It returns 404 to my Hetzner server whatever the user agent, over IPv4, and it has no IPv6. Browsers get the page. I tested from the server to be sure.
- Getting round a site that blocks me (a proxy in South Africa) costs money, adds a moving part, and isn't something I want in a public repo.
- The rules that can break a trip are the EU entry rules, and I watch those. The South African side is a process: a state vet signs the certificate. It rarely changes.
- The disclaimer on the site already tells users to confirm with their state vet.

**Lesson:** an official source I can't reach is not a source I can watch. Test from the server, not from my laptop.

## 029: Proved the AI spots a real change, and keep the test page

**Test:** a fake copy of the Finland page in this repo, changed from 1 to 5 days to 1 to 3 days. The AI said YES, pointed at the tapeworm timing in my Finland rules file, and quoted the new sentence. The earlier test (rules still match) correctly said NO.

**Gemini models:** the 2.5 models are closed to new users and the "latest" alias was overloaded. Now it tries 3.5 Flash Lite first (cheap, and enough for a yes or no with a quote), then three backups. Lesson: check the provider's deprecation page, don't guess model names.

**Decision:** keep the test page in the watch list. It stays unchanged, so it costs nothing, and next time I change the prompt or the model I can rerun both tests in 5 minutes.

## 031: A country page can only edit its own country file

**What happened:** in the PR test, the AI read a Finland sentence and edited both the Finland rules file and the base EU file. The base file applies to every EU country. Every code check passed (real quote, right old value, same type). The mistake was scope: right fact, wrong file. I caught it at approval.

**Decision:** each watcher lists the files it may edit (rules) and files it can only read (context). The EU file is context for country pages. Code drops any edit to a context file.

**Lesson:** checking that the AI's facts are true is not enough. I also need to check it is allowed to touch what it touches. And the approval step earned its place on the first real test.

## 032: Geekasong Dependency Watch, two layers

**Decision:** Geekasong's APIs are watched two ways.
1. **Contract checks, hourly:** call Deezer, MusicBrainz, Wikipedia and Commons the way the game does, and check the field the game needs is still there (the Deezer preview clip, MusicBrainz recordings, the Wikipedia thumbnail, Commons licence info). Tells me it's broken now.
2. **Docs watchers, daily:** the pages where those services announce changes. Quotes only, no AI, because Geekasong has no rules files to compare against. Tells me it will break soon.

**Why both:**
- Deezer has no official changelog. A contract check is the only way I'll know if they change something.
- Deezer answers 200 even on errors, so I check the text, not the status.
- Wikimedia is deprecating rest_v1, the API my faces game uses. The docs watcher is how I'll hear the shutdown date.
- MusicBrainz and Wikimedia ask callers to identify themselves. Every check and watcher now sends a User-Agent with this repo's link.

**Trade off:** if Deezer or Wikipedia has an outage, I get alerted every hour until it's back. Noisier than my own sites, but a broken dependency is a broken game (decision 011).

**Found on day one:**
- Wikimedia says rest_v1 will eventually be removed. Moving the faces game off it is now on the Geekasong roadmap.
- MusicBrainz returned "server busy" on the first run, from both my server and my Mac. A real outage, caught in the first hour. If it keeps flapping, the check gets retries before it alerts.

## 033: The PM workflows are a kit. Any PM fills in one file.

**Decision:** everything specific to me (products, pitches, competitors, pages, AI models) lives in catalog/pm.yml. The flows only read that file. pm.example.yml shows another PM how to fill it in with a made up product. To use it: fork, copy the example to pm.yml, add three secrets.

**Why:**
- The PM side is here to show how I work, and to reuse it in my next job. A kit makes both true. A setup full of my product names does neither.
- Built and tested on my real apps, so the examples are real: real competitors, real changes.
- Kept light on purpose. One config file and an example, no options for users I don't have.

**First workflow, Market Watch (weekly):**
- Fetches each competitor page and compares it with last week's copy.
- AI labels each real change (pricing, feature, positioning, hiring, other) and writes one line on what it means for my product, using its pitch.
- Same rule as Change Watch: every item quotes the page, and code checks the quote is really there.
- One digest, not one ping per page. Last week's copies are only replaced after the digest works, so a crash means the same changes come back next week.

**Tested:** faked a Petport price change. The digest showed it as pricing, with the quote and why it matters for Mypetravel.

**Found on day one:** Petport, the closest competitor, covers only dogs flying US to UK on British Airways, $9.99 a month. Nobody covers South Africa to the EU.

**Bug caught:** the App Store page doesn't declare its character set, so quotes came out garbled. Pages without one are now read as UTF-8.

## 034: Weekly Product report, an actionable email

**Decision:** every Monday, one HTML email covers all my products: a short summary, an at a glance grid (health, decisions, roadmap, market per product), decisions waiting with buttons to approve, health with incident impact, a roadmap board (Now, Next, Later per product, from GitHub issues), market and rules, and the full risks and parked lists.

**Why:**
- A report is only worth reading if it leads to a decision. Decisions come first, with a button for each one.
- Every incident shows its impact: users affected, cost, reputation, duration and cause, plus the mitigation plan from my risk list. With no users yet the numbers are 0, but the fields are there from day one and fill in once I set users and revenue per hour in pm.yml.
- Everything is in the email. No clicking away to see the full roadmap, risks or parked decisions.
- AI writes only the summary and the "why it matters" lines, from facts the flow hands it. Every number is put in by code.

**Design:** I rejected six versions before this one: too card heavy, too newspaper, too listy, too much like a newsletter, roadmap too weak. The roadmap ended up like a FigJam board: product lanes, gridlines, sticky notes.

**Sending:** from a dedicated Gmail account shown as "Kestra Product Ops", through Kestra's mail task, not from either app's domain. Recipient and sender live in secrets, not in this public repo.

**Kit:** the report reads only pm.yml, catalog.yml, GitHub and the events log. Another PM sets their products, colours, impact numbers and risks in pm.yml and gets the same report.

## 035: PRD Evidence Pack, AI drafts, I decide

**Decision:** for one feature at a time, Kestra gathers the evidence it already has (competitor pages and moves, rule and API changes, health and incidents, risks, parked decisions, roadmap issues, past decisions). AI drafts the problem, evidence, two or three options with pros and cons, success measures and open questions. The draft is emailed to me. I pick the option and write why, in Kestra. The PRD opens as a pull request in the product's repo.

**Why:**
- Gathering evidence is the slow half of a PRD and the half most often skipped. Kestra already has it.
- Every line cites a source, and claims about competitors must quote their page. Code drops anything that doesn't.
- Missing evidence is shown, not invented. No users yet means "no customer evidence", not made up personas.
- The decision stays mine, in my words. AI proposes options, it doesn't pick one.

**Design lessons:**
- The first version made me read the options in Kestra on a JSON preview. Nobody should make a product decision from JSON, so the draft now comes by email and Kestra is only for the click.
- Options are proposals, not claims, so they don't need a quote. The first test dropped a good option for missing one.

**Kit:** template in catalog/templates/prd.md, PRD folder per product in pm.yml. Another PM edits the template to match their company's format.

**First real PRD:** Rule Builder, more origin countries, for Mypetravel.

## 036: Kestra 2.1, approvals on the native Approval task

**Decision:** upgraded the server and CI from Kestra 2.0 to 2.1, two days after release. Both human decisions now use the new Approval task instead of a Pause: approving a rule change (Change Watch) and picking a PRD option (PRD Evidence Pack).

**Why:**
- A Pause only knows "resume". Saying no meant a checkbox or typing "none", then runIf conditions on every task after it. The Approval task has a real approve and deny, with separate tasks for each outcome.
- Rejecting a rule change now needs a reason. That's the feedback I need to see where the AI gets rules wrong.
- For a PRD, the comment is my reasoning. It goes straight into the Decision section, and stopping without a PRD needs a reason too.
- A rejection or a stop is a decision, not a failure. Those runs end green, not cancelled.
- The notifications (ntfy ping, PRD email) run inside the approval's wait step, so the flow reads like the process: ask, then approve or deny.

**Not used:** the Approvals page, reviewer assignment and chained sign offs are Enterprise only. I'm the only reviewer, so I don't need them. The Kestra MCP Server is also skipped: GitHub is the source of truth for my flows, and an agent editing them on the server would bypass it.

**Avoided:** a known 2.1 bug (issue 22885) blocks the review dialog when a text input has a default and a comment is always required. The PRD option is a dropdown with no default.

## 037: A Google Drive archive for PRDs and weekly reports

**Decision:** the project's own Google Drive becomes the place to read things later.
- When I approve a PRD, it still opens as a pull request in the product's repo, and a readable copy is published as a Google Doc in PRDs, one folder per product. The Monday report lists every PRD with its status and both links.
- Every Weekly Product report is also saved as a PDF in Weekly reports, one folder per year. The phone ping opens the PDF, not Kestra.

**Why:**
- GitHub is the right master: versioned, reviewed, next to the code. It's the wrong place to read. Nobody browses a docs/prd folder, and with two products the PRDs were split across two repos with no single list.
- Other PMs keep PRDs in Drive, Notion or Confluence. Where to publish is a setting in pm.yml, so the kit fits their tools.
- One master only. The doc says so at the top and links back to the PR, and the PR links to the doc.
- A report is a record of what I knew that week. An email gets buried, a PDF in a dated folder doesn't. PDF, not a Google Doc, so it's frozen exactly as it was sent.

**How:**
- The project's own Google account, not mine. Kestra logs in with OAuth and the narrowest Drive permission (drive.file): it can only see files it created.
- Kestra's Drive task only supports service accounts, and those can't own files in a free Drive. So the upload is a short Python step.
- Google now needs a homepage and a privacy policy before an app can leave test mode, even for one user. Both live on GitHub Pages from this repo.
- If saving to Drive fails, the PR still opens and the email still goes. Drive holds copies, it must never block anything.
- One small Drive helper (catalog/lib/gdrive.py) is shared by both flows.

## 038: Alert on incidents, not on every failed run

**Decision:** the health check now alerts when something changes, not every time a run fails. One ping when an incident opens, one when it recovers, and a reminder if it's still broken after 24 hours. Our own checks run hourly at :07. Third party APIs run every 6 hours at :23.

**Why:**
- In two weeks I got about 150 alerts. 156 of 166 red runs were one check: MusicBrainz returning 503.
- MusicBrainz says apps that run at fixed times like the top of the hour may be blocked, and asks for about one request per second per IP. My monitor ran at exactly :00, every hour, from a data centre IP. The game itself, which calls MusicBrainz from Cloudflare at random times, kept working.
- Alerts I learn to ignore are worse than no alerts.

**Rules:**
- Our side down (wrong status, missing text, no response): incident straight away.
- Our side slow but working: incident only if it's slow twice in a row.
- Third party failing: incident only after 2 runs in a row (6 hours), labelled third party.
- Every result is still stored, so the Monday report still shows every blip.
- The health check run stays green when checks fail. Red now means the monitor itself broke, and that still pings me.

**Next:** log in the game how often a release year falls back to Deezer. That measures real player impact, which pinging MusicBrainz can't.

## 039: Change Watch compares the rule, not the website around it

**Decision:** Change Watch now ignores site chrome (menus, log in links, language pickers, banners) on every page it watches. For the EU country list, it reads EUR-Lex's text only version of the regulation instead of the full EUR-Lex page.

**Why:** the EU country list was flagged as changed 6 times in 14 days, and the AI was called 3 times, for a regulation that didn't change. The diffs showed EUR-Lex's own menus ("Log in", "My recent searches", the language list) moving around. False alarms cost money and teach me to ignore the real ones.

## 040: Change Watch keeps its page copies in Postgres, not the KV Store

**Decision:** the last saved copy of each watched page now lives in a page_snapshots table in the monitor database. A new row is added only when a page is new or changed.

**Why:** "No saved text to compare yet" kept coming back every other day, even after 039. The saved copy in the KV Store was empty, and I couldn't see why from the UI. Without the old text there is no before and after, so the AI can't quote what changed. In Postgres I can see exactly what was saved and when, and it doubles as a history of every rule page I watch.

## 041: Ticket triage into Jira, with themes

**Decision:** customer feedback, support tickets and Voice of the Customer notes go through one triage flow. AI labels each ticket as a bug, a feature request, a question or noise, with a quote from the ticket. Code checks the quote. Bugs and feature requests become Jira tickets, or a comment on the open ticket they duplicate. Questions and noise are logged, not ticketed.

**Why:**
- Every signal should end up in one backlog, labelled the same way, with the customer's own words attached.
- Not every request deserves a PRD. Requests are grouped into themes (Jira labels theme-...), and only a theme that reaches 3 requests is worth a PRD conversation.
- Duplicates become comments, so one problem stays one ticket with a count of who hit it.

**Guardrails:**
- No quote, no ticket. If the AI's quote isn't in the ticket, the label isn't trusted and nothing is created.
- A duplicate must be a real open ticket, and code checks that the AI didn't invent a key.
- Emails and phone numbers are removed before the AI or Jira sees anything.
- Sample tickets only for now: my products have no real users yet, and the README says so.

**How:** Kestra's AI plugin with Gemini for the labels (structured JSON output), Kestra's Jira plugin to search and create tickets. Jira Cloud free, under the project's own Google account. Next: when a theme reaches 3, the Approval task asks me whether to start a PRD, and alerts from the health check become tickets too.

## 042: Themes ask for a PRD, incidents become Jira bugs

**Decision:**
- When a feature theme reaches 3 requests, Kestra asks me with the Approval task: start a PRD, or not now. Not now needs a reason, and it goes on the Jira story so I can see later why I said no.
- An approved theme starts the PRD Evidence Pack, and the customers' own words are now evidence the PRD can cite.
- Health check incidents open a Jira bug, labelled our side or third party. Reminders and recoveries become comments on that bug.
- The same check breaking 3 times in 14 days opens a technical debt task. One outage is bad luck, three is a pattern.

**Why:** customer signals and system signals should end up in one backlog, and the step from "people keep asking" to "we write a PRD" should be my call, made with the evidence in front of me. The Monday report shows a waiting theme decision next to rule changes.

**Guardrails:** Jira being down never blocks an alert or a decision. Bugs from incidents stay open after recovery until I know why it happened.

**Deciding with the evidence in front of me:** Kestra's review dialog only shows the buttons. So the question also arrives as an email with every customer's words and the Jira link, the same pattern as the PRD draft.

## 043: PRDs that engineers and designers can build from

**Context:** the PRD draft covered the problem, evidence and options. That's enough for me to decide, not for anyone to build. Every company PRD I've worked with also says who it's for, what it must do and how we'll know it worked.

**Decision:**
- The draft now adds: why now, who it affects, a persona, functional requirements (must, should, could), non functional requirements, and the data to track.
- Why now, who it affects and the persona must cite sources like the evidence. No customer source, no persona: the PRD says so instead of making one up.
- Requirements hold whichever option I pick, so they come before my decision is final and I trim them after. Non functional targets say "target to agree" unless a source gives a number.
- Suggested data names the events and metrics behind each success measure, and the baseline to record before launch.

**Why:** a PRD that stops at the decision hands the hard thinking to whoever builds it. The AI does the first draft, I still own every line before it merges.

