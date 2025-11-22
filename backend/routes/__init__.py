from .auth import router as auth_router
from .cycles import router as cycles_router
from .quotas import router as quotas_router
from .payments import router as payments_router
from .draws import router as draws_router
from .ranking import router as ranking_router
from .prizes import router as prizes_router
from .audit import router as audit_router
from .support import router as support_router

__all__ = [
    "auth_router",
    "cycles_router",
    "quotas_router",
    "payments_router",
    "draws_router",
    "ranking_router",
    "prizes_router",
    "audit_router",
    "support_router"
]