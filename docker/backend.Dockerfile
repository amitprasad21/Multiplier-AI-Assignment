FROM python:3.9-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
# Note: we will run this from the project root context
COPY backend/app ./backend/app

# The data directory will be bind-mounted via docker-compose
# We do not copy it here to keep the image stateless

EXPOSE 8000

# Start Uvicorn
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
