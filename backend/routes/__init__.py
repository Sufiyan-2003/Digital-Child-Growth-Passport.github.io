# Routes package initialization
from .auth import auth_bp
from .dashboard import dashboard_bp
from .ai_model import ai_bp

__all__ = ['auth_bp', 'dashboard_bp', 'ai_bp']