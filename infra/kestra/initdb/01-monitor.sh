#!/bin/bash
# Runs ONCE, when Postgres starts with an empty volume.
# Creates the monitor database, its limited user and the check_results table (decision 010).
set -euo pipefail
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "CREATE DATABASE monitor;"
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d monitor -c "CREATE ROLE monitor_app LOGIN PASSWORD '${MONITOR_DB_PASSWORD}';"
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d monitor -f /docker-entrypoint-initdb.d/monitor.sql.inc
