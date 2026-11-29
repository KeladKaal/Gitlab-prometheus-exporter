from fastapi import FastAPI, HTTPException, Request, Response, status
from prometheus_client import make_asgi_app as make_prometheus_app
from pydantic import BaseModel, ValidationError

from gitlab_prom_exporter.metrics import (
    CommentEventsLabels,
    JobEventsLabels,
    MergeRequestEventsLabels,
    Metrics,
    PipelineEventsLabels,
)
from gitlab_prom_exporter.schemas import (
    CommentEvent,
    JobEvent,
    MergeRequestEvent,
    PipelineEvent,
)

app = FastAPI(title="gitlab-prom-exporter")
app.mount("/api/metrics", make_prometheus_app())


def parse_event[ModelT: BaseModel](Model: type[ModelT], body: bytes) -> ModelT:
    try:
        return Model.model_validate_json(body)
    except ValidationError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid event: {e}")


@app.post("/api/gitlab/event")
async def post_gitlab_event(request: Request) -> Response:
    event_type = request.headers.get("X-Gitlab-Event")
    if event_type == "Job Hook":
        job_event = parse_event(JobEvent, await request.body())
        job_labels = JobEventsLabels(
            project=job_event.project.path_with_namespace,
            job=job_event.build_name,
            ref=job_event.ref,
            status=job_event.build_status,
            stage=job_event.build_stage,
        )
        Metrics.job_events.labels(**job_labels.model_dump()).inc()
        if job_event.build_duration is not None:
            Metrics.job_duration.labels(**job_labels.model_dump()).set(
                job_event.build_duration
            )
        return Response()
    elif event_type == "Merge Request Hook":
        mr_event = parse_event(MergeRequestEvent, await request.body())
        mr_labels = MergeRequestEventsLabels(
            project=mr_event.project.path_with_namespace,
            target_branch=mr_event.object_attributes.target_branch,
            merge_request_id=mr_event.object_attributes.id,
            state=mr_event.object_attributes.state,
        )
        Metrics.merge_request_events.labels(**mr_labels.model_dump()).inc()
        return Response()
    elif event_type == "Pipeline Hook":
        pipeline_event = parse_event(PipelineEvent, await request.body())
        pipeline_labels = PipelineEventsLabels(
            project=pipeline_event.project.path_with_namespace,
            ref=pipeline_event.object_attributes.ref,
            status=pipeline_event.object_attributes.status,
            pipeline_id=pipeline_event.object_attributes.id,
            source=pipeline_event.object_attributes.source,
        )
        Metrics.pipeline_events.labels(**pipeline_labels.model_dump()).inc()
        return Response()
    elif event_type == "Note Hook":
        note_event = parse_event(CommentEvent, await request.body())
        comment_labels = CommentEventsLabels(
            project=note_event.project.path_with_namespace,
            merge_request_id=note_event.merge_request.id,
        )
        Metrics.comment_events.labels(**comment_labels.model_dump()).inc()
        return Response()
    else:
        return Response(f"Unsupported event: {event_type}", status.HTTP_400_BAD_REQUEST)


if __name__ == "__main__":
    import os
    import sys

    import uvicorn

    # Detect if we're running under a debugger
    is_debugging = (
        hasattr(sys, "gettrace")
        and sys.gettrace() is not None
        or "debugpy" in sys.modules
        or "pdb" in sys.modules
        or os.environ.get("DEBUGGING") == "1"
    )

    # Disable reload when debugging to prevent SystemExit
    reload = not is_debugging

    print(f"Starting FastAPI app (debugging: {is_debugging}, reload: {reload})")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=reload)
