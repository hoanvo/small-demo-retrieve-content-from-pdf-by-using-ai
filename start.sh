#!/bin/bash

# PDF Content Retrieval Service Startup Script

set -e

echo "🚀 Starting PDF Content Retrieval Service..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    if [ -f env.template ]; then
        cp env.template .env
        echo "✅ Created .env file from template."
        echo "📝 Please edit .env file with your AWS credentials before running again."
        echo ""
        echo "Required settings:"
        echo "  - AWS_ACCESS_KEY_ID"
        echo "  - AWS_SECRET_ACCESS_KEY"
        echo "  - AWS_REGION"
        echo ""
        exit 1
    else
        echo "❌ env.template not found. Cannot create .env file."
        exit 1
    fi
fi

# Validate AWS credentials in .env
if ! grep -q "AWS_ACCESS_KEY_ID=your_aws_access_key_here" .env; then
    echo "✅ AWS credentials appear to be configured in .env"
else
    echo "❌ Please configure your AWS credentials in .env file"
    echo "   Edit the .env file and replace placeholder values with your actual AWS credentials"
    exit 1
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p uploads logs static

# Build and start the service
echo "🏗️  Building and starting the service..."
docker compose down 2>/dev/null || true
docker compose up --build -d

# Wait for service to be ready
echo "⏳ Waiting for service to be ready..."
sleep 10

# Check if service is running
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Service is running successfully!"
    echo ""
    echo "🌐 Web Interface: http://localhost:8000"
    echo "📚 API Documentation: http://localhost:8000/docs"
    echo "❤️  Health Check: http://localhost:8000/health"
    echo ""
    echo "📋 To view logs: docker-compose logs -f"
    echo "🛑 To stop: docker-compose down"
else
    echo "❌ Service failed to start properly"
    echo "📋 Check logs with: docker-compose logs"
    exit 1
fi
