#!/bin/bash
# Start Isaac Lab Docker Container on Lightning AI

echo "🐳 Starting Isaac Lab Container..."

# Check if container exists
if sudo docker ps -a --format '{{.Names}}' | grep -q "^isaac-lab$"; then
    echo "📦 Container exists. Starting..."
    sudo docker start isaac-lab
else
    echo "📦 Creating new container..."
    sudo docker run -it --gpus all \
      --name isaac-lab \
      -e ACCEPT_EULA=Y \
      -e PRIVACY_CONSENT=Y \
      -e OMNI_ENV_PRIVACY_CONSENT=Y \
      -v ~/models:/models \
      -v ~/isaac-cache:/isaac-sim/kit/cache \
      -v ~/roboforge:/workspace/roboforge \
      nvcr.io/nvidia/isaac-lab:2.3.0 /bin/bash
fi

# Check status
if sudo docker ps --format '{{.Names}}' | grep -q "^isaac-lab$"; then
    echo "✅ Container is running!"
else
    echo "❌ Container failed to start"
    exit 1
fi

echo ""
echo "🎮 To access container shell:"
echo "   sudo docker exec -it isaac-lab /bin/bash"
