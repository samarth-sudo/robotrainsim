#!/bin/bash
# Configure API key and start FastAPI server on Lightning AI
# Run this script with your API key as argument:
# ./configure_and_start.sh YOUR_ANTHROPIC_API_KEY

if [ -z "$1" ]; then
    echo "❌ Error: Please provide your Anthropic API key"
    echo "Usage: ./configure_and_start.sh YOUR_ANTHROPIC_API_KEY"
    exit 1
fi

ANTHROPIC_KEY="$1"
LIGHTNING_SSH="s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai"

echo "🔑 Configuring API key on Lightning AI..."
ssh $LIGHTNING_SSH "echo 'export ANTHROPIC_API_KEY=\"$ANTHROPIC_KEY\"' >> ~/.bashrc && source ~/.bashrc"

echo "✅ API key configured"
echo ""

echo "🚀 Starting FastAPI server..."
ssh $LIGHTNING_SSH << 'EOF'
cd ~/roboforge
nohup bash -c "export ANTHROPIC_API_KEY='$(grep ANTHROPIC_API_KEY ~/.bashrc | cut -d'=' -f2 | tr -d '\"')' && python3 server.py" > server.log 2>&1 &

sleep 3

if pgrep -f "python.*server.py" > /dev/null; then
    echo "✅ Server started successfully!"
    echo ""
    echo "📋 Server logs:"
    tail -20 server.log
    echo ""
    echo "🌐 Get your public URL:"
    echo "   1. Go to Lightning AI web interface"
    echo "   2. Open your Studio 'training-devbox'"
    echo "   3. Click 'Ports' tab"
    echo "   4. Copy the URL for port 8000"
    echo ""
    echo "Example: https://01k91ra0kcmfb2kzxp6k4mjrj8-8000.proxy.lightning.ai"
else
    echo "❌ Server failed to start"
    echo "Check logs:"
    cat server.log
fi
EOF

echo ""
echo "=================================="
echo "✅ Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Get your public URL from Lightning AI Ports tab"
echo "2. On your local machine:"
echo "   export LIGHTNING_API_URL='https://your-url:8000'"
echo "   streamlit run app.py"
echo ""
