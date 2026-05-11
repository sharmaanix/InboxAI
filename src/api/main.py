""" Application Entry Point"""

from typing import List
from fastapi import FastAPI
from uvicorn import run as uvicorn_run

app = FastAPI(title="InboxAI", description="AI-Powered Email & PDF Automation System", version="0.1.0")


@app.get("/health")
async def health_check()-> dict[str, str]:
    """
    Check whether process is alive
    """
    return {"status": "ok"}

@app.get("/ready")
async def ready()-> dict[str, str]:
    """Readiness probe — can we serve traffic?

    TODO(M3): check database connectivity.
    TODO(M3): check redis connectivity.
    """
    return {"status": "ready"}
