#!/bin/bash

echo "Trading Data API Setup Script"
echo "================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "Docker and Docker Compose are installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo ".env file created"
else
    echo ".env file already exists"
fi
echo ""

# Build and start containers
echo "Building and starting Docker containers..."
echo "(This will automatically set up the database and load sample data)"
echo ""
docker-compose up --build

echo ""
echo "================================"
echo "Setup complete!"
echo "================================"
echo ""
echo "API is running at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "Useful commands:"
echo "  - View logs: docker-compose logs -f api"
echo "  - Stop containers: docker-compose down"
echo "  - Run tests: ./run_tests.sh"
echo ""
