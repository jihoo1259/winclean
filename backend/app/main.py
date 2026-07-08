from __future__ import annotations

import threading
import webbrowser
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import CleanupRequest
from app.services.cleanup_service import run_cleanup
from app.services.recommend_service import build_recommendations
from app.services.rules_service import load_rules
from app.services.scan_service import get_scan_result


BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"
DASHBOARD_URL = "http://localhost:3000"


@asynccontextmanager
async def lifespan(app: FastAPI):
    threading.Timer(1.5, lambda: webbrowser.open(DASHBOARD_URL)).start()
    yield


app = FastAPI(
    title="KISA Windows Cleaner Local API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_model=None)
def index():
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {
        "message": "Frontend build not found. Run `npm run build` in the frontend folder or open the API docs at /docs."
    }


@app.get("/scan")
def scan(mock: bool = Query(default=False)) -> dict[str, object]:
    result = get_scan_result(mock=mock)
    return result.model_dump()


@app.get("/rules")
def rules() -> list[dict[str, object]]:
    return [rule.model_dump() for rule in load_rules()]


@app.get("/recommend")
def recommend(mock: bool = Query(default=False)) -> dict[str, object]:
    scan_result = get_scan_result(mock=mock)
    return build_recommendations(scan_result, load_rules())


@app.post("/cleanup")
def cleanup(payload: CleanupRequest) -> dict[str, object]:
    return run_cleanup(payload).model_dump()
