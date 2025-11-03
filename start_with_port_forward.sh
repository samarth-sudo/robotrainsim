#!/bin/bash
# Access Lightning AI server via SSH port forwarding

echo "🌐 Setting up SSH port forwarding..."
echo ""
echo "This will make the Lightning AI server available at:"
echo "   http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop the tunnel when done."
echo ""
echo "Starting tunnel..."

# Forward port 8000 from Lightning AI to local port 8000
ssh -N -L 8000:localhost:8000 s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai

# This keeps running until you press Ctrl+C
