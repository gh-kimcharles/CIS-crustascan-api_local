FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgomp1 \
    libpq-dev \
    gcc \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Create directories
RUN mkdir -p /app/models /app/uploads

# Expose Flask port
EXPOSE 5000

# Run with Gunicorn instead of Flask development server
# Explanation of flags:
#   --bind 0.0.0.0:5000          : Listen on all interfaces, port 5000
#   --workers 2                  : Number of worker processes (CPU cores * 2 + 1 is recommended)
#   --threads 4                  : Number of threads per worker (handles multiple requests)
#   --timeout 120                : Request timeout in seconds
#   --keep-alive 5               : Keep connections alive for 5 seconds
#   --access-logfile -           : Log requests to stdout
#   --error-logfile -            : Log errors to stdout
#   app.main:app                 : Module path to your Flask app
CMD ["gunicorn", \
     "--bind", "0.0.0.0:5000", \
     "--workers", "2", \
     "--threads", "4", \
     "--timeout", "120", \
     "--keep-alive", "5", \
     "--access-logfile", "-", \
     "--error-logfile", "-", \
     "app.main:app"]