from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import RedirectResponse, FileResponse
import asyncio
import contextlib
import mimetypes
import os

from app.database import engine, Base
from app.migrations import run_migrations
from app.services.phone_link_sms import sync_phone_link_sms
from app.routers import diet, fitness, finance, study, ai_chat, investment, idiom, sage, dashboard, data_tools, sms, todo, finance_mentor

Base.metadata.create_all(bind=engine)
run_migrations()

app = FastAPI(title="Personal Management System", version="1.0.0")
sms_sync_task = None


async def periodic_sms_sync():
    interval = int(os.environ.get("SMS_SYNC_INTERVAL_SECONDS", "15"))
    while True:
        try:
            await asyncio.to_thread(sync_phone_link_sms)
        except Exception:
            pass
        await asyncio.sleep(interval)


@app.on_event("startup")
async def start_sms_sync():
    global sms_sync_task
    if os.environ.get("DISABLE_SMS_SYNC") != "1":
        sms_sync_task = asyncio.create_task(periodic_sms_sync())


@app.on_event("shutdown")
async def stop_sms_sync():
    if sms_sync_task:
        sms_sync_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await sms_sync_task

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=500)


@app.middleware("http")
async def add_cache_headers(request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    elif request.url.path == "/":
        response.headers["Cache-Control"] = "no-cache"
    return response

# API routes first (higher priority)
app.include_router(diet.router)
app.include_router(fitness.router)
app.include_router(finance.router)
app.include_router(study.router)
app.include_router(investment.router)
app.include_router(ai_chat.router)
app.include_router(idiom.router)
app.include_router(sage.router)
app.include_router(dashboard.router)
app.include_router(data_tools.router)
app.include_router(sms.router)
app.include_router(todo.router)
app.include_router(finance_mentor.router)

# Serve Vue frontend static files
frontend_dist_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "frontend", "dist")
static_dir = os.path.join(frontend_dist_path, "static")
index_path = os.path.join(frontend_dist_path, "index.html")
COMPRESSIBLE_STATIC_EXTENSIONS = (".css", ".html", ".js", ".json", ".map", ".svg", ".txt")


def resolve_static_path(file_path: str) -> str:
    static_root = os.path.abspath(static_dir)
    requested_path = os.path.abspath(os.path.join(static_root, file_path))
    if requested_path != static_root and requested_path.startswith(static_root + os.sep):
        return requested_path
    raise HTTPException(status_code=404)


def file_media_type(file_path: str) -> str:
    return mimetypes.guess_type(file_path)[0] or "application/octet-stream"


@app.api_route("/static/{file_path:path}", methods=["GET", "HEAD"])
def serve_static_asset(file_path: str, request: Request):
    requested_path = resolve_static_path(file_path)
    if not os.path.isfile(requested_path):
        raise HTTPException(status_code=404)

    headers = {
        "Cache-Control": "public, max-age=31536000, immutable",
        "Vary": "Accept-Encoding",
    }
    media_type = file_media_type(requested_path)
    accept_encoding = request.headers.get("accept-encoding", "")
    _, extension = os.path.splitext(requested_path)

    if extension in COMPRESSIBLE_STATIC_EXTENSIONS:
        for encoding, suffix in (("br", ".br"), ("gzip", ".gz")):
            compressed_path = requested_path + suffix
            if encoding in accept_encoding and os.path.isfile(compressed_path):
                return FileResponse(
                    compressed_path,
                    media_type=media_type,
                    headers={**headers, "Content-Encoding": encoding},
                )

    return FileResponse(requested_path, media_type=media_type, headers=headers)

@app.get("/")
def root():
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return RedirectResponse(url="/static/index.html")

@app.get("/health")
def health_check():
    return {"status": "healthy"}

# Vue history mode fallback - serve index.html for all unmatched routes
@app.get("/{path:path}")
def serve_vue_app(path: str):
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return RedirectResponse(url="/static/index.html")
