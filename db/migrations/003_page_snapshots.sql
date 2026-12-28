-- Change Watch keeps its copies of watched pages here instead of the KV Store (decision 040).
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
