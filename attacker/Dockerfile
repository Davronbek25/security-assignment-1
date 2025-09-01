FROM python:3.9-slim

WORKDIR /app

# Install required packages
RUN pip install --no-cache-dir requests

# Copy attack scripts
COPY . .

# Make scripts executable
RUN chmod +x *.py

# Set environment variables
ENV TARGET_HOST="proxy-bridge"
ENV TARGET_PORT="8080"
ENV DIRECT_HOST="web-server" 
ENV DIRECT_PORT="5000"

# Command to run when container starts
CMD ["python", "attack_manager.py"]
