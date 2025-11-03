#!/bin/bash
# Stop All RoboForge Components

echo "🛑 Stopping RoboForge Components..."
echo ""

# Stop FastAPI Server
echo "📡 Stopping FastAPI Server..."
if pgrep -f "python.*server.py" > /dev/null; then
    pkill -f "python.*server.py"
    sleep 2
    if pgrep -f "python.*server.py" > /dev/null; then
        echo "   ⚠️  Server still running, force killing..."
        pkill -9 -f "python.*server.py"
    fi
    echo "   ✅ Server stopped"
else
    echo "   ℹ️  Server not running"
fi

# Ask about stopping container
echo ""
read -p "Stop Isaac Lab container? (y/n): " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🐳 Stopping Isaac Lab Container..."
    if sudo docker ps --format '{{.Names}}' | grep -q "^isaac-lab$"; then
        sudo docker stop isaac-lab
        echo "   ✅ Container stopped"
    else
        echo "   ℹ️  Container not running"
    fi
fi

echo ""
echo "✅ Shutdown complete!"
echo ""
echo "To restart:"
echo "  - Container: ./scripts/start_container.sh"
echo "  - Server: ./scripts/start_server.sh"
