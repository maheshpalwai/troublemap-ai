from fastapi import FastAPI

from backend.core.config import get_settings
from backend.api.routes import router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise knowledge and troubleshooting intelligence API.",
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}