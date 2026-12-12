import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from . import auth, events, bookings
from .db import initialize


def create_app(database_path: str, secret: str) -> FastAPI:
    if len(secret) < 32:
        raise ValueError('EVENTFLOW_SECRET must contain at least 32 characters')
    initialize(database_path)
    app = FastAPI(title='EventFlow API', version='1.0.0')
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
