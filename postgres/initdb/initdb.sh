#!/usr/bin/env bash
set -e

psql diag_db --username "$POSTGRES_USER" <  /dump_db/dumpDB