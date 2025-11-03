# 🤖 Lovable RoboForge - Isaac Lab Edition

![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Lightning AI](https://img.shields.io/badge/Lightning%20AI-Deployed-792EE5?logo=lightning&logoColor=white)
![Isaac Lab](https://img.shields.io/badge/Isaac%20Lab-2.3.0-76B900?logo=nvidia&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1+-EE4C2C?logo=pytorch&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.29+-FF4B4B?logo=streamlit&logoColor=white)

![Claude AI](https://img.shields.io/badge/Claude-Haiku%204.5-7C3AED)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-412991?logo=openai&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.108+-009688?logo=fastapi&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

GPU-accelerated robot training platform with realistic physics simulation powered by NVIDIA Isaac Lab.

## 🚀 Platform

- **Cloud Platform:** Lightning AI Studio
- **GPU:** NVIDIA L40S (48GB VRAM, Unlimited Session)
- **Physics Engine:** NVIDIA Isaac Lab 2.3.0
- **RL Framework:** Stable Baselines3
- **Version:** 3.0 (Lightning AI Edition)

## 🌟 Key Features

- 🎮 **Realistic Robot Simulation** - Train 6-DOF arms, quadrupeds, and humanoids
- 🤖 **Natural Language Config** - Describe robots in plain English via Claude AI
- 📹 **Multi-Camera Visualization** - Real-time external views with performance metrics
- 💾 **Episode Recording** - Save training sessions as MP4 videos
- 📊 **Advanced Metrics** - Success rate, rewards, and performance graphs
- ⚡ **GPU Training** - L40S acceleration with Isaac Lab physics
- 🔄 **Persistent Storage** - Models and episodes saved across sessions
- 🔌 **SSH Access** - Full debugging and interactive setup
- 🧠 **LLM Integration** - Claude & OpenAI for robot configuration
- 📚 **RAG System** - Context-aware responses using research papers

## 🛠️ Technology Stack

### Core Frameworks
- **Physics Simulation:** MuJoCo 3.0+, Isaac Lab 2.3.0
- **Deep Learning:** PyTorch 2.1+, Stable Baselines3
- **Frontend:** Streamlit 1.29+
- **Backend:** FastAPI, uvicorn
- **LLM:** Anthropic Claude, OpenAI GPT-4

### AI & ML
- **Reinforcement Learning:** Gymnasium, Stable Baselines3
- **LLM Integration:** OpenAI API, Anthropic API
- **RAG:** LangChain, ChromaDB, Sentence Transformers
- **Model Serving:** vLLM, Transformers, Accelerate

### Visualization & Streaming
- **Video Processing:** OpenCV, imageio, PyAV
- **Plotting:** Matplotlib, Plotly
- **Real-time Streaming:** WebSockets, aiohttp

## 📦 Project Structure

```
Flowtanflow/
├── app.py                      # Streamlit UI (run locally)
├── lightning_server.py         # FastAPI server (deploy to Lightning AI)
├── train_isaac.py              # Isaac Lab training script
├── requirements.txt            # Python dependencies
├── core/
│   ├── llm/                    # LLM integration modules
│   ├── rag/                    # RAG system
│   ├── recording/              # Episode recording
│   ├── rendering/              # MuJoCo rendering
│   └── streaming/              # WebSocket streaming
├── deployment/
│   ├── ros2_generator.py       # ROS2 code generation
│   └── standalone_generator.py # Standalone deployment
├── scripts/
│   ├── start_container.sh      # Start Isaac Lab container
│   ├── start_server.sh         # Start FastAPI server
│   ├── check_status.sh         # Check all components
│   ├── view_logs.sh            # Interactive log viewer
│   └── stop_all.sh             # Stop all services
└── Papers/                     # Research papers for RAG
```

## 🚀 Quick Start

### 1️⃣ Prerequisites

- Python 3.10+
- Lightning AI account (free)
- Anthropic API key (for Claude)
- OpenAI API key (optional)

### 2️⃣ Deploy to Lightning AI

```bash
# SSH into Lightning AI
ssh s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai

# Upload files
scp lightning_server.py s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai:~/roboforge/
scp train_isaac.py s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai:~/roboforge/
scp -r scripts s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai:~/roboforge/
```

### 3️⃣ Setup on Lightning AI

```bash
# Install Docker and Isaac Lab
cd ~/roboforge
./scripts/start_container.sh

# Set environment variables
export ANTHROPIC_API_KEY="your-key-here"
export OPENAI_API_KEY="your-key-here"

# Start the server
./scripts/start_server.sh
```

### 4️⃣ Run Streamlit Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set Lightning AI URL
export LIGHTNING_API_URL="https://your-studio-url:8000"

# Run Streamlit
streamlit run app.py
```

## 🎮 Supported Robots

### 🦾 Manipulators (Franka Emika Panda)
- **Pick & Place** - Lift cubes to target positions
- **Reach** - Touch goal positions with end-effector
- **Stack** - Stack multiple objects in sequence

### 🐕 Quadrupeds (Unitree A1)
- **Walk** - Flat terrain locomotion
- **Climb** - Rough terrain navigation
- **Run** - High-speed movement

### 🚶 Humanoids
- **Walk & Balance** - Bipedal locomotion control
- **Manipulation** - Full-body coordination tasks

## 💡 Example Workflow

1. **Create Robot Config** (via chat):
   ```
   User: "Build a 6-DOF robot arm with gripper to pick red cubes"
   Claude: Generates complete robot configuration
   ```

2. **Start Training**:
   - Choose timesteps (100k recommended)
   - Enable streaming and recording
   - Click "Start Training"
   - Training runs on L40S GPU in Isaac Lab

3. **View Results**:
   - Watch multi-camera views with real-time metrics
   - See success rate, rewards, episode length
   - Download trained model (.zip)
   - Replay episode videos (.mp4)

4. **Deploy**:
   - Generate ROS2 code
   - Generate standalone Python script
   - Deploy to real robot or simulation

## 🔧 Environment Variables

**Lightning AI (Server):**
```bash
export ANTHROPIC_API_KEY="your-anthropic-key"
export OPENAI_API_KEY="your-openai-key"           # Optional
```

**Local Machine (Streamlit):**
```bash
export LIGHTNING_API_URL="https://your-studio-url:8000"
```

## 📊 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Health check |
| `/generate_config` | POST | Generate robot config with LLM |
| `/train` | POST | Start training job |
| `/models` | GET | List saved models |
| `/models/{name}/download` | GET | Download model file |
| `/episodes` | GET | List recorded episodes |
| `/episodes/{id}/video` | GET | Get episode video |
| `/stream` | WebSocket | Real-time training frames |

## 🐛 Troubleshooting

### Connection Issues
```bash
# Check if server is running
curl https://your-studio-url:8000/

# Check status on Lightning AI
./scripts/check_status.sh
```

### Training Issues
```bash
# View logs on Lightning AI
./scripts/view_logs.sh

# Check Docker container
sudo docker logs isaac-lab
```

### Full Reset
```bash
# On Lightning AI
./scripts/stop_all.sh
sudo docker rm isaac-lab
./scripts/start_container.sh
./scripts/start_server.sh
```

## 🎯 Why Lightning AI?

**Before:** Modal serverless functions
**After:** Lightning AI with FastAPI + Docker

Isaac Lab requires:
- ✅ Interactive setup with GPU access
- ✅ SSH access for debugging
- ✅ Persistent container state
- ✅ Long-running sessions

**Benefits:**
- 🆓 **FREE L40S GPU** (48GB VRAM, unlimited time)
- 🔌 **SSH Access** for interactive setup
- ⏱️ **No Session Limits** unlike Colab/Kaggle
- 🎛️ **Full Control** over environment
- 🔍 **Better Debugging** with direct access

## 📚 Dependencies

### Core Libraries
```
mujoco>=3.0.0
gymnasium[robotics]>=0.29.0
stable-baselines3[extra]>=2.2.0
torch>=2.1.0
streamlit>=1.29.0
fastapi>=0.108.0
opencv-python>=4.8.0
```

### LLM & RAG
```
openai>=1.6.0
anthropic>=0.8.0
langchain>=0.1.0
chromadb>=0.4.0
sentence-transformers>=2.2.0
```

See `requirements.txt` for complete list.

## 🔗 Resources

- [Isaac Lab Documentation](https://isaac-sim.github.io/IsaacLab/)
- [Lightning AI Studio](https://lightning.ai/)
- [Stable Baselines3 Docs](https://stable-baselines3.readthedocs.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MuJoCo Physics](https://mujoco.org/)

## 🆘 Getting Help

1. Check the scripts documentation: `scripts/README.md`
2. Run status check: `./scripts/check_status.sh`
3. View logs: `./scripts/view_logs.sh`
4. Check server logs: `tail -f ~/roboforge/server.log`

## 📝 Version History

- **v3.0** (Current) - Lightning AI migration with Isaac Lab 2.3.0
- **v2.0** - Modal integration (deprecated)
- **v1.0** - Initial release with basic MuJoCo support

## 🤝 Contributing

Contributions are welcome! This project uses:
- Python 3.10+ with type hints
- Black for code formatting
- pytest for testing

## 📄 License

MIT License - see LICENSE file for details

---

## ✅ Deployment Status

**Platform:** Lightning AI Studio
**GPU:** NVIDIA L40S (FREE)
**SSH Access:** `ssh s_01k91ra0kcmfb2kzxp6k4mjrj8@ssh.lightning.ai`
**Status:** 🟢 Ready for Production

🚀 **Get started by deploying to Lightning AI!**
