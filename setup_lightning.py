#!/usr/bin/env python3
"""
Setup script for deploying RoboForge to Lightning AI
Uses the Lightning SDK for programmatic access
"""

import os
import sys

# Check if lightning-sdk is installed
try:
    from lightning_sdk import Machine, Studio
except ImportError:
    print("❌ lightning-sdk not installed")
    print("Installing...")
    os.system("pip install -U lightning-sdk")
    from lightning_sdk import Machine, Studio

# Configuration
LIGHTNING_USER_ID = "b970c49b-8d37-48a2-96fe-ddd37ef0ab50"
LIGHTNING_API_KEY = "3b4c52e2-f46e-4809-b701-77f3bda5ba11"

# Set environment variables
os.environ["LIGHTNING_USER_ID"] = LIGHTNING_USER_ID
os.environ["LIGHTNING_API_KEY"] = LIGHTNING_API_KEY

print("🚀 Lightning AI Setup via Python SDK")
print("=" * 50)
print()

# Connect to Studio
print("📡 Connecting to Lightning AI Studio...")
try:
    s = Studio(
        name="training-devbox",
        teamspace="financial-llm-training-project",
        user="samarth-sudo"
    )
    print("✅ Connected to Studio")
except Exception as e:
    print(f"❌ Failed to connect: {e}")
    sys.exit(1)

# Check studio status
print(f"📊 Studio Status: {s.status}")
print(f"🖥️  Machine: {s.machine}")
print()

# Start studio if not running
if str(s.status) != "Status.Running":
    print("⚡ Starting Studio...")
    s.start()
    print("✅ Studio started")
else:
    print("✅ Studio already running")

print()
print("📁 Creating directories...")
result = s.run("mkdir -p ~/roboforge ~/models ~/models/videos ~/isaac-cache ~/roboforge/scripts")
print(f"   {result}")

print()
print("📤 Uploading files...")

# Read local files
local_dir = "/Users/samarth/Desktop/Flowtanflow"

files_to_upload = {
    "lightning_server.py": "~/roboforge/server.py",
    "train_isaac.py": "~/roboforge/train.py",
    "scripts/start_container.sh": "~/roboforge/scripts/start_container.sh",
    "scripts/start_server.sh": "~/roboforge/scripts/start_server.sh",
    "scripts/check_status.sh": "~/roboforge/scripts/check_status.sh",
    "scripts/view_logs.sh": "~/roboforge/scripts/view_logs.sh",
    "scripts/stop_all.sh": "~/roboforge/scripts/stop_all.sh",
    "scripts/README.md": "~/roboforge/scripts/README.md",
}

for local_file, remote_path in files_to_upload.items():
    local_path = os.path.join(local_dir, local_file)
    print(f"   → {local_file}")

    with open(local_path, 'r') as f:
        content = f.read()

    # Escape single quotes in content
    content = content.replace("'", "'\"'\"'")

    # Write file via echo
    cmd = f"cat > {remote_path} << 'FILEEOF'\n{content}\nFILEEOF"
    result = s.run(cmd)

print("   ✅ Files uploaded")

print()
print("🔧 Making scripts executable...")
result = s.run("chmod +x ~/roboforge/scripts/*.sh")
print(f"   {result}")

print()
print("🐳 Checking Docker...")
result = s.run("command -v docker || echo 'Docker not installed'")
print(f"   {result}")

if "not installed" in result:
    print("   📦 Installing Docker...")

    # Install Docker
    cmds = [
        "sudo apt-get update -qq",
        "sudo apt-get install -y docker.io",
        "distribution=$(. /etc/os-release;echo $ID$VERSION_ID)",
        "curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -",
        "curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list",
        "sudo apt-get update -qq",
        "sudo apt-get install -y nvidia-docker2",
        "sudo systemctl restart docker"
    ]

    for cmd in cmds:
        s.run(cmd)

    print("   ✅ Docker installed")
else:
    print("   ✅ Docker already installed")

print()
print("🎮 Checking for Isaac Lab container...")
result = s.run("sudo docker images | grep isaac-lab || echo 'Not found'")
print(f"   {result}")

if "Not found" in result:
    print("   📥 Pulling Isaac Lab 2.3.0 (this may take 10-15 minutes)...")
    result = s.run("sudo docker pull nvcr.io/nvidia/isaac-lab:2.3.0")
    print("   ✅ Isaac Lab image pulled")
else:
    print("   ✅ Isaac Lab image already exists")

print()
print("=" * 50)
print("✅ Automated setup complete!")
print()
print("Next steps (manual):")
print()
print("1. SSH into Lightning AI:")
print("   ssh s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai")
print()
print("2. Start Isaac Lab container:")
print("   cd roboforge")
print("   ./scripts/start_container.sh")
print()
print("3. Install SB3 extension (interactive):")
print("   sudo docker exec -it isaac-lab /bin/bash")
print("   cd /workspace/IsaacLab")
print("   ./isaaclab.sh -i sb3  # This will take 2-5 minutes")
print("   exit")
print()
print("4. Copy training script:")
print("   sudo docker cp ~/roboforge/train.py isaac-lab:/workspace/train.py")
print()
print("5. Set API key:")
print("   echo 'export ANTHROPIC_API_KEY=\"your-key-here\"' >> ~/.bashrc")
print("   source ~/.bashrc")
print()
print("6. Install Python deps and start server:")
print("   pip install fastapi uvicorn python-multipart anthropic openai")
print("   cd ~/roboforge")
print("   ./scripts/start_server.sh")
print()
print("7. Get public URL from Lightning AI Ports tab")
print()
