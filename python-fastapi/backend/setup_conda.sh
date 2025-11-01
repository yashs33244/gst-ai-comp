#!/bin/bash

# Setup conda environment for DevKit FastAPI Backend
# Usage: ./setup_conda.sh

set -e

ENV_NAME="devkit"
PYTHON_VERSION="3.11"

echo "🚀 Setting up conda environment: $ENV_NAME"

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "❌ conda not found. Please install Anaconda or Miniconda first."
    exit 1
fi

# Create conda environment if it doesn't exist
if conda env list | grep -q "^$ENV_NAME "; then
    echo "✅ Conda environment '$ENV_NAME' already exists"
    read -p "Do you want to recreate it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🗑️  Removing existing environment..."
        conda env remove -n $ENV_NAME -y
    else
        echo "Using existing environment"
        conda activate $ENV_NAME
        exit 0
    fi
fi

echo "📦 Creating conda environment with Python $PYTHON_VERSION..."
conda create -n $ENV_NAME python=$PYTHON_VERSION -y

echo "🔧 Activating environment..."
eval "$(conda shell.bash hook)"
conda activate $ENV_NAME

echo "📥 Installing dependencies with pip..."
pip install --upgrade pip

# Install from pyproject.toml using poetry or pip
if command -v poetry &> /dev/null; then
    echo "Using Poetry to install dependencies..."
    poetry install
else
    echo "Poetry not found. Installing dependencies with pip..."
    pip install fastapi uvicorn sqlalchemy alembic psycopg2-binary \
        python-jose passlib python-multipart pydantic pydantic-settings \
        authlib httpx pyotp qrcode redis celery flower \
        structlog prometheus-client opentelemetry-api opentelemetry-sdk \
        opentelemetry-instrumentation-fastapi opentelemetry-instrumentation-sqlalchemy \
        opentelemetry-instrumentation-redis opentelemetry-exporter-jaeger \
        stripe jinja2 python-dotenv slowapi "bcrypt>=4.0.0"
fi

echo "✅ Setup complete!"
echo ""
echo "To activate the environment, run:"
echo "    conda activate $ENV_NAME"
echo ""
echo "To start the backend, run:"
echo "    cd backend && python main.py"
echo ""
echo "Or with auto-reload:"
echo "    cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000"

