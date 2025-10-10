from flask import Blueprint, request, jsonify
import numpy as np
import tensorflow as tf
import base64
from io import BytesIO
from PIL import Image
import traceback
import cv2

from app.crustacean_identifier_system import CrustaceanIdentifierSystem
from app import model_loader

predict_bp = Blueprint('predict', __name__)
crustacean_system = CrustaceanIdentifierSystem()

@predict_bp.route('/predict', methods=['POST'])
def predict():
    """ML prediction endpoint - no authentication required"""
    try:
        if not model_loader.model or not model_loader.scaler or not model_loader.kmeans:
            return jsonify({'error': 'Models are not loaded'}), 500

        data = request.json
        if 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400

        # Decode base64 image
        image_data = base64.b64decode(data['image'])
        image = Image.open(BytesIO(image_data)).convert('RGB')
        image = np.array(image)

        # Extract handcrafted features
        combined_features = crustacean_system.extract_combined_features(image)
        features_scaled = model_loader.scaler.transform([combined_features])
        cluster_label = model_loader.kmeans.predict(features_scaled)[0]
        cluster_input = tf.keras.utils.to_categorical(
            [cluster_label], num_classes=model_loader.kmeans.n_clusters
        )

        # Preprocess for CNN
        img_resized = cv2.resize(image, crustacean_system.img_size)
        img_normalized = img_resized / 255.0
        img_batch = np.expand_dims(img_normalized, axis=0)

        prediction = model_loader.model.predict({
            "image_input": img_batch,
            "cluster_input": cluster_input
        })
        predicted_class = np.argmax(prediction)
        confidence = float(np.max(prediction))

        return jsonify({
            "class": crustacean_system.class_names[predicted_class],
            "confidence": round(confidence, 4)
        })

    except Exception as e:
        print("❌ Exception during prediction")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500