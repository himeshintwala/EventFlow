from fastapi import FastAPI


def create_app(database_path: str, secret: str) -> FastAPI:
    return FastAPI(title="EventFlow API")
