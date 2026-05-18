# [ARCH-COMPLIANCE] SOP-01: Eksiksiz Teslimat
import asyncio
import structlog
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.logging_utils import setup_logging
from app.core.engine import portrait_engine
from app.grpc_server import serve_grpc

# Loglama sistemini başlat
setup_logging("video-portrait-service")
logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}", event_id="SERVICE_START")
    
    # Model ve gRPC başlatma
    portrait_engine.initialize()
    grpc_task = asyncio.create_task(serve_grpc())
    
    yield
    
    logger.info("Shutting down service...", event_id="SERVICE_SHUTDOWN")
    grpc_task.cancel()

app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

@app.get("/healthz")
def health():
    return {"status": "ok", "service": "video-portrait-service"}