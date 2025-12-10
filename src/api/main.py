import sys
from pathlib import Path
from contextlib import asynccontextmanager

# Add project root to path for direct execution
PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response

from src.api.routes import router
from src.monitoring.metrics import get_metrics, get_metrics_content_type
from src.monitoring.logging import AgentLogger
from src.utils.config import get_settings

logger = AgentLogger("api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - handles startup and shutdown events"""
    # Startup: Seed database if configured
    settings = get_settings()
    seed_mode = settings.seed_database

    logger.info("app_starting", seed_mode=seed_mode)

    if seed_mode != "never":
        try:
            from src.database.seeder import seed_database
            result = seed_database(seed_mode)
            if result.get("seeded"):
                imported = result.get("imported", {})
                logger.info(
                    "database_seeded",
                    recipes=imported.get("recipes", 0),
                    profiles=imported.get("profiles", 0),
                    ingredients=imported.get("ingredients", 0)
                )
            else:
                logger.info("database_seed_skipped", reason=result.get("reason"))
        except Exception as e:
            logger.warning("database_seed_failed", error=str(e))

    # Pre-initialize agent during startup (loads ChromaDB/ONNX models)
    logger.info("pre_initializing_agent")
    try:
        from src.api.routes import get_agent
        get_agent()  # This loads the agent, RAG, and embedding models
        logger.info("agent_ready")
    except Exception as e:
        logger.warning("agent_init_failed", error=str(e))

    yield  # App runs here

    # Shutdown
    logger.info("app_shutting_down")


app = FastAPI(
    title="Meal Planning Agent API",
    description="Multi-agent meal planning with RAG",
    version="1.0.0",
    lifespan=lifespan
)

# Get the directory where this file is located
BASE_DIR = Path(__file__).parent

# Prometheus metrics endpoint (at root for standard scraping)
@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(
        content=get_metrics(),
        media_type=get_metrics_content_type()
    )

# Mount static files (after /metrics to avoid conflict)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# Serve the chat interface at root
@app.get("/")
async def root():
    return FileResponse(BASE_DIR / "static" / "index.html")

app.include_router(router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
