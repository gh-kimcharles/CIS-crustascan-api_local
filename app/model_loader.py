import os
from tensorflow.keras.models import load_model
from joblib import load

# Always resolve relative to the project root
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_FILE = os.path.join(MODEL_DIR, "_model.keras")
KMEANS_FILE = os.path.join(MODEL_DIR, "_kmeans.pkl")
SCALER_FILE = os.path.join(MODEL_DIR, "_scaler.pkl")

model = None
scaler = None
kmeans = None

def load_models():
    """Load models from local /models directory"""
    global model, scaler, kmeans

    print("Current working dir:", os.getcwd())
    print("Resolved model paths:", MODEL_FILE, KMEANS_FILE, SCALER_FILE)

    if not os.path.exists(MODEL_FILE):
        raise FileNotFoundError(f"Missing CNN model file: {MODEL_FILE}")
    if not os.path.exists(KMEANS_FILE):
        raise FileNotFoundError(f"Missing KMeans model file: {KMEANS_FILE}")
    if not os.path.exists(SCALER_FILE):
        raise FileNotFoundError(f"Missing Scaler file: {SCALER_FILE}")

    print("📂 Loading models from local /models directory...")
    model = load_model(MODEL_FILE)
    scaler = load(SCALER_FILE)
    kmeans = load(KMEANS_FILE)
    print("✅ Models successfully loaded from local storage.")

    return model, scaler, kmeans
