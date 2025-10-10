# Crustacean Identifier API

A Flask-based image classification API that identifies crustacean species using a CNN and clustering model.

## Project Structure

- `app/`: Application logic
- `models/`: Downloaded model files from S3
- `.env`: Environment variables for model URLs

## Setup

1. Clone this repo
2. Create `.env` from `.env.example` and add your S3 model URLs
3. Run `python app/main.py`

## API Endpoint

- `POST /predict`: Accepts base64 image and returns predicted class + confidence
