import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app import create_app, model_loader

# Load models before starting the app
print("🔄 Loading ML models...")
model_loader.load_models()
print("✅ Models loaded successfully!")

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)