from fastapi import FastAPI

from database import Base, engine, wait_for_db
from routers import tasks

app = FastAPI(
    title="Tasks API - Demo Podman",
    description="Exposición sobre Podman",
    version="1.0.0",
)

app.include_router(tasks.router)


@app.on_event("startup")
def on_startup():
    wait_for_db()
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok"}