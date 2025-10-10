# Routes package
from app.routes.predict import predict_bp
from app.routes.auth import auth_bp
from app.routes.user import user_bp
from app.routes.favorites import favorites_bp
from app.routes.history import history_bp
from app.routes.uploads import uploads_bp
from app.routes.health import health_bp

__all__ = [
    'predict_bp',
    'auth_bp',
    'user_bp',
    'favorites_bp',
    'history_bp',
    'uploads_bp',
    'health_bp'
]