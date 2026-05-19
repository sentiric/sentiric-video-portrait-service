import asyncio, uvicorn, structlog
from fastapi import FastAPI
from contextlib import asynccontextmanager

from portrait_app.core.config import settings
from portrait_app.core.logging_utils import setup_logging
from portrait_app.core.engine import portrait_engine
from portrait_app.grpc_server import serve_grpc

setup_logging("video-portrait-service")
logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Service Starting...", event_id="SERVICE_START")
    portrait_engine.initialize()
    grpc_task = asyncio.create_task(serve_grpc())
    yield
    grpc_task.cancel()

app = FastAPI(lifespan=lifespan)

@app.get("/healthz")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.HTTP_PORT, access_log=False)