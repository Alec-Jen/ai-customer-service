from .auth import router as auth_router
from .user import router as user_router
from .chat import router as chat_router
from .admin import router as admin_router
from .product import router as product_router
from .service import router as service_router
from .lead import router as lead_router
from .order import router as order_router
from .quote import router as quote_router
from .ticket import router as ticket_router
from .category import router as category_router
from .knowledge import router as knowledge_router
from .template import router as template_router

__all__ = [
    "auth_router",
    "user_router",
    "chat_router",
    "admin_router",
    "product_router",
    "service_router",
    "lead_router",
    "order_router",
    "quote_router",
    "ticket_router",
    "category_router",
    "knowledge_router",
    "template_router"
]
