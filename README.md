# GitLab Prometheus Exporter

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

A small web service that turns GitLab webhook events into Prometheus metrics.

GitLab sends webhook events to `/api/gitlab/event`; the exporter validates each
payload, updates the matching metric, and exposes everything at `/api/metrics`
for Prometheus to scrape.

## Supported events and metrics

| GitLab event (`X-Gitlab-Event`) | Metric | Type |
| --- | --- | --- |
| `Job Hook` | `gitlab_ci_job_events_total` | counter |
| `Job Hook` | `gitlab_ci_job_duration_seconds` | gauge |
| `Merge Request Hook` | `gitlab_merge_request_events_total` | counter |
| `Pipeline Hook` | `gitlab_pipeline_events_total` | counter |
| `Note Hook` | `gitlab_comment_events_total` | counter |

The two job metrics share the labels `project`, `job`, `ref`, `status`, `stage`.
`gitlab_ci_job_duration_seconds` is set only when `build_duration` is present in
the payload.

## Running

```shell
poetry install
poetry run uvicorn gitlab_prom_exporter:app
```

Then add a webhook in your GitLab project settings pointing to
`<exporter URL>/api/gitlab/event`, and enable the events you want to track.

Send one of the [example payloads](examples/) to try it locally:

```shell
curl -X POST http://localhost:8000/api/gitlab/event \
  -H "X-Gitlab-Event: Job Hook" \
  -H "Content-Type: application/json" \
  --data @examples/job_hook.json

curl http://localhost:8000/api/metrics/
```

## Deployment

With Docker:

```shell
docker build -t gitlab-prometheus-exporter .
docker run -p 8000:8000 gitlab-prometheus-exporter
```

Or with the Helm chart under [`helmchart/gitlab-exporter`](helmchart/gitlab-exporter)
(override `imageTag`, `namespace` and `ingress.host` in
[`values.yaml`](helmchart/gitlab-exporter/values.yaml)):

```shell
helm install gitlab-exporter ./helmchart/gitlab-exporter
```

The endpoints have no built-in authentication, so restrict access to them at the
network or ingress layer.

## Development

```shell
poetry run ruff check
poetry run ruff format
poetry run mypy .
```

## Contributing

Contributions are welcome. Feel free to open an issue or a pull request on GitHub.

## License

Licensed under the [Apache License 2.0](LICENSE).
