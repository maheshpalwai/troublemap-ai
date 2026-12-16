
from fastapi import FastAPI

app = FastAPI(
    title="TroubleMap API",
    description="Enterprise Knowledge and Troubleshooting Intelligence",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to TroubleMap API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
