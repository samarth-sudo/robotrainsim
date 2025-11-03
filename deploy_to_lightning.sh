#!/bin/bash
# Automated Deployment Script for Lightning AI

set -e  # Exit on error

LIGHTNING_SSH="s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai"
LOCAL_DIR="/Users/samarth/Desktop/Flowtanflow"

echo "🚀 Lightning AI Deployment Script"
echo "=================================="
echo ""

# Step 1: Create directories on Lightning AI
echo "📁 Step 1/7: Creating directories on Lightning AI..."
ssh $LIGHTNING_SSH 'mkdir -p ~/roboforge ~/models ~/models/videos ~/isaac-cache ~/roboforge/scripts'
echo "   ✅ Directories created"
echo ""

# Step 2: Upload main files
echo "📤 Step 2/7: Uploading server and training files..."
scp "$LOCAL_DIR/lightning_server.py" "$LIGHTNING_SSH:~/roboforge/server.py"
scp "$LOCAL_DIR/train_isaac.py" "$LIGHTNING_SSH:~/roboforge/train.py"
echo "   ✅ Main files uploaded"
echo ""

# Step 3: Upload scripts
echo "📤 Step 3/7: Uploading helper scripts..."
scp "$LOCAL_DIR/scripts/start_container.sh" "$LIGHTNING_SSH:~/roboforge/scripts/"
scp "$LOCAL_DIR/scripts/start_server.sh" "$LIGHTNING_SSH:~/roboforge/scripts/"
scp "$LOCAL_DIR/scripts/check_status.sh" "$LIGHTNING_SSH:~/roboforge/scripts/"
scp "$LOCAL_DIR/scripts/view_logs.sh" "$LIGHTNING_SSH:~/roboforge/scripts/"
scp "$LOCAL_DIR/scripts/stop_all.sh" "$LIGHTNING_SSH:~/roboforge/scripts/"
scp "$LOCAL_DIR/scripts/README.md" "$LIGHTNING_SSH:~/roboforge/scripts/"

# Make scripts executable
ssh $LIGHTNING_SSH 'chmod +x ~/roboforge/scripts/*.sh'
echo "   ✅ Scripts uploaded and made executable"
echo ""

# Step 4: Check if Docker is installed
echo "🐳 Step 4/7: Checking Docker installation..."
if ssh $LIGHTNING_SSH 'command -v docker &> /dev/null'; then
    echo "   ✅ Docker already installed"
else
    echo "   📦 Installing Docker and NVIDIA Docker support..."

    ssh $LIGHTNING_SSH << 'ENDSSH'
set -e

# Update package list
echo "   → Updating package list..."
sudo apt-get update -qq

# Install Docker
echo "   → Installing Docker..."
sudo apt-get install -y docker.io

# Install NVIDIA Docker support
echo "   → Installing NVIDIA Docker..."
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update -qq
sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker

echo "   → Testing Docker with GPU..."
sudo docker run --rm --gpus all nvidia/cuda:12.0-base-ubuntu22.04 nvidia-smi
ENDSSH

    echo "   ✅ Docker installed successfully"
fi
echo ""

# Step 5: Pull Isaac Lab container
echo "🎮 Step 5/7: Pulling Isaac Lab container..."
if ssh $LIGHTNING_SSH 'sudo docker images | grep -q "isaac-lab"'; then
    echo "   ✅ Isaac Lab image already exists"
else
    echo "   📥 Pulling Isaac Lab 2.3.0 (this will take 10-15 minutes)..."
    ssh $LIGHTNING_SSH 'sudo docker pull nvcr.io/nvidia/isaac-lab:2.3.0'
    echo "   ✅ Isaac Lab image pulled"
fi
echo ""

# Step 6: Ask for API keys
echo "🔑 Step 6/7: API Key Configuration"
echo ""
read -p "Enter your ANTHROPIC_API_KEY (or press Enter to skip): " ANTHROPIC_KEY
read -p "Enter your OPENAI_API_KEY (optional, press Enter to skip): " OPENAI_KEY

if [ -n "$ANTHROPIC_KEY" ]; then
    ssh $LIGHTNING_SSH "echo 'export ANTHROPIC_API_KEY=\"$ANTHROPIC_KEY\"' >> ~/.bashrc"
    echo "   ✅ ANTHROPIC_API_KEY configured"
fi

if [ -n "$OPENAI_KEY" ]; then
    ssh $LIGHTNING_SSH "echo 'export OPENAI_API_KEY=\"$OPENAI_KEY\"' >> ~/.bashrc"
    echo "   ✅ OPENAI_API_KEY configured"
fi
echo ""

# Step 7: Start container (interactive setup required)
echo "🐳 Step 7/7: Container Setup"
echo ""
echo "⚠️  IMPORTANT: Interactive setup required!"
echo ""
echo "Next steps (you'll need to do these manually):"
echo ""
echo "1. SSH into Lightning AI:"
echo "   ssh $LIGHTNING_SSH"
echo ""
echo "2. Start the Isaac Lab container:"
echo "   cd roboforge"
echo "   ./scripts/start_container.sh"
echo ""
echo "3. Install SB3 extension (inside container):"
echo "   sudo docker exec -it isaac-lab /bin/bash"
echo "   cd /workspace/IsaacLab"
echo "   ./isaaclab.sh -i sb3"
echo "   exit"
echo ""
echo "4. Copy training script to container:"
echo "   sudo docker cp ~/roboforge/train.py isaac-lab:/workspace/train.py"
echo ""
echo "5. Install Python dependencies and start server:"
echo "   cd ~/roboforge"
echo "   pip install fastapi uvicorn python-multipart anthropic openai"
echo "   ./scripts/start_server.sh"
echo ""
echo "6. Get your public URL from Lightning AI web interface (Ports tab)"
echo ""
echo "=================================="
echo "✅ Automated setup complete!"
echo ""
echo "Files uploaded to Lightning AI:"
echo "  - ~/roboforge/server.py"
echo "  - ~/roboforge/train.py"
echo "  - ~/roboforge/scripts/*.sh"
echo ""
echo "Run this script to continue setup:"
echo "  ssh $LIGHTNING_SSH"
echo ""
