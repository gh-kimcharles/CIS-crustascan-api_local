from flask import Blueprint, request, jsonify, send_from_directory
from psycopg2.extras import RealDictCursor
import traceback
import base64
import os

from app.database import get_db
from app.middleware.auth import token_required

user_bp = Blueprint('user', __name__)
UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '/app/uploads')

@user_bp.route('/profile', methods=['GET'])
@token_required
def get_user(current_user_id):
    """Get current user profile"""
    try:
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT id, email, username, first_name, last_name,
                   birthday, gender, location, role, image_path
            FROM users WHERE id = %s
        """, (current_user_id,))
        
        user = cur.fetchone()
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        cur.execute("SELECT species_id FROM favorites WHERE user_id = %s", (current_user_id,))
        favorites = [row['species_id'] for row in cur.fetchall()]
        
        # Get history
        cur.execute("""
            SELECT id, date, image_path, name, confidence, species_id
            FROM history WHERE user_id = %s
            ORDER BY date DESC
        """, (current_user_id,))
        history = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify({
            'success': True,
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
        print(f"Get user error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@user_bp.route('/profile', methods=['PUT'])
@token_required
def update_user(current_user_id):
    """Update user profile"""
    try:
        data = request.json
        
        conn = get_db()
        cur = conn.cursor()
        
        update_fields = []
        values = []
        
        field_mapping = {
            'firstName': 'first_name',
            'lastName': 'last_name',
            'birthday': 'birthday',
            'gender': 'gender',
            'location': 'location',
            'role': 'role',
            'username': 'username',
            'email': 'email',
            'imagePath': 'image_path'
        }
        
        for json_field, db_field in field_mapping.items():
            if json_field in data and data[json_field]:
                update_fields.append(f"{db_field} = %s")
                values.append(data[json_field])
        
        if not update_fields:
            return jsonify({'success': True, 'message': 'No fields to update'}), 200
        
        values.append(current_user_id)
        
        query = f"""
            UPDATE users 
            SET {', '.join(update_fields)}
            WHERE id = %s
        """
        
        cur.execute(query, values)
        conn.commit()
        
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'message': 'User updated successfully'}), 200
        
    except Exception as e:
        print(f"Update user error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@user_bp.route('/profile/image', methods=['POST'])
@token_required
def upload_profile_image(current_user_id):
    """Upload profile image"""
    try:
        data = request.json
        base64_image = data.get('image')
        
        if not base64_image:
            return jsonify({'success': False, 'error': 'No image provided'}), 400
        
        if base64_image.startswith('data:image'):
            base64_data = base64_image.split(',')[1]
        else:
            base64_data = base64_image
        
        image_data = base64.b64decode(base64_data)
        
        filename = f"profile_{current_user_id}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        image_url = f"/uploads/{filename}"
        
        conn = get_db()
        cur = conn.cursor()
        cur.execute("UPDATE users SET image_path = %s WHERE id = %s", (image_url, current_user_id))
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Image uploaded successfully',
            'imagePath': image_url
        }), 200
        
    except Exception as e:
        print(f"Upload error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500