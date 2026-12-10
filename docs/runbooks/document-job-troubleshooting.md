# Troubleshooting Document Analysis Jobs

## Start with the History page

Find the affected job in **History** and note its status, job ID, and timestamp.
If the job is marked **Failed**, also note the error code under **Failure details**.

## Find the worker logs

From the project root, replace `YOUR_JOB_ID` with the job ID from History and run:

```bash
docker compose logs --since 30m worker | grep -F 'YOUR_JOB_ID'
```

If the job ran more than 30 minutes ago, widen the search window (for example,
use `--since 2h`). If the search returns nothing, check the worker logs around
the job's timestamp without the `grep` filter.

## Check the job status or error code

| Status or error code     | What to check                                                                                                                                                                       |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `queued`                 | Run `docker compose ps worker redis` to check whether both services are running. Look for a `received` entry for the job in the worker logs.                                        |
| `processing`             | Check the worker logs for errors after the job was received.                                                                                                                        |
| `enqueue_failed`         | Run `docker compose logs --since 30m api redis` and look for errors around the time the upload was accepted. The API could not enqueue the job.                                     |
| `text_extraction_failed` | Check the worker logs for the extraction error. If the log says `PDF contains no extractable text`, use a PDF with selectable text. Retrying the same image-only PDF will not help. |
| `storage_read_failed`    | Check whether MinIO is running and whether the uploaded file is still in the configured bucket.                                                                                     |
| `ai_analysis_failed`     | Check the worker's OpenAI configuration and whether the provider is experiencing an outage. This error code identifies the stage that failed, not the exact cause.                  |

## Verify recovery

Upload a new, short PDF with selectable text and no sensitive information.
In **History**, verify that the new job reaches **Completed** and that
**View analysis** displays the summary. The original failed job will remain
in the history.
