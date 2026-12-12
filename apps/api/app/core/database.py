from collections.abc import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    """Create tables and enable pgvector extension when running on PostgreSQL."""
    if engine.dialect.name == "postgresql":
        with engine.begin() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)
    # Safe additive migration for existing SQLite/PG databases
    with engine.begin() as conn:
        if engine.dialect.name == "sqlite":
            cols = [row[1] for row in conn.execute(text("PRAGMA table_info(user_profiles)")).fetchall()]
            if cols and "avatar_url" not in cols:
                conn.execute(text("ALTER TABLE user_profiles ADD COLUMN avatar_url VARCHAR(512) DEFAULT ''"))
            ex_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(exercises)")).fetchall()]
            if ex_cols and "images" not in ex_cols:
                conn.execute(text("ALTER TABLE exercises ADD COLUMN images JSON DEFAULT '[]'"))
            if ex_cols and "tempo" not in ex_cols:
                conn.execute(text("ALTER TABLE exercises ADD COLUMN tempo VARCHAR(32) DEFAULT '3-1-1-0'"))
        elif engine.dialect.name == "postgresql":
            conn.execute(text("ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS avatar_url VARCHAR(512) DEFAULT ''"))
            conn.execute(text("ALTER TABLE exercises ADD COLUMN IF NOT EXISTS images JSON DEFAULT '[]'"))
            conn.execute(text("ALTER TABLE exercises ADD COLUMN IF NOT EXISTS tempo VARCHAR(32) DEFAULT '3-1-1-0'"))


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
