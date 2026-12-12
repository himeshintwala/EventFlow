import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from . import auth, events, bookings
from .db import initialize


def create_app(database_path: str, secret: str) -> FastAPI:
    if len(secret) < 32:
        raise ValueError('EVENTFLOW_SECRET must contain at least 32 characters')
    initialize(database_path)
    app = FastAPI(title='EventFlow API', version='1.0.0')
    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, exc: RequestValidationError):
        # Never echo raw inputs, which may include credentials.
        safe_errors = [{key: error[key] for key in ('loc', 'msg', 'type')} for error in exc.errors()]
        return JSONResponse(status_code=422, content={'detail': safe_errors})

    app.state.database_path = database_path
    app.state.secret = secret
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
    return app


def from_env():
    app = create_app(os.getenv('EVENTFLOW_DB', 'data/eventflow.sqlite3'), os.environ['EVENTFLOW_SECRET'])
    dist = Path(__file__).resolve().parents[2] / 'frontend' / 'dist'
    if dist.is_dir():
        app.mount('/', StaticFiles(directory=dist, html=True), name='frontend')
    return app
