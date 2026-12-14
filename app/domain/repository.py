import asyncio
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Protocol

from .models import NotificationRequest, RequestStatus


class RequestRepository(Protocol):
    async def create(self, user_input: str) -> NotificationRequest: ...

    async def get(self, request_id: str) -> NotificationRequest | None: ...

    async def try_acquire_for_processing(
        self, request_id: str
    ) -> tuple[NotificationRequest | None, bool]: ...

    async def mark_sent(
        self,
        request_id: str,
        extracted_data: dict[str, Any],
        provider_id: str | None = None,
    ) -> NotificationRequest: ...

    async def mark_failed(
        self, request_id: str, error_detail: str
    ) -> NotificationRequest: ...


class InMemoryRequestRepository:
    def __init__(self) -> None:
        self._requests: dict[str, NotificationRequest] = {}
        self._lock = asyncio.Lock()

    async def create(self, user_input: str) -> NotificationRequest:
        request = NotificationRequest(user_input=user_input)
        async with self._lock:
            self._requests[request.id] = request.model_copy(deep=True)
        return request

    async def get(self, request_id: str) -> NotificationRequest | None:
        async with self._lock:
            request = self._requests.get(request_id)
            return request.model_copy(deep=True) if request is not None else None

    async def try_acquire_for_processing(
        self, request_id: str
    ) -> tuple[NotificationRequest | None, bool]:
        async with self._lock:
            request = self._requests.get(request_id)
            if request is None:
                return None, False

            if request.status not in (RequestStatus.QUEUED, RequestStatus.FAILED):
                return request.model_copy(deep=True), False

            acquired = request.model_copy(
                deep=True,
                update={
                    "status": RequestStatus.PROCESSING,
                    "updated_at": datetime.now(timezone.utc),
                    "error_detail": None,
                },
            )
            self._requests[request_id] = acquired
            return acquired.model_copy(deep=True), True

    async def mark_sent(
        self,
        request_id: str,
        extracted_data: dict[str, Any],
        provider_id: str | None = None,
    ) -> NotificationRequest:
        async with self._lock:
            request = self._get_processing_request(request_id)
            updated = request.model_copy(
                deep=True,
                update={
                    "status": RequestStatus.SENT,
                    "updated_at": datetime.now(timezone.utc),
                    "extracted_data": deepcopy(extracted_data),
                    "provider_id": provider_id,
                    "error_detail": None,
                },
            )
            self._requests[request_id] = updated
            return updated.model_copy(deep=True)

    async def mark_failed(
        self, request_id: str, error_detail: str
    ) -> NotificationRequest:
        async with self._lock:
            request = self._get_processing_request(request_id)
            updated = request.model_copy(
                deep=True,
                update={
                    "status": RequestStatus.FAILED,
                    "updated_at": datetime.now(timezone.utc),
                    "error_detail": error_detail,
                },
            )
            self._requests[request_id] = updated
            return updated.model_copy(deep=True)

    def _get_processing_request(self, request_id: str) -> NotificationRequest:
        request = self._requests.get(request_id)
        if request is None:
            raise KeyError(f"Request {request_id!r} does not exist")
        if request.status is not RequestStatus.PROCESSING:
            raise ValueError(
                f"Cannot update request {request_id!r} from status "
                f"{request.status.value!r}"
            )
        return request
