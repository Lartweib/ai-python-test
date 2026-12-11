from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

if __package__:
    from .api.routes import router
    from .core.config import settings
    from .core.logging import setup_logging
else:
    from api.routes import router
    from core.config import settings
    from core.logging import setup_logging


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    setup_logging()
    # Initialize shared resources here in a future iteration.
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(router)
