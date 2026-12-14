from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

if __package__:
    from .api.routes import router
    from .core.config import settings
    from .core.logging import setup_logging
    from .domain import InMemoryRequestRepository
else:
    from api.routes import router
    from core.config import settings
    from core.logging import setup_logging
    from domain import InMemoryRequestRepository


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    setup_logging()
    application.state.repository = InMemoryRequestRepository()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(router)
