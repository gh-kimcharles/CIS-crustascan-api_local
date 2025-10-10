import os
import jwt
from functools import wraps
from flask import request, jsonify

SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

def token_required(f):
    """Decorator to protect routes with JWT authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            print("❌ Token missing!")
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            current_user_id = data['user_id']
            print(f"✅ Token valid - User ID: {current_user_id}")
        except jwt.ExpiredSignatureError:
            print("❌ Token expired!")
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            print("❌ Token invalid!")
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(current_user_id, *args, **kwargs)
    
    return decorated