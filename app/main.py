from fastapi import FastAPI

from .routes import contacts

app = FastAPI(
    title="Contacts API",
    version="1.0.0",
    description="REST API for managing contacts (FastAPI + SQLAlchemy + PostgreSQL).",
)

app.include_router(contacts.router)


@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "docs": "/docs"}
