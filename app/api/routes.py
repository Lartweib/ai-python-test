from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

if __package__ and __package__.startswith("app."):
    from ..domain import (
        RequestCreate,
        RequestCreatedResponse,
        RequestRepository,
        RequestStatusResponse,
    )
    from .dependencies import get_repository
else:
    from domain import (
        RequestCreate,
        RequestCreatedResponse,
        RequestRepository,
        RequestStatusResponse,
    )
    from api.dependencies import get_repository

router = APIRouter()


@router.post(
    "/v1/requests",
    response_model=RequestCreatedResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_request(
    payload: RequestCreate,
    repository: Annotated[RequestRepository, Depends(get_repository)],
) -> RequestCreatedResponse:
    created = await repository.create(payload.user_input)
    return RequestCreatedResponse(id=created.id)


@router.get(
    "/v1/requests/{request_id}",
    response_model=RequestStatusResponse,
    status_code=status.HTTP_200_OK,
)
async def get_request(
    request_id: str,
    repository: Annotated[RequestRepository, Depends(get_repository)],
) -> RequestStatusResponse:
    request = await repository.get(request_id)
    if request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found",
        )
    return RequestStatusResponse(id=request.id, status=request.status)