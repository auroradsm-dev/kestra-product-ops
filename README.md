# Kestra Product Ops

![Validate flows](https://github.com/auroradsm-dev/kestra-product-ops/actions/workflows/validate-flows.yml/badge.svg)

**The ops team and the PM chores a solo founder doesn't have, built in [Kestra](https://kestra.io).**

I'm a product manager who builds and runs her own apps. This repo watches my two live apps, the official rules and APIs they depend on, and the competitors around them. Every Monday it tells me what needs a decision.

I make the decisions. AI helps me build and learn. Every decision, with the options I rejected and why, is in [DECISIONS.md](DECISIONS.md).

## What it does today

**Ops**

* **Checks my apps every hour, and the third party APIs they depend on every 6 hours.** Pages, an API that must refuse strangers, realtime game rooms, response times, certificate expiry and a database heartbeat. One alert when an incident opens and one when it recovers, not one per run.
* **Checks the APIs my apps depend on.** It calls each one the way the app does and checks the field the app needs is still there. Some suppliers have no changelog, so this is the only warning I'd get.
* **Sends one alert per incident, with the reason.** Not "flow failed", but "site: expected text not found". The incident also opens a Jira bug, labelled our side or third party, and the same check breaking 3 times in 14 days opens a technical debt task.
* **Watches official rules and API docs (Change Watch).** When a page changes, I get the exact sentences that changed. AI checks whether my app's rules are now wrong and proposes the edit, quoting the page. Code checks the quote, the value and the scope. I approve or reject it with Kestra's Approval task, a pull request opens, and I merge it myself.

**Product**

* **Market Watch, weekly.** Competitor pages and App Store listings, compared with last week. Each real change is labelled (pricing, feature, positioning, hiring), with one line on what it means for my product and a quote to prove it.
* **PRD Evidence Pack, on demand.** I give it a feature and a one line problem. It gathers the evidence it already has, drafts the problem, why now, who it affects with a persona, two or three options, functional and non functional requirements, success measures, the data to track and open questions, and emails me the draft. Every line about the problem and the evidence cites a source; requirements and data are suggestions I review. I pick the option and write why, and the PRD opens as a pull request in the product's repo, with a readable copy published as a Google Doc. The Monday report lists every PRD and its status. See the first ones for [one app](https://github.com/auroradsm-dev/mypettravel/tree/main/docs/prd) and [the other](https://github.com/auroradsm-dev/geekasong/tree/main/docs/prd).
* **Ticket triage into Jira.** Customer feedback, support tickets and Voice of the Customer notes go in. AI labels each one (bug, feature request, question, noise) with a quote from the customer, code checks the quote, and Jira gets a Bug or a Story, or a comment on the open ticket it duplicates. Feature requests are grouped into themes. When a theme reaches 3 requests, I get an email with every customer's words and decide: start a PRD, or not now with a reason.
* **Weekly Product report, every Monday.** One email: what needs my decision (with approve buttons), health with incident impact, a Now, Next, Later roadmap board from GitHub issues, competitor moves, triage (new bugs, themes close to a PRD, technical debt), every PRD and its status, risks and parked decisions, and what the AI cost me. Each one is also saved as a PDF in Google Drive.

**Plumbing**

* **Runs on its own server**, built from code with Ansible, behind HTTPS, with three ports open.
* **Deploys itself from GitHub** every 15 minutes. No edits in the UI.
* **Watches itself.** If the monitor goes quiet, an outside service emails me.
* **Answers Claude.** Ask "are my apps up?" and Claude runs the checks over MCP.

![The Weekly Product report](docs/weekly-report.png)

## How it works

```mermaid
flowchart LR
    C[("catalog.yml<br/>apps, checks, watched pages")] -.-> H
    C -.-> W
    PM[("pm.yml<br/>products, competitors,<br/>risks, parked decisions")] -.-> MW
    PM -.-> R

    subgraph ops["Ops"]
        H["health_check<br/>hourly"] --> DB[("Postgres<br/>results and events")]
        W["watch_sources<br/>daily"] -->|page changed| J["AI proposes an edit<br/>code checks the quote"]
        J --> AP["propose_rule_change<br/>I approve"] --> PR["Pull request<br/>I merge"]
    end

    subgraph product["Product"]
        MW["market_watch<br/>weekly"] --> DB
        T["triage_ticket<br/>AI labels, code checks"] --> JI["Jira<br/>bug, story or comment"]
        T -->|theme hits 3| TP["theme_to_prd<br/>I approve"] --> PE["prd_evidence_pack<br/>I pick an option"]
        R["weekly_report<br/>Monday"]
    end

    FB["Feedback, support,<br/>Voice of the Customer"] --> T
    H -->|incident| JI
    T --> DB

    W --> DB
    AP --> DB
    DB --> R
    GH["GitHub issues<br/>now, next, later"] --> R
    R --> MAIL["Email"]
    H -->|anything broken| A["alert_on_failure"] --> P["Phone"]
```

**Config drives everything.** [`catalog/catalog.yml`](catalog/catalog.yml) lists each app, its checks and the pages Change Watch follows. [`catalog/pm.yml`](catalog/pm.yml) holds everything product: competitors, risks, parked decisions, what the report covers. The flows contain no product names.

**No quote, no change.** Change Watch, Market Watch and ticket triage all make the AI quote its source, and Python checks the quote is really there before anything reaches me or Jira. A Finland page can only edit the Finland rules file, never the one shared by every country. That rule exists because the AI did exactly that in testing, and I caught it at approval ([031](DECISIONS.md)).

**Two clicks before anything reaches users.** I approve in Kestra, then I merge on GitHub. Approvals use the native Approval task from Kestra 2.1: a real approve or reject, a reason required when I say no, and separate tasks for each outcome. No more pausing and typing "none" ([036](DECISIONS.md)).

**Logging never blocks an alert.** Every flow writes what happened to an events table, which the weekly report reads. If that write fails, the flow carries on.

## Use it for your own product

The product workflows are a kit. You change config, not flows.

1. **Fork this repo.**
2. **Run Kestra.** The server setup is in [`infra/`](infra/), or run Kestra locally with Docker.
3. **Describe your product.** Copy [`catalog/pm.example.yml`](catalog/pm.example.yml) to `catalog/pm.yml` and fill in your products, competitors and the pages to watch, your risks and parked decisions, and the users and revenue per hour that drive incident impact.
4. **Describe your apps.** Edit [`catalog/catalog.yml`](catalog/catalog.yml) with your health checks. Mark API checks for services you don't own with `third_party: true`.
5. **Add your secrets:** `GEMINI_API_KEY`, `NTFY_TOPIC`, `MONITOR_DB_PASSWORD`, plus `REPORT_SENDER`, `REPORT_SMTP_PASSWORD`, `REPORT_TO` and `REPORT_CONTACT` for the email. `GITHUB_PR_TOKEN` and `HEALTHCHECKS_URL` are optional.
6. **Label your GitHub issues** `now`, `next` and `later`. That's your roadmap board.
7. **Connect Jira for triage.** Create a free Jira Cloud site, add `JIRA_USER` and `JIRA_API_TOKEN` as secrets, and fill in the `triage` section of `pm.yml`: your site, project key and the IDs of your Bug, Story and Task work types. Run `triage_samples` to see it work on the sample tickets in [`catalog/triage/`](catalog/triage/). Two Jira gotchas: use a Kanban board (or turn sprints off), and check each work type's workflow starts in To Do, not Done.
8. **Adapt the PRD template** in [`catalog/templates/prd.md`](catalog/templates/prd.md) to your company's format. PRDs open in each product's repo under `docs/prd`, or wherever `prd_path` says. Set `prd.publish: google_drive` to also publish them as Google Docs, or `none` to skip it.

Tips from building it:

* **Watch App Store listings and help pages.** Marketing sites often block bots. Listings rarely do, and they come with release notes and prices.
* **Test sources from your server, not your laptop.** Two official sites loaded fine for me and blocked my server.

Still specific to me: the Change Watch pull request step points at my app's repo. Moving it into the catalog is next on the roadmap.

## The server

| | |
|---|---|
| Host | A small Hetzner server in the EU, billed by the hour |
| Built by | [`infra/ansible/base.yml`](infra/ansible/base.yml) (updates, Docker, my own user, SSH hardening) and [`infra/ansible/kestra.yml`](infra/ansible/kestra.yml) (Kestra, Postgres, Caddy) |
| Proof it matches the code | A second playbook run reports `changed=0` |
| Access | SSH key with a passphrase only, root login off, firewall with ports 22, 80 and 443 |
| Kestra | Never exposed directly. [Caddy](infra/kestra/Caddyfile) handles HTTPS and is the only way in |
| Secrets | Kept on my Mac, copied by Ansible to a root only file. Never in Git |
| Database | Built from [`db/monitor.sql`](db/monitor.sql), with a user that can only add and read rows |

## CI

Every push runs [two jobs](.github/workflows/validate-flows.yml):

* **validate:** checks the catalog makes sense, then starts a throwaway Kestra and validates every flow against it. Kestra can only validate against a running server, so CI brings its own.
* **ansible:** syntax checks both playbooks.

## Repo layout

```
catalog/              apps, checks and watched pages (catalog.yml), product config (pm.yml)
catalog/lib/          shared Python: the events logger, Google Drive and Jira helpers
catalog/triage/       sample tickets for the triage demo (test data, not real customers)
blueprints/           a single flow version of triage, in Kestra's community Blueprint format
flows/ops/            health, Change Watch, Market Watch, ticket triage, PRDs, the weekly report
flows/alerts/         alerting, in its own namespace
flows/deploy/         the GitHub sync
db/                   the results database and migrations
tests/change_watch/   a fake page to prove Change Watch spots a real change
infra/                the server, as code
docs/                 what the weekly report looks like
DECISIONS.md          every decision, in my own words
```

## Decisions worth reading

* **008 and 011:** a failing check reports, and a broken site is a broken flow with the reason in the alert
* **010:** least privilege database user, values always sent as parameters
* **014:** backups parked until there are real users. Building them now would be for show
* **019 and 021:** GitHub is the source of truth, pulled every 15 minutes
* **023:** Change Watch principles: official sources only, no quote no change, I approve every change
* **027, 030 and 031:** the AI must quote, a human approves, and the approval caught a real mistake on day one
* **036:** upgraded to Kestra 2.1, approvals moved to the native Approval task
* **037:** a Google Drive archive: PRDs as Google Docs, weekly reports as PDFs
* **038:** alert on incidents, not on every failed run
* **039:** Change Watch compares the rule, not the website around it
* **040:** page copies moved from the KV Store to Postgres
* **041:** ticket triage into Jira, with themes
* **043:** fuller PRDs: who it affects, persona, requirements, data to track
* **042:** themes ask for a PRD, incidents become Jira bugs
* **032:** watching the APIs I depend on, in two layers
* **033:** the product workflows are a kit
* **034:** the Weekly Product report, and the six designs I threw away
* **035:** PRD Evidence Pack: AI drafts the evidence and options, I make the call

## What I learned

* **A 200 can lie.** A page can load blank and still say OK, so every check looks for real content. Some APIs answer 200 even when they fail.
* **Checking the AI's facts isn't enough.** It quoted the right sentence and edited the wrong file. Now code checks what it's allowed to touch, too.
* **Test from where the code runs.** Official sites that load on my laptop blocked my server.
* **Don't guess model names.** The AI models I picked from memory were retired or overloaded. The provider's deprecation page had the answer.
* **Don't name an AI schema field `type`.** It clashes with the JSON schema keyword and Gemini rejects the whole request.
* **Read the logs before guessing.** My first CI failure was explained on line 39 of the log.
* **Hand edits in two places drift.** My monitor's first real catch was my own typo in the copy inside Kestra. Now GitHub is the only source.
* **A report is a tool, not a newsletter.** Every section has to lead to a decision, or it goes.

## What's next

1. **A community Blueprint for Kestra:** ticket triage into Jira, as a single flow anyone can import
2. **Change Watch for any repo:** move the last hardcoded pieces into the catalog
3. **Later:** a release pipeline, and real Voice of the Customer once there are users
