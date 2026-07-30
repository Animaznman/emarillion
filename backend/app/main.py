"""
Emarillion - FastAPI Backend
A Fabula Ultima GM toolkit backend powered by FastAPI.
"""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from backend.database import Base, engine, SessionLocal
from backend.models import Character, Adversary, Combat
from backend.app.middleware.logging_middleware import LoggingMiddleware
from backend.app.middleware.error_handler import register_error_handlers

from backend.app.routes.health import router as health_router
from backend.app.routes.adversary import router as adversary_router


def create_app() -> FastAPI:
	app = FastAPI(title="Emarillion API")

	# Register middleware and error handlers
	app.add_middleware(LoggingMiddleware)
	register_error_handlers(app)

	# Include routers
	app.include_router(health_router)
	app.include_router(adversary_router, prefix="/adversaries", tags=["adversaries"])

	return app


app = create_app()


@app.on_event("startup")
def on_startup():
	# Ensure database tables exist
	Base.metadata.create_all(bind=engine)


@app.get("/", include_in_schema=False)
def root():
	return JSONResponse({"status": "ok", "detail": "Emarillion backend running"})
