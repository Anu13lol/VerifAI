FROM python:3.12-slim

# Install system build dependencies
RUN apt-get update && apt-get install -y \
    cmake \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
RUN pip install --no-cache-dir \
    numpy \
    fastapi \
    uvicorn \
    python-multipart \
    sqlalchemy \
    psycopg2-binary \
    pgvector \
    opencv-python-headless \
    google-generativeai \
    python-dotenv \
    pybind11

# Copy source code
COPY . /app

# Build the C++ engine
# Provide pybind11_DIR to CMake so it can find the config files installed by pip
RUN mkdir -p build && cd build \
    && cmake .. -DCMAKE_BUILD_TYPE=Release -Dpybind11_DIR=$(python3 -c "import pybind11; print(pybind11.get_cmake_dir())") \
    && make -j$(nproc)

EXPOSE 8000

CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
