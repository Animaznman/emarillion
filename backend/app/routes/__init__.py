"""
Emarillion - Routes
"""

from .health import router as health_router
from .adversary import router as adversary_router

__all__ = [
    "health_router",
    "adversary_router",
]