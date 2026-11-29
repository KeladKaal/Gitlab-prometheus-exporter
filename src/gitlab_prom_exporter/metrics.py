"""
Definitions of Prometheus metrics and their labels.
"""

from prometheus_client import Counter, Gauge
from pydantic import BaseModel


class JobEventsLabels(BaseModel):
    project: str
    job: str
    ref: str
    status: str
    stage: str


class MergeRequestEventsLabels(BaseModel):
    target_branch: str
    state: str
    project: str
    merge_request_id: int


class PipelineEventsLabels(BaseModel):
    ref: str
    project: str
    status: str
    pipeline_id: int
    source: str


class CommentEventsLabels(BaseModel):
    project: str
    merge_request_id: int


class Metrics:
    job_events = Counter(
        name="gitlab_ci_job_events_total",
        documentation="Total number of GitLab CI/CD job events",
        labelnames=list(JobEventsLabels.model_fields),
    )
    job_duration = Gauge(
        name="gitlab_ci_job_duration_seconds",
        documentation="Duration of GitLab CI/CD jobs in seconds",
        labelnames=list(JobEventsLabels.model_fields),
    )
    merge_request_events = Counter(
        name="gitlab_merge_request_events_total",
        documentation="Total number of GitLab merge request events",
        labelnames=list(MergeRequestEventsLabels.model_fields),
    )
    pipeline_events = Counter(
        name="gitlab_pipeline_events_total",
        documentation="Total number of GitLab pipeline events",
        labelnames=list(PipelineEventsLabels.model_fields),
    )
    comment_events = Counter(
        name="gitlab_comment_events_total",
        documentation="Total number of GitLab comment events",
        labelnames=list(CommentEventsLabels.model_fields),
    )
