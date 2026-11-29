# Example webhook payloads

Sample payloads for each supported GitLab webhook event. Use them to exercise a
running exporter locally.

Start the exporter, then send an event with the matching `X-Gitlab-Event`
header:

```shell
curl -X POST http://localhost:8000/api/gitlab/event \
  -H "X-Gitlab-Event: Job Hook" \
  -H "Content-Type: application/json" \
  --data @examples/job_hook.json
```

| File | `X-Gitlab-Event` header |
| --- | --- |
| `job_hook.json` | `Job Hook` |
| `merge_request_hook.json` | `Merge Request Hook` |
| `pipeline_hook.json` | `Pipeline Hook` |
| `note_hook.json` | `Note Hook` |

Then scrape the metrics:

```shell
curl http://localhost:8000/api/metrics/
```
