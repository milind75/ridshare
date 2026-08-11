from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
from app.config import settings
from app.routes.user_routes import router as user_router
from app.routes.ride_routes import router as ride_router
from app.routes.ride_request_routes import router as ride_request_router
from app.routes.map_routes import router as map_router
from app.logger import app_logger

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    debug=settings.debug
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup and Shutdown Events
@app.on_event("startup")
async def startup_event():
    """Log application startup"""
    app_logger.info("=" * 50)
    app_logger.info(f"🚀 {settings.api_title} v{settings.api_version} starting...")
    app_logger.info(f"Debug mode: {settings.debug}")
    app_logger.info("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    """Log application shutdown"""
    app_logger.info("=" * 50)
    app_logger.info("🛑 Application shutting down...")
    app_logger.info("=" * 50)


# Global Exception Handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with logging"""
    app_logger.error(
        f"HTTP Exception | Status: {exc.status_code} | Path: {request.url.path} | Detail: {exc.detail}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions with logging"""
    app_logger.error(
        f"Unhandled Exception | Path: {request.url.path} | Error: {str(exc)}",
        exc_info=True
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

app.include_router(user_router, prefix="/users")
app.include_router(ride_router, prefix="/api")
app.include_router(ride_request_router, prefix="/api")
app.include_router(map_router, prefix="/maps")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": settings.api_title}