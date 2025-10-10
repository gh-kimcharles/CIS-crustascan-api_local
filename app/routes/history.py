from flask import Blueprint, request, jsonify
from psycopg2.extras import RealDictCursor
from datetime import datetime
import traceback
import base64
import os
import uuid

from app.database import get_db
from app.middleware.auth import token_required

history_bp = Blueprint('history', __name__)
UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '/app/uploads')

@history_bp.route('', methods=['GET'])
@token_required
def get_history(current_user_id):
    """Get user's prediction history"""
    try:
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT id, date, image_path, name, confidence, species_id
            FROM history 
            WHERE user_id = %s
            ORDER BY date DESC
        """, (current_user_id,))
        
        history = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify({
            'success': True,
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
        }), 200
        
    except Exception as e:
        print(f"Get history error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@history_bp.route('', methods=['POST'])
@token_required
def add_history(current_user_id):
    """Add prediction to history"""
    try:
        data = request.json
        
        # Save image if provided as base64 or file path
        image_path = data.get('imagePath')
        
        if not image_path:
            return jsonify({'success': False, 'error': 'No image path provided'}), 400
        
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Parse date - handle both formats
        date_str = data.get('date')
        if date_str:
            try:
                # Try ISO format first
                date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            except:
                # Fall back to datetime.now()
                date_obj = datetime.now()
        else:
            date_obj = datetime.now()
        
        cur.execute("""
            INSERT INTO history (user_id, date, image_path, name, confidence, species_id)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, date, image_path, name, confidence, species_id
        """, (
            current_user_id,
            date_obj,
            image_path,
            data['name'],
            data['confidence'],
            data['speciesId']
        ))
        
        history = cur.fetchone()
        conn.commit()
        
        cur.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Added to history',
            'history': {
                'id': history['id'],
                'date': history['date'].isoformat(),
                'imagePath': history['image_path'],
                'name': history['name'],
                'confidence': history['confidence'],
                'speciesId': history['species_id']
            }
        }), 201
        
    except Exception as e:
        print(f"Add history error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@history_bp.route('/<int:history_id>', methods=['DELETE'])
@token_required
def delete_history(current_user_id, history_id):
    """Delete history item"""
    try:
        conn = get_db()
        cur = conn.cursor()
        
        cur.execute("""
            DELETE FROM history
            WHERE id = %s AND user_id = %s
        """, (history_id, current_user_id))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'message': 'History item deleted'}), 200
        
    except Exception as e:
        print(f"Delete history error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@history_bp.route('/clear', methods=['DELETE'])
@token_required
def clear_history(current_user_id):
    """Clear all history for user"""
    try:
        conn = get_db()
        cur = conn.cursor()
        
        cur.execute("""
            DELETE FROM history WHERE user_id = %s
        """, (current_user_id,))
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'message': 'History cleared'}), 200
        
    except Exception as e:
        print(f"Clear history error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500
    
@history_bp.route('/image', methods=['POST'])
@token_required
def upload_history_image(current_user_id):
    """Upload history image"""
    try:
        data = request.json
        base64_image = data.get('image')
        
        if not base64_image:
            return jsonify({'success': False, 'error': 'No image provided'}), 400
        
        # Handle base64 data URL format
        if base64_image.startswith('data:image'):
            base64_data = base64_image.split(',')[1]
        else:
            base64_data = base64_image
        
        image_data = base64.b64decode(base64_data)
        
        # Generate unique filename for history image
        filename = f"history_{current_user_id}_{uuid.uuid4().hex[:8]}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        image_url = f"/uploads/{filename}"
        
        return jsonify({
            'success': True,
            'message': 'History image uploaded successfully',
            'imagePath': image_url
        }), 200
        
    except Exception as e:
        print(f"History image upload error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500