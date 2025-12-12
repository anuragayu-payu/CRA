FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirement.txt requirement.txt
RUN pip install --no-cache-dir -r requirement.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run FastAPI app with uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]