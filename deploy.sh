# Production deployment script

#!/bin/bash

echo "Deploying Agricultural AI System to Production..."

# Build Docker images
echo "Building Docker images..."
docker-compose build

# Start services
echo "Starting services..."
docker-compose up -d

# Check health
echo "Checking service health..."
sleep 10
curl -f http://localhost/api/health

if [ $? -eq 0 ]; then
    echo "Deployment successful!"
    echo "Agricultural AI System is running at http://localhost"
else
    echo "Deployment failed! Check logs:"
    docker-compose logs
fi
