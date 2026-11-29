"""
Definitions of webhook request schemas.
"""

from typing import Literal

from pydantic import BaseModel


class Project(BaseModel):
    path_with_namespace: str


class CommentEventMergeRequest(BaseModel):
    id: int


class MergeRequestEventObjectAttributes(BaseModel):
    target_branch: str
    id: int
    state: str


class PipelineEventObjectAttributes(BaseModel):
    id: int
    ref: str
    status: str
    source: str


class JobEvent(BaseModel):
    object_kind: Literal["build"]
    ref: str
    build_name: str
    build_status: str
    build_stage: str
    build_duration: float | None = None
    project: Project


class MergeRequestEvent(BaseModel):
    object_kind: Literal["merge_request"]
    object_attributes: MergeRequestEventObjectAttributes
    project: Project


class PipelineEvent(BaseModel):
    object_kind: Literal["pipeline"]
    project: Project
    object_attributes: PipelineEventObjectAttributes


class CommentEvent(BaseModel):
    object_kind: Literal["note"]
    project: Project
    merge_request: CommentEventMergeRequest
