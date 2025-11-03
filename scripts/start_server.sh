#!/bin/bash
# Start FastAPI Server on Lightning AI

echo "🚀 Starting Lovable RoboForge FastAPI Server..."

# Check if API keys are set
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "⚠️  Warning: ANTHROPIC_API_KEY not set"
    echo "   Run: export ANTHROPIC_API_KEY='your-key-here'"
fi

# Navigate to roboforge directory
cd ~/roboforge || exit

# Check if server.py exists
if [ ! -f "server.py" ]; then
    echo "❌ server.py not found in ~/roboforge"
    exit 1
fi

# Check if already running
if pgrep -f "python.*server.py" > /dev/null; then
    echo "⚠️  Server already running! Stopping old instance..."
    pkill -f "python.*server.py"
    sleep 2
fi

# Start server in background
echo "📡 Starting server on port 8000..."
nohup python3 server.py > server.log 2>&1 &

# Wait a bit for startup
sleep 3

# Check if running
if pgrep -f "python.*server.py" > /dev/null; then
    echo "✅ Server started successfully!"
    echo ""
    echo "📍 Server running at: http://localhost:8000"
    echo "📖 API docs at: http://localhost:8000/docs"
    echo "📋 Logs: tail -f ~/roboforge/server.log"
    echo ""
    echo "🌐 Get your public URL from Lightning AI Studio 'Ports' tab"
else
    echo "❌ Server failed to start. Check logs:"
    tail -20 ~/roboforge/server.log
    exit 1
fi
