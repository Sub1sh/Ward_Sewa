
import os

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, declarative_base


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./ward_sewa.db"
)

IS_SQLITE = DATABASE_URL.startswith("sqlite")


# ==========================================
# 2. DATABASE ENGINE
# ==========================================

engine_options = {
    "pool_pre_ping": True
}

if IS_SQLITE:
    engine_options["connect_args"] = {
        "check_same_thread": False,
        "timeout": 30
    }
else:
    engine_options.update({
        "pool_size": 10,
        "max_overflow": 20,
        "pool_recycle": 1800
    })

engine = create_engine(
    DATABASE_URL,
    **engine_options
)


# ==========================================
# 3. SQLITE DATABASE SETTINGS
# ==========================================

if IS_SQLITE:

    @event.listens_for(engine, "connect")
    def enable_sqlite_features(connection, record):
        cursor = connection.cursor()

        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys=ON")

        # Wait for database locks
        cursor.execute("PRAGMA busy_timeout=30000")

        cursor.close()


# ==========================================
# 4. DATABASE SESSION
# ==========================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)


# ==========================================
# 5. BASE MODEL
# ==========================================

Base = declarative_base()


# ==========================================
# 6. DATABASE DEPENDENCY
# ==========================================

def get_db():
    db = SessionLocal()

    try:
        yield db

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ==========================================
# 7. DATABASE CONNECTION CHECK
# ==========================================

def check_database_connection():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return True

    except Exception:
        return False


# ==========================================
# 8. DATABASE INFORMATION
# ==========================================

def get_database_status():
    return {
        "connected": check_database_connection(),
        "database_type": "SQLite" if IS_SQLITE else "PostgreSQL"
    }
