from flask import Blueprint, send_from_directory, jsonify, make_response
import os

uploads_bp = Blueprint('uploads', __name__)
UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '/app/uploads')

@uploads_bp.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files (profile images, history images, etc.)"""
    try:
        # Validate filename to prevent directory traversal attacks
        if '..' in filename or filename.startswith('/'):
            return jsonify({'error': 'Invalid filename'}), 400
        
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        
        # Check if file exists
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        # Create response with proper headers
        response = make_response(send_from_directory(
            UPLOAD_FOLDER, 
            filename,
            mimetype='image/jpeg'  # Explicitly set mimetype
        ))
        
        # Add headers to improve image loading
        response.headers['Cache-Control'] = 'public, max-age=31536000'  # Cache for 1 year
        response.headers['Connection'] = 'keep-alive'
        response.headers['Accept-Ranges'] = 'bytes'
        response.headers['Access-Control-Allow-Origin'] = '*'  # Allow CORS
        
        return response
        
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        print(f"❌ Error serving file {filename}: {e}")
        return jsonify({'error': str(e)}), 500