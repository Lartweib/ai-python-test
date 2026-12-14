from datetime import datetime, timezone
from enum import Enum
from typing import Annotated, Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class RequestStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"


class _StrictApiModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class RequestCreate(_StrictApiModel):
    user_input: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=10_000),
    ]


class RequestCreatedResponse(_StrictApiModel):
    id: str


class RequestStatusResponse(_StrictApiModel):
    id: str
    status: RequestStatus


class NotificationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(default_factory=lambda: str(uuid4()))
    user_input: str
    status: RequestStatus = RequestStatus.QUEUED
    extracted_data: dict[str, Any] | None = None
    provider_id: str | None = None
    error_detail: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
