"""
Emarillion - FastAPI Backend
A Fabula Ultima GM toolkit backend powered by FastAPI.
"""

from .routes.health import router as health_router
from .routes.adversary import router as adversary_router

__all__ = [
    "health_router",
    "adversary_router",
]
