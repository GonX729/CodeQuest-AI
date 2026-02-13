"""
CodeQuest AI - API Module
==========================
Main API module exports.
"""

from app.api.routes import api_router
from app.api.deps import (
    get_current_user,
    get_current_active_user,
    get_current_verified_user,
    get_optional_user,
    require_role,
    require_roles,
    check_rate_limit,
)


__all__ = [
    "api_router",
    "get_current_user",
    "get_current_active_user",
    "get_current_verified_user",
    "get_optional_user",
    "require_role",
    "require_roles",
    "check_rate_limit",
]
