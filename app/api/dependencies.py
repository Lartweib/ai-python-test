from fastapi import Request

if __package__ and __package__.startswith("app."):
    from ..domain.repository import RequestRepository
else:
    from domain.repository import RequestRepository


def get_repository(request: Request) -> RequestRepository:
    repository = getattr(request.app.state, "repository", None)
    if repository is None:
        raise RuntimeError("Request repository is not initialized")
    return repository
