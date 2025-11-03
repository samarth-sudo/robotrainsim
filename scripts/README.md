# Lightning AI Helper Scripts

Quick management scripts for RoboForge deployment on Lightning AI.

## Scripts Overview

### 🚀 start_container.sh
Starts the Isaac Lab Docker container with GPU support and persistent volumes.

```bash
./scripts/start_container.sh
```

**What it does:**
- Checks if container exists, starts or creates it
- Mounts persistent volumes (models, cache, roboforge)
- Sets EULA acceptance environment variables
- Verifies container is running

### 📡 start_server.sh
Starts the FastAPI server in background.

```bash
./scripts/start_server.sh
```

**What it does:**
- Checks for API keys
- Stops any existing server instances
- Starts server with nohup (runs in background)
- Verifies server is responding
- Shows public URL instructions

### 🔍 check_status.sh
Shows comprehensive status of all components.

```bash
./scripts/check_status.sh
```

**What it checks:**
- Docker daemon status
- Isaac Lab container status
- FastAPI server status
- GPU availability
- API keys configuration
- Disk space usage
- Trained models count
- Recorded episodes count

### 📋 view_logs.sh
Interactive log viewer for all components.

```bash
./scripts/view_logs.sh
```

**Options:**
1. Live tail of server logs
2. Last 100 lines of server logs
3. Container logs
4. All logs combined

### 🛑 stop_all.sh
Gracefully stops all components.

```bash
./scripts/stop_all.sh
```

**What it does:**
- Stops FastAPI server (with force option)
- Optionally stops container
- Shows restart instructions

## Quick Start Workflow

### First Time Setup (on Lightning AI)

```bash
# 1. SSH into Lightning AI
ssh s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai

# 2. Upload scripts and files
# (Use scp or Lightning AI web interface)

# 3. Make scripts executable (already done locally)
chmod +x scripts/*.sh

# 4. Set API keys
echo 'export ANTHROPIC_API_KEY="your-key-here"' >> ~/.bashrc
source ~/.bashrc

# 5. Start container (first time will download image)
./scripts/start_container.sh

# 6. Access container and install SB3 extension
sudo docker exec -it isaac-lab /bin/bash
cd /workspace/IsaacLab
./isaaclab.sh -i sb3
exit

# 7. Copy training script into container
sudo docker cp ~/roboforge/train.py isaac-lab:/workspace/train.py

# 8. Start FastAPI server
./scripts/start_server.sh

# 9. Check status
./scripts/check_status.sh
```

### Daily Use

```bash
# Check if everything is running
./scripts/check_status.sh

# Start container if needed
./scripts/start_container.sh

# Start server if needed
./scripts/start_server.sh

# View live logs
./scripts/view_logs.sh

# Stop everything when done
./scripts/stop_all.sh
```

## Troubleshooting

### Server won't start
```bash
# Check logs
./scripts/view_logs.sh

# Check if port is already in use
netstat -tulpn | grep 8000

# Manually kill old process
pkill -9 -f "python.*server.py"
```

### Container issues
```bash
# Check Docker status
sudo systemctl status docker

# Restart Docker
sudo systemctl restart docker

# Remove and recreate container
sudo docker stop isaac-lab
sudo docker rm isaac-lab
./scripts/start_container.sh
```

### GPU not detected
```bash
# Check NVIDIA drivers
nvidia-smi

# Restart nvidia-docker
sudo systemctl restart docker
```

## File Locations

- **Models**: `~/models/`
- **Videos**: `~/models/videos/`
- **Cache**: `~/isaac-cache/`
- **Server log**: `~/roboforge/server.log`
- **Training script**: `/workspace/train.py` (inside container)

## Environment Variables

Required:
- `ANTHROPIC_API_KEY` - For Claude LLM config generation

Optional:
- `OPENAI_API_KEY` - For GPT config generation
- `LIGHTNING_API_URL` - Override server URL (default: http://localhost:8000)

## Notes

- Container mounts are persistent across restarts
- Server runs in background (nohup)
- All scripts can be run from any directory
- Scripts are idempotent (safe to run multiple times)
