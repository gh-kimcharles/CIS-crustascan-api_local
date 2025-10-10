from flask import Blueprint, send_from_directory, jsonify
import os

uploads_bp = Blueprint('uploads', __name__)
UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '/app/uploads')

@uploads_bp.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files (profile images, history images, etc.)"""
    try:
        return send_from_directory(UPLOAD_FOLDER, filename)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404