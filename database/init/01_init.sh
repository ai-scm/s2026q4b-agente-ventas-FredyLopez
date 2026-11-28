
#!/bin/bash
set -e

psql -v ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --set=reader_password="$MCP_READER_PASSWORD" \
  --file=/docker-entrypoint-initdb.d/02_schema.sql
