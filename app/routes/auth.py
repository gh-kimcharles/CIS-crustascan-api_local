from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta
import traceback
import jwt
import os

from app.database import get_db
from app.middleware.auth import token_required

auth_bp = Blueprint('auth', __name__)
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.json
        
        required = ['email', 'password', 'firstName', 'lastName', 'username']
        if not all(field in data for field in required):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Password validation
        password = data['password']
        if len(password) < 8:
            return jsonify({'error': 'Password must be at least 8 characters'}), 400
        if not any(c.isupper() for c in password):
            return jsonify({'error': 'Password must contain uppercase letter'}), 400
        if not any(c.isdigit() for c in password):
            return jsonify({'error': 'Password must contain a number'}), 400
        
        password_hash = generate_password_hash(password)
        
        conn = get_db()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cur = conn.cursor()
        
        try:
            cur.execute("""
                INSERT INTO users (email, username, password_hash, first_name, last_name, 
                                   birthday, gender, location, role, image_path)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, email, username, first_name, last_name
            """, (
                data['email'],
                data['username'],
                password_hash,
                data['firstName'],
                data['lastName'],
                data.get('birthday'),
                data.get('gender'),
                data.get('location'),
                data.get('role'),
                data.get('imagePath', 'assets/images/user/default_profile.png')
            ))
            
            user = cur.fetchone()
            conn.commit()
            
            return jsonify({
                'success': True,
                'message': 'User registered successfully',
                'user': {
                    'id': str(user[0]),
                    'email': user[1],
                    'username': user[2],
                    'firstName': user[3],
                    'lastName': user[4]
                }
            }), 201
            
        except Exception as e:
            conn.rollback()
            error_msg = str(e).lower()
            if 'email' in error_msg or 'duplicate' in error_msg:
                return jsonify({'error': 'Email or username already exists'}), 409
            return jsonify({'error': 'Registration failed'}), 400
        
        finally:
            cur.close()
            conn.close()
            
    except Exception as e:
        print(f"Registration error: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user and return JWT token"""
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        conn = get_db()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT id, email, username, password_hash, first_name, last_name,
                   birthday, gender, location, role, image_path
            FROM users WHERE email = %s
        """, (email,))
        
        user = cur.fetchone()
        
        if not user or not check_password_hash(user['password_hash'], password):
            cur.close()
            conn.close()
            return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
        
        # Get favorites
        cur.execute("SELECT species_id FROM favorites WHERE user_id = %s", (user['id'],))
        favorites = [row['species_id'] for row in cur.fetchall()]
        
        # Get history
        cur.execute("""
            SELECT id, date, image_path, name, confidence, species_id
            FROM history WHERE user_id = %s
            ORDER BY date DESC
        """, (user['id'],))
        history = cur.fetchall()
        
        cur.close()
        conn.close()
        
        # Generate JWT token
        token = jwt.encode({
            'user_id': str(user['id']),
            'email': user['email'],
            'exp': datetime.utcnow() + timedelta(days=30)
        }, SECRET_KEY, algorithm="HS256")
        
        return jsonify({
            'success': True,
            'token': token,
            'user': {
                'id': str(user['id']),
                'email': user['email'],
                'username': user['username'],
                'firstName': user['first_name'],
                'lastName': user['last_name'],
                'birthday': str(user['birthday']) if user['birthday'] else '',
                'gender': user['gender'] or '',
                'location': user['location'] or '',
                'role': user['role'] or '',
                'imagePath': user['image_path'] or 'assets/images/user/default_profile.png',
                'favorites': favorites,
                'history': [
                    {
                        'id': h['id'],
                        'date': h['date'].isoformat(),
                        'imagePath': h['image_path'],
                        'name': h['name'],
                        'confidence': h['confidence'],
                        'speciesId': h['species_id']
                    }
                    for h in history
                ]
            }
        }), 200
        
    except Exception as e:
        print(f"Login error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@auth_bp.route('/update-password', methods=['PUT'])
@token_required
def update_password(current_user_id):
    """Update user password"""
    try:
        data = request.json
        current_password = data.get('oldPassword')
        new_password = data.get('newPassword')
        
        if not current_password or not new_password:
            return jsonify({'success': False, 'error': 'Current and new passwords required'}), 400
        
        # Validate new password
        if len(new_password) < 8:
            return jsonify({'success': False, 'error': 'Password must be at least 8 characters'}), 400
        if not any(c.isupper() for c in new_password):
            return jsonify({'success': False, 'error': 'Password must contain uppercase letter'}), 400
        if not any(c.isdigit() for c in new_password):
            return jsonify({'success': False, 'error': 'Password must contain a number'}), 400
        
        conn = get_db()
        cur = conn.cursor()
        
        cur.execute("SELECT password_hash FROM users WHERE id = %s", (current_user_id,))
        result = cur.fetchone()
        
        if not result or not check_password_hash(result[0], current_password):
            cur.close()
            conn.close()
            return jsonify({'success': False, 'error': 'Invalid old password'}), 401
        
        new_hash = generate_password_hash(new_password)
        cur.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_hash, current_user_id))
        conn.commit()
        
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Password updated successfully'}), 200
        
    except Exception as e:
        print(f"Update password error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500