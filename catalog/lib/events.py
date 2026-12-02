"""Write rows to the events table, for the weekly PM report.

Shared by every flow (synced as the namespace file lib/events.py).
Never raises: logging must never break a flow or block an alert.
"""
import os


def record(rows):
    rows = [r for r in rows if r]
    if not rows:
        return
    try:
        import psycopg
        with psycopg.connect(host=os.environ.get("DB_HOST", "kestra_postgres"), dbname="monitor",
                             user="monitor_app", password=os.environ["DB_PASSWORD"], connect_timeout=10) as conn:
            with conn.cursor() as cur:
                for r in rows:
                    cur.execute(
                        "INSERT INTO events (execution_id, app, source, kind, subject, detail, url, model, tokens_in, tokens_out) "
                        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        (os.environ.get("EXECUTION_ID"), r.get("app") or None, r["source"], r["kind"], r.get("subject"),
                         (r.get("detail") or "")[:2000] or None, r.get("url"), r.get("model"),
                         r.get("tokens_in"), r.get("tokens_out")),
                    )
        print(f"Recorded {len(rows)} event(s)")
    except Exception as e:
        print(f"WARNING: could not record events: {e}")
