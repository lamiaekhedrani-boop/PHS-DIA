#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres \
  --set=app_password="$PHS_DB_PASSWORD" --set=iam_password="$KEYCLOAK_DB_PASSWORD" <<'SQL'
CREATE ROLE phs_app LOGIN PASSWORD :'app_password';
CREATE ROLE phs_iam LOGIN PASSWORD :'iam_password';
CREATE DATABASE phs_app OWNER phs_app;
CREATE DATABASE phs_iam OWNER phs_iam;
REVOKE CONNECT ON DATABASE phs_app FROM PUBLIC;
REVOKE CONNECT ON DATABASE phs_iam FROM PUBLIC;
SQL
