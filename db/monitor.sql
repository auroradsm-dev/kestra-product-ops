-- One row per check per run. Written by check_endpoint, read by health_check.
CREATE TABLE IF NOT EXISTS check_results (
  id           bigserial PRIMARY KEY,
  checked_at   timestamptz NOT NULL DEFAULT now(),
  execution_id text        NOT NULL,  -- the health_check run it belongs to
  app          text        NOT NULL,
  check_id     text        NOT NULL,
  ok           boolean     NOT NULL,
  code         int,
  ms           int,
  reason       text        NOT NULL
);
CREATE INDEX IF NOT EXISTS check_results_run ON check_results (execution_id);
CREATE INDEX IF NOT EXISTS check_results_app_time ON check_results (app, checked_at);

-- The flows' user may only add and read results.
GRANT INSERT, SELECT ON check_results TO monitor_app;
GRANT USAGE ON SEQUENCE check_results_id_seq TO monitor_app;

-- Events from Change Watch, approvals and Market Watch, for the weekly PM report.
CREATE TABLE IF NOT EXISTS events (
  id           bigserial PRIMARY KEY,
  happened_at  timestamptz NOT NULL DEFAULT now(),
  execution_id text,
  app          text,
  source       text NOT NULL,   -- change_watch, approval, market_watch
  kind         text NOT NULL,   -- page_changed, page_unreachable, ai_call, awaiting_approval, approved, rejected, pr_opened, competitor_move
  subject      text,            -- watcher id or competitor
  detail       text,
  url          text,
  model        text,
  tokens_in    integer,
  tokens_out   integer
);
CREATE INDEX IF NOT EXISTS events_happened_at ON events (happened_at);
GRANT INSERT, SELECT ON events TO monitor_app;
GRANT USAGE ON SEQUENCE events_id_seq TO monitor_app;

-- One row per new or changed version, so this is also the history of every watched page.
CREATE TABLE IF NOT EXISTS page_snapshots (
  id          bigserial PRIMARY KEY,
  fetched_at  timestamptz NOT NULL DEFAULT now(),
  watcher_id  text NOT NULL,
  url         text NOT NULL,
  hash        text NOT NULL,
  content     text NOT NULL
);
CREATE INDEX IF NOT EXISTS page_snapshots_latest ON page_snapshots (watcher_id, fetched_at DESC);
GRANT INSERT, SELECT ON page_snapshots TO monitor_app;
GRANT USAGE ON SEQUENCE page_snapshots_id_seq TO monitor_app;
