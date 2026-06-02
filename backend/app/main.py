from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text

from . import models  # noqa: F401 — register tables on Base.metadata
from .auth import require_auth
from .database import Base, engine
from .routers import auth as auth_router
from .routers import folders as folders_router
from .routers import maps as maps_router

# Create tables on boot (SQLite, single user — no migration framework yet).
Base.metadata.create_all(bind=engine)


def _migrate() -> None:
    """Tiny idempotent migrations for existing SQLite DBs (no Alembic)."""
    with engine.begin() as conn:
        cols = {
            row[1]
            for row in conn.execute(text("PRAGMA table_info(folders)")).fetchall()
        }
        if "parent_id" not in cols:
            conn.execute(
                text(
                    "ALTER TABLE folders ADD COLUMN parent_id INTEGER "
                    "REFERENCES folders(id) ON DELETE CASCADE"
                )
            )


_migrate()

app = FastAPI(title="mindmap-online")

# Dev CORS: Vite on 5173. Tighten/remove in prod (same-origin via Nginx).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router.router)
app.include_router(folders_router.router)
app.include_router(maps_router.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/me")
def me(_: str = Depends(require_auth)):
    """Protected ping — confirms the auth guard works."""
    return {"authenticated": True}
