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
