from flask import Flask
from flask_cors import CORS

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    CORS(app)
    
    # Register blueprints
    from app.routes.predict import predict_bp
    from app.routes.auth import auth_bp
    from app.routes.user import user_bp
    from app.routes.favorites import favorites_bp
    from app.routes.history import history_bp
    from app.routes.uploads import uploads_bp
    from app.routes.health import health_bp
    
    app.register_blueprint(predict_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(favorites_bp, url_prefix='/user/favorites')
    app.register_blueprint(history_bp, url_prefix='/history')
    app.register_blueprint(uploads_bp)
    app.register_blueprint(health_bp)
    
    return app