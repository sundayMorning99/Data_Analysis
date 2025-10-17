# Dockerfile is the blueprint or recipe for creating Docker images.
# There are three types of images: standard, slim, and alpine
# slim is lightweight Debian-based image. 
FROM python:3.11-slim

# Creates a directory inside the container and sets it as the current directory
# All subsequent commands (COPY, RUN) will execute relative to this path
WORKDIR /app

# PYTHONDONTWRITEBYTECODE=1: Prevents Python from creating .pyc files(compiled bytecode) - Reduce image size
# PYTHONUNBUFFERED=1: Force Python output to appear immediately in logs 
ENV PYTHONDONTWRITEBYTECODE=1 \  
    PYTHONUNBUFFERED=1

# Run executes commands during image BUILD. -y: without prompting for confirmation
# -gcc: C compiler needed for some Python packages (like pandas)
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# --no-chche-dir: Don't store pip's download cache to reduce image size, -r: read packages from the following file
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000

# Tells Docker how to verity the container is working
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/ || exit 1

# Default command when container starts
CMD ["python", "app.py"]

# Run this in terminal - docker build -t titanic-api . 
# This builds Docker image using the Dockerfile found in the current directory(.) 
# - t titanic-api: Assigns a tag(a human-readable name) to the image. So, we can reference easily without using long ID

# docker compose up -d --build
# This is a tool for running multi-container Docker applications. Even if there's only one application here.
# -d means detached mode, so even if you close the terminal it's still running. 
# build: .  tells Compose to look in the current directory(.) for Dockerfile. 
# ports:"5000:5000" maps the ports. This connects my laptop's port(5000) to the container's exposed port 5000

# In short, Dockerfile -> creates the image
# docker build -> Packages the image
# docker compose up -> runs the container (actual running instance that serves the API)

# Ways to check if Docker is running
# 1. docker compose ps, 2. open a browser and navigate to http://localhost:5000 
# 3. check endpoints using curl:  curl http://localhost:5000/api/survival-by-class
# 4. docker compose logs titanic-api
