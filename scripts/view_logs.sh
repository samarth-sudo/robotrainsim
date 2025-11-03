#!/bin/bash
# View Logs for RoboForge Components

echo "📋 RoboForge Logs Viewer"
echo ""

# Check what's available
SERVER_LOG=~/roboforge/server.log
CONTAINER_LOGS=false

if sudo docker ps --format '{{.Names}}' | grep -q "^isaac-lab$"; then
    CONTAINER_LOGS=true
fi

# Menu
echo "Select logs to view:"
echo ""
echo "1) FastAPI Server Logs (live tail)"
echo "2) FastAPI Server Logs (last 100 lines)"
echo "3) Isaac Lab Container Logs"
echo "4) All Logs"
echo "5) Exit"
echo ""

read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        echo ""
        echo "📡 Tailing FastAPI Server Logs (Ctrl+C to exit)..."
        echo ""
        if [ -f "$SERVER_LOG" ]; then
            tail -f "$SERVER_LOG"
        else
            echo "❌ Server log not found at $SERVER_LOG"
        fi
        ;;

    2)
        echo ""
        echo "📡 FastAPI Server Logs (Last 100 lines):"
        echo ""
        if [ -f "$SERVER_LOG" ]; then
            tail -100 "$SERVER_LOG"
        else
            echo "❌ Server log not found at $SERVER_LOG"
        fi
        ;;

    3)
        echo ""
        echo "🐳 Isaac Lab Container Logs (Last 100 lines):"
        echo ""
        if [ "$CONTAINER_LOGS" = true ]; then
            sudo docker logs --tail 100 isaac-lab
        else
            echo "❌ Container not running"
        fi
        ;;

    4)
        echo ""
        echo "📋 ALL LOGS:"
        echo ""
        echo "========== FastAPI Server Logs =========="
        if [ -f "$SERVER_LOG" ]; then
            tail -50 "$SERVER_LOG"
        else
            echo "❌ Server log not found"
        fi

        echo ""
        echo "========== Container Logs =========="
        if [ "$CONTAINER_LOGS" = true ]; then
            sudo docker logs --tail 50 isaac-lab
        else
            echo "❌ Container not running"
        fi
        ;;

    5)
        echo "👋 Goodbye!"
        exit 0
        ;;

    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac
