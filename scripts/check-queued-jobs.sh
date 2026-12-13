#!/usr/bin/env bash
set -u

if ! count=$(docker compose exec -T postgres \
  psql -X -At -v ON_ERROR_STOP=1 -U document_analyzer -d document_analyzer \
  -c "SELECT count(*) FROM processing_jobs
      WHERE status = 'queued'
        AND created_at < now() - interval '1 minute';"); then
  echo "Could not check queued jobs." >&2
  exit 2
fi

if [ "$count" -eq 0 ]; then
  echo "OK: No queued jobs older than 1 minute."
  exit 0
fi

echo "WARNING: $count queued job(s) older than 1 minute."
exit 1