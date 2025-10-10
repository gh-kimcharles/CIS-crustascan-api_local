from flask import Blueprint, jsonify
from datetime import datetime

from app.database import get_db
from app import model_loader

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    db_healthy = False
    try:
        conn = get_db()
        if conn:
            conn.close()
            db_healthy = True
    except:
        pass
    
    return jsonify({
        'status': 'healthy' if db_healthy else 'degraded',
        'timestamp': datetime.now().isoformat(),
        'database': 'connected' if db_healthy else 'disconnected',
        'models_loaded': model_loader.model is not None and 
                        model_loader.scaler is not None and 
                        model_loader.kmeans is not None
    }), 200 if db_healthy else 503