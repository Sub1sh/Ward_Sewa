
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routes import public, admin, chat


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Ward Sewa API",
    description=(
        "Digital Municipality and Citizen Service Platform "
        "for Nepal."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# API ROUTERS
# ==========================================

app.include_router(
    public.router,
    prefix="/api",
    tags=["Public Services"]
)

app.include_router(
    admin.router,
    prefix="/api",
    tags=["Administration"]
)

app.include_router(
    chat.router,
    prefix="/api",
    tags=["AI Assistant"]
)


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def root():
    return {
        "message": "Ward Sewa API is running",
        "version": "1.0.0",
        "status": "active"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "application": "Ward Sewa"
    }
