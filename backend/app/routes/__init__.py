"""
Emarillion - Routes
"""

from .health import router as health_router
from .models import router as models_router
from .generate import router as generate_router
from .transcribe import router as transcribe_router
from .adversary import router as adversary_router
from .context import router as context_router

__all__ = [
    "health_router",
    "models_router",
    "generate_router",
    "transcribe_router",
    "adversary_router",
    "context_router",
]
