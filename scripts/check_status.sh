#!/bin/bash
# Check Status of All Components

echo "🔍 Checking RoboForge Status on Lightning AI..."
echo ""

# Check Docker
echo "🐳 Docker Status:"
if systemctl is-active --quiet docker; then
    echo "   ✅ Docker daemon: Running"
else
    echo "   ❌ Docker daemon: Not running"
fi

# Check Isaac Lab Container
echo ""
echo "📦 Isaac Lab Container:"
if sudo docker ps --format '{{.Names}}' | grep -q "^isaac-lab$"; then
    echo "   ✅ Container: Running"
    CONTAINER_ID=$(sudo docker ps --filter "name=isaac-lab" --format "{{.ID}}")
    echo "   📊 Container ID: $CONTAINER_ID"
else
    if sudo docker ps -a --format '{{.Names}}' | grep -q "^isaac-lab$"; then
        echo "   ⚠️  Container: Stopped"
    else
        echo "   ❌ Container: Not found"
    fi
fi

# Check FastAPI Server
echo ""
echo "📡 FastAPI Server:"
if pgrep -f "python.*server.py" > /dev/null; then
    echo "   ✅ Server: Running"
    PID=$(pgrep -f "python.*server.py")
    echo "   📊 PID: $PID"

    # Test health endpoint
    if curl -s http://localhost:8000/ > /dev/null 2>&1; then
        echo "   ✅ Health check: Passed"
        echo ""
        echo "   📋 Server Info:"
        curl -s http://localhost:8000/ | python3 -m json.tool
    else
        echo "   ⚠️  Health check: Failed (server not responding)"
    fi
else
    echo "   ❌ Server: Not running"
fi

# Check GPU
echo ""
echo "🎮 GPU Status:"
if nvidia-smi > /dev/null 2>&1; then
    echo "   ✅ NVIDIA drivers: Available"
    nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv,noheader | while read line; do
        echo "   📊 $line"
    done
else
    echo "   ❌ NVIDIA drivers: Not available"
fi

# Check API Keys
echo ""
echo "🔑 API Keys:"
if [ -n "$ANTHROPIC_API_KEY" ]; then
    echo "   ✅ ANTHROPIC_API_KEY: Set"
else
    echo "   ❌ ANTHROPIC_API_KEY: Not set"
fi

if [ -n "$OPENAI_API_KEY" ]; then
    echo "   ✅ OPENAI_API_KEY: Set"
else
    echo "   ⚠️  OPENAI_API_KEY: Not set (optional)"
fi

# Check Disk Space
echo ""
echo "💾 Disk Space:"
df -h ~/models | tail -1 | awk '{print "   📊 Models: " $3 " used / " $2 " total (" $5 " used)"}'
df -h ~/isaac-cache | tail -1 | awk '{print "   📊 Cache: " $3 " used / " $2 " total (" $5 " used)"}'

# List trained models
echo ""
echo "🤖 Trained Models:"
if [ -d ~/models ]; then
    MODEL_COUNT=$(find ~/models -name "*_policy.zip" 2>/dev/null | wc -l)
    echo "   📊 Total: $MODEL_COUNT models"
    if [ $MODEL_COUNT -gt 0 ]; then
        find ~/models -name "*_policy.zip" -exec basename {} \; | sed 's/^/   - /'
    fi
else
    echo "   ⚠️  Models directory not found"
fi

# List recorded episodes
echo ""
echo "🎥 Recorded Episodes:"
if [ -d ~/models/videos ]; then
    VIDEO_COUNT=$(find ~/models/videos -name "*.mp4" 2>/dev/null | wc -l)
    echo "   📊 Total: $VIDEO_COUNT episodes"
else
    echo "   ⚠️  Videos directory not found"
fi

echo ""
echo "✅ Status check complete!"
