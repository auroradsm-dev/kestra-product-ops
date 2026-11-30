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
