"""
CodeQuest AI - Main Application
================================
FastAPI application entry point with middleware and lifecycle management.
Uses MongoDB/Beanie for data persistence.
"""



from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import structlog
import time

from app.core import settings, MongoDB, init_db, close_db
from app.core.redis import redis_client
from app.api import api_router
from app.schemas import HealthCheck, ErrorResponse


# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting CodeQuest AI API", env=settings.app_env)
    
    # Initialize MongoDB connection
    try:
        await MongoDB.connect()
        logger.info("MongoDB connected and initialized")
    except Exception as e:
        logger.error("MongoDB connection failed", error=str(e))
        raise  # MongoDB is required for this application
    
    # Connect to Redis (optional)
    if settings.redis_url:
        try:
            await redis_client.connect()
            logger.info("Redis connected - caching enabled")
        except Exception as e:
            logger.warning("Redis connection failed - caching disabled", error=str(e))
    else:
        logger.info("Redis not configured - running without caching")
    
    yield
    
    # Shutdown
    logger.info("Shutting down CodeQuest AI API")
    
    # Close Redis connection
    try:
        await redis_client.disconnect()
    except Exception:
        pass
    
    # Close MongoDB connection
    try:
        await MongoDB.disconnect()
    except Exception:
        pass
    
    logger.info("Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
    🎮 **CodeQuest AI** - An AI-powered coding game platform for students.
    
    ## Features
    
    * **6 Game Modes** - Code Maze, Bug Hunter, Algo Rush, Syntax Clash, Build & Run, AI Duel
    * **AI Tutor** - Real-time code analysis and personalized feedback
    * **Gamification** - XP, levels, badges, and leaderboards
    * **Real-time PvP** - Compete with other coders in live battles
    
    ## Authentication
    
    This API uses JWT Bearer tokens for authentication. Include your token in the
    `Authorization` header as `Bearer <token>`.
    """,
    version="1.0.0",
    docs_url="/docs" if settings.is_development else None,
    redoc_url="/redoc" if settings.is_development else None,
    openapi_url="/openapi.json" if settings.is_development else None,
    lifespan=lifespan,
)


# ========================
# Middleware (order matters - last added runs first)
# ========================

# Request ID and timing middleware (runs after CORS)
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Add request ID and timing to all requests."""
    import uuid
    
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    # Add request ID to state
    request.state.request_id = request_id
    
    # Process request
    response = await call_next(request)
    
    # Add headers
    process_time = time.time() - start_time
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = str(round(process_time * 1000, 2))
    
    # Log request (skip OPTIONS for cleaner logs)
    if request.method != "OPTIONS":
        logger.info(
            "Request completed",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            process_time_ms=round(process_time * 1000, 2),
        )
    
    return response


# Gzip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS middleware (must be added last so it runs first)
# This handles preflight OPTIONS requests before any other middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-Process-Time"],
    max_age=86400,  # Cache preflight for 24 hours
)


# ========================
# Exception Handlers
# ========================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with detailed response."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "message": "Validation error",
            "error_code": "VALIDATION_ERROR",
            "details": {"errors": errors},
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle uncaught exceptions."""
    request_id = getattr(request.state, "request_id", "unknown")
    
    logger.error(
        "Unhandled exception",
        request_id=request_id,
        error=str(exc),
        exc_info=True,
    )
    
    if settings.is_development:
        # Return detailed error in development
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": str(exc),
                "error_code": "INTERNAL_ERROR",
                "details": {"request_id": request_id},
            }
        )
    else:
        # Return generic error in production
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": "An internal error occurred",
                "error_code": "INTERNAL_ERROR",
                "details": {"request_id": request_id},
            }
        )


# ========================
# Routes
# ========================

# Include API routes
app.include_router(api_router)


@app.get(
    "/",
    tags=["Root"],
    summary="API Root"
)
async def root():
    """Welcome endpoint with API info."""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "description": "AI-powered coding game platform",
        "docs": "/docs" if settings.is_development else None,
    }


@app.get(
    "/health",
    response_model=HealthCheck,
    tags=["Health"],
    summary="Health Check"
)
async def health_check():
    """
    Health check endpoint for monitoring.
    
    Returns the status of the API and its dependencies.
    """
    # Check Redis
    redis_status = "connected"
    try:
        redis = await redis_client.connect()
        await redis.client.ping()
    except Exception:
        redis_status = "disconnected"
    
    # Check MongoDB
    db_status = "connected"
    try:
        from app.core.mongodb import MongoDB
        if MongoDB.client:
            await MongoDB.client.admin.command('ping')
        else:
            db_status = "disconnected"
    except Exception:
        db_status = "disconnected"
    
    return HealthCheck(
        status="healthy" if db_status == "connected" else "unhealthy",
        version="1.0.0",
        environment=settings.app_env,
        database=db_status,
        redis=redis_status,
    )


@app.get(
    "/health/ready",
    tags=["Health"],
    summary="Readiness Check"
)
async def readiness_check():
    """
    Readiness check for Kubernetes.
    
    Returns 200 if the application is ready to serve traffic.
    """
    return {"status": "ready"}


@app.get(
    "/health/live",
    tags=["Health"],
    summary="Liveness Check"
)
async def liveness_check():
    """
    Liveness check for Kubernetes.
    
    Returns 200 if the application is alive.
    """
    return {"status": "alive"}
