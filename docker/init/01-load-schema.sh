#!/bin/bash
# Runs once, the first time the database volume is empty.
# The app queries airport.<table>, so create the schema and load create_database.sql into it.
set -e
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "CREATE SCHEMA IF NOT EXISTS airport"
PGOPTIONS="-c search_path=airport" psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /sql/create_database.sql
