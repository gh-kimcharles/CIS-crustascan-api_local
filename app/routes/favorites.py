from flask import Blueprint, jsonify
import traceback

from app.database import get_db
from app.middleware.auth import token_required

favorites_bp = Blueprint('favorites', __name__)

@favorites_bp.route('', methods=['GET'])
@token_required
def get_favorites(current_user_id):
    """Get user's favorite species"""
    try:
        conn = get_db()
        cur = conn.cursor()
        
        cur.execute("SELECT species_id FROM favorites WHERE user_id = %s", (current_user_id,))
        favorites = [row[0] for row in cur.fetchall()]
        
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'favorites': favorites}), 200
        
    except Exception as e:
        print(f"Get favorites error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@favorites_bp.route('/<species_id>', methods=['POST'])
@token_required
def toggle_favorite(current_user_id, species_id):
    """Toggle favorite (add or remove)"""
    try:
        print(f"🔍 Toggle favorite called - User: {current_user_id}, Species: {species_id}")
        conn = get_db()
        cur = conn.cursor()
        
        # Check if exists
        cur.execute("""
            SELECT id FROM favorites 
            WHERE user_id = %s AND species_id = %s
        """, (current_user_id, species_id))
        
        existing = cur.fetchone()
        
        if existing:
            # Remove
            cur.execute("""
                DELETE FROM favorites
                WHERE user_id = %s AND species_id = %s
            """, (current_user_id, species_id))
            action = 'removed'
            print(f"✅ Favorite removed: {species_id}")
        else:
            # Add
            cur.execute("""
                INSERT INTO favorites (user_id, species_id)
                VALUES (%s, %s)
            """, (current_user_id, species_id))
            action = 'added'
            print(f"✅ Favorite added: {species_id}")
        
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'action': action}), 200
        
    except Exception as e:
        print(f"Toggle favorite error: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500