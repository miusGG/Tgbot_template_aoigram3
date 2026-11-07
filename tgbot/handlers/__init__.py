from .admin import admin_router
from .user import user_router
from .webapp import webapp_router

routers_list = [admin_router, webapp_router, user_router]

__all__ = ["routers_list"]
