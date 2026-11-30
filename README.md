# Kestra Product Ops

![Validate flows](https://github.com/auroradsm-dev/kestra-product-ops/actions/workflows/validate-flows.yml/badge.svg)

**The ops team I don't have, built in [Kestra](https://kestra.io).**

I'm a product manager who builds and runs her own apps. This repo is the DevOps and product team a solo founder doesn't have: workflows that watch my two live apps, tell me what broke and why, and keep the server they run on honest.

I make the decisions. AI helps me build and learn. Every decision, with the options I rejected and why, is in [DECISIONS.md](DECISIONS.md).

## What it does today

* **Checks my apps every hour.** Pages, an API that must refuse strangers, realtime game rooms, response times, certificate expiry and a database heartbeat.
* **Stores every result** in Postgres, so "what was uptime last month?" is a query, not a guess.
* **Sends one alert per run, with the reason.** Not "flow failed", but "site: expected text not found".
* **Runs on its own server**, built from code with Ansible, behind HTTPS, with only three ports open.
* **Deploys itself from GitHub** every 15 minutes. No edits in the UI.
* **Watches itself.** If the monitor goes quiet, an outside service emails me.
* **Answers Claude.** Ask "are my apps up?" and Claude runs the checks over MCP.

## How it works

```mermaid
flowchart LR
    S["Schedule<br/>every hour"] --> H
    M["Claude<br/>(MCP tool)"] --> H
    C[("catalog.yml<br/>apps and checks")] -.-> H
    subgraph ops["namespace aurora.ops"]
        H["health_check"] -->|one at a time| E["check_endpoint<br/>status, content, speed"]
        H --> L["check_ssl<br/>certificates"]
        H --> Q["find_broken<br/>what broke in this run?"]
    end
    E --> DB[("Postgres<br/>check_results")]
    L --> DB
    Q --> DB
    H -->|after the checks| HC["healthchecks.io<br/>dead man's switch"]
    Q -->|anything broken| A["alert_on_failure<br/>(aurora.alerts)"]
    A --> P["Phone alert<br/>with the reason"]
    G["GitHub repo"] -->|every 15 min| D["deploy_from_github<br/>(aurora.deploy)"]
    D -.->|flows and catalog| ops
```

**The catalog drives everything.** [`catalog/catalog.yml`](catalog/catalog.yml) lists each app and its checks. Adding an app is a new entry, not a new flow.

**A check reports, it doesn't crash.** [`check_endpoint`](flows/ops/check_endpoint.yml) always finishes and writes `ok` or `not ok` with a reason. The parent [`health_check`](flows/ops/health_check.yml) then asks the database what broke in *this* run and goes red once, with the full list. One alert per run, never one per broken check.

**The alert flow can't trigger itself.** [`alert_on_failure`](flows/alerts/alert_on_failure.yml) lives in its own namespace, watching the others. It reads the failed run's output, so the reason reaches my phone.

## The server

| | |
|---|---|
| Host | A small Hetzner server in the EU, billed by the hour |
| Built by | [`infra/ansible/base.yml`](infra/ansible/base.yml) (updates, Docker, my own user, SSH hardening) and [`infra/ansible/kestra.yml`](infra/ansible/kestra.yml) (Kestra, Postgres, Caddy) |
| Proof it matches the code | A second playbook run reports `changed=0` |
| Access | SSH key with a passphrase only, root login off, firewall with ports 22, 80 and 443 |
| Kestra | Never exposed directly. [Caddy](infra/kestra/Caddyfile) handles HTTPS and is the only way in |
| Secrets | Generated for the server, kept on my Mac, copied by Ansible to a root only file. Never in Git |
| Monitor database | Built on first start from [`db/monitor.sql`](db/monitor.sql), with a user that can only add and read results |

## CI

Every push runs [two jobs](.github/workflows/validate-flows.yml):

* **validate:** checks the catalog makes sense, then starts a throwaway Kestra and validates every flow against it. Kestra 2.0 can only validate against a running server, so CI brings its own.
* **ansible:** syntax checks both playbooks.

## Repo layout

```
catalog/        the apps and their checks
flows/ops/      health checks
flows/alerts/   alerting, in its own namespace
flows/deploy/   the GitHub sync
flows/pm/       product workflows (coming)
db/             the results database
infra/ansible/  server setup as code
infra/kestra/   Kestra, Postgres and Caddy for the server
DECISIONS.md    every decision, in my own words
```

## Decisions worth reading

* **008:** a failing check reports, it does not fail
* **010:** results database: least privilege user, values sent as parameters, never pasted into SQL
* **011:** a broken site is a broken flow, and the alert carries the reason
* **014:** backups parked until there are real users. Building them now would be for show
* **016 and 018:** the server is built by code, secrets never in Git
* **019 and 021:** GitHub is the source of truth, pulled every 15 minutes

## What I learned

* **A 200 can lie.** A page can load blank and still say OK, so every check looks for real content.
* **Read the logs before guessing.** My first CI failure was explained on line 39 of the log: Kestra had started, just on a port I wasn't watching.
* **CI catches what tired eyes don't.** Twice it stopped the wrong file from reaching the repo.
* **Hand edits in two places drift.** My monitor's first real catch was my own typo, a lowercase letter in the copy inside Kestra. Now GitHub is the only source.
* **Test the healthy path too.** A change that made broken runs perfect also made healthy runs fail.
* **Check the docs for your version, not memory.** Kestra 2.0 renamed things (`ForEach` is now `Loop`, `BOOLEAN` is `BOOL`), and a fresh server only has the plugins you install.
* **A check only protects what it's pointed at.** CI was green while the most important file, the catalog, wasn't covered.

## What's next

1. **Release pipeline:** build, my approval, deploy, verify with the health checks, automatic rollback
2. **Incident triage:** the alert says not just *what* broke but *why*, and offers a rollback
3. **Change Watch:** watches the outside world my apps depend on (regulations, supplier APIs) and opens a pull request when something changes
4. **Product workflows:** competitor watch, customer themes, release notes, a weekly report
