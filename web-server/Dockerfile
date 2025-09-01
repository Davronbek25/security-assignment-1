FROM python:3.9-slim

# Install ping utility
RUN apt-get update && apt-get install -y iputils-ping && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create instance directory for SQLite database
RUN mkdir -p instance && chmod 777 instance

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
