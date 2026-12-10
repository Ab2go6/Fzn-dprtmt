from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exception_handlers import http_exception_handler
from starlette.exceptions import HTTPException as StarletteHTTPException
import time
import uuid

from app.core.config import get_settings
from app.core.database import init_db
from app.core.exceptions import AppException
from app.api.v1.router import api_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()

    # Create default admin user if not exists
    from app.core.database import AsyncSessionLocal
    from app.models.user import User, UserRole, UserStatus
    from app.core.security import get_password_hash
    from sqlalchemy import select

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.username == "admin"))
        admin = result.scalar_one_or_none()

        if not admin:
            admin = User(
                email="admin@fouzana.ma",
                username="admin",
                hashed_password=get_password_hash("Admin123!"),
                full_name="Administrateur FOUZANA",
                role=UserRole.SUPER_ADMIN,
                status=UserStatus.ACTIVE,
                is_superuser=True,
                is_verified=True,
                language="fr",
            )
            db.add(admin)
            await db.commit()
            print("✅ Default admin user created: admin / Admin123!")

    print("🚀 FOUZANA ERP Backend started")
    print(f"📖 API Docs: http://localhost:8000/docs")
    print(f"🔧 Environment: {settings.ENVIRONMENT}")

    yield

    # Shutdown
    print("👋 FOUZANA ERP Backend shutting down")


app = FastAPI(
    title="FOUZANA ERP API",
    description="Premium ERP for Food Trading Business - Multi-language, Multi-currency, Full Traceability",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count", "X-Page-Count"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    request_id = str(uuid.uuid4())[:8]
    request.state.request_id = request_id

    response = await call_next(request)

    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-Request-ID"] = request_id
    return response


# Exception handlers
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "code": exc.code,
            "detail": getattr(exc, "detail", None),
        },
        headers=exc.headers,
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "code": "HTTP_ERROR"},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    # Log the error
    print(f"❌ Unhandled exception: {exc}")
    import traceback
    traceback.print_exc()

    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "code": "INTERNAL_ERROR"},
    )


# Health check
@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "timestamp": time.time(),
    }


# API routes
app.include_router(api_router, prefix="/api/v1")


# Root
@app.get("/", tags=["Root"])
async def root():
    return {
        "name": "FOUZANA ERP API",
        "version": "1.0.0",
        "description": "Premium ERP for Food Trading Business",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)