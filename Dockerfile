# Use official Python image
FROM python:3.10-slim

# Set working directory
WORKDIR /koode_3

# Install dependencies
COPY requirements2.txt .

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-dev \
    libffi-dev \
    libssl-dev \
    cmake \
    && rm -rf /var/lib/apt/lists/*


RUN python -m pip install --upgrade pip

RUN pip install --no-cache-dir -r requirements2.txt || (echo "failed to install requirements" && exit 1)


# Copy the rest of your code
COPY . .

# Expose the port FastAPI runs on
EXPOSE 8000

# Run the app with uvicorn
CMD ["python","-m","uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
