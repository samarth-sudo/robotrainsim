"""
Lightning AI Studio - FastAPI Server
Replaces Modal functions with Lightning AI deployment
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import subprocess
import json
import os
import base64

app = FastAPI(title="Lovable RoboForge - Lightning AI")

# Configuration
DOCKER_CONTAINER_NAME = "isaac-lab"
MODELS_DIR = "/home/zeus/models"  # Lightning AI home directory
VIDEOS_DIR = "/home/zeus/models/videos"


class RobotConfig(BaseModel):
    prompt: str
    provider: str = "anthropic"


class TrainingRequest(BaseModel):
    config: Dict[str, Any]
    timesteps: int = 100000
    enable_streaming: bool = True
    enable_recording: bool = True


@app.get("/")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "platform": "Lightning AI Studio",
        "version": "3.0.0",
        "features": [
            "Isaac Lab GPU Training",
            "Multi-Camera Streaming",
            "Episode Recording",
            "SSH Access",
            "L40S GPU Support"
        ]
    }


@app.post("/generate_config")
def generate_robot_config(request: RobotConfig) -> Dict[str, Any]:
    """Generate robot configuration from natural language"""
    import datetime

    system_prompt = """Extract robot specifications from the user's description.
Return JSON with: name, dof, gripper, task, robot_type, objects, object_colors, workspace_size, rewards.

robot_type should be one of: "manipulator", "quadruped", "humanoid", "mobile_manipulator"
task should be one of: "pick_and_place", "reach", "stack", "walk", "climb", "navigate"
"""

    if request.provider == "openai":
        import openai
        client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        config = json.loads(response.choices[0].message.content)

    elif request.provider == "anthropic":
        import anthropic
        import re
        client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2048,
            messages=[{"role": "user", "content": f"{system_prompt}\n\nUser: {request.prompt}"}]
        )

        # Extract JSON from response
        response_text = response.content[0].text
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            config = json.loads(json_match.group(1))
        else:
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                config = json.loads(json_match.group(0))
            else:
                config = json.loads(response_text)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {request.provider}")

    config["created_at"] = datetime.datetime.now().isoformat()
    config["prompt"] = request.prompt

    # Set defaults
    if "robot_type" not in config:
        config["robot_type"] = "manipulator"
    if "task" not in config:
        config["task"] = "pick_and_place"

    return config


@app.post("/train")
def train_with_streaming(request: TrainingRequest) -> Dict[str, Any]:
    """
    Start training inside Isaac Lab Docker container
    """
    try:
        # Save config to file
        config_path = f"{MODELS_DIR}/temp_config.json"
        os.makedirs(MODELS_DIR, exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(request.config, f)

        # Run training inside Docker container
        cmd = [
            "sudo", "docker", "exec",
            "-e", f"CONFIG_PATH=/models/temp_config.json",
            "-e", f"TIMESTEPS={request.timesteps}",
            "-e", f"ENABLE_STREAMING={int(request.enable_streaming)}",
            "-e", f"ENABLE_RECORDING={int(request.enable_recording)}",
            DOCKER_CONTAINER_NAME,
            "python3", "/workspace/train.py"
        ]

        print(f"🚀 Starting training with command: {' '.join(cmd)}")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600  # 1 hour timeout
        )

        if result.returncode != 0:
            raise HTTPException(
                status_code=500,
                detail=f"Training failed: {result.stderr}"
            )

        # Parse result
        try:
            training_result = json.loads(result.stdout.split('\n')[-2])  # Second to last line
        except:
            training_result = {
                "status": "completed",
                "stdout": result.stdout,
                "stderr": result.stderr
            }

        return training_result

    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Training timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/models")
def list_trained_models() -> List[Dict[str, Any]]:
    """List all trained models"""
    if not os.path.exists(MODELS_DIR):
        return []

    models = []
    for file in os.listdir(MODELS_DIR):
        if file.endswith("_policy.zip"):
            model_path = os.path.join(MODELS_DIR, file)
            models.append({
                "name": file.replace("_policy.zip", ""),
                "path": model_path,
                "size": os.path.getsize(model_path)
            })

    return models


@app.get("/models/{model_name}/download")
def download_model(model_name: str):
    """Download trained model"""
    model_path = f"{MODELS_DIR}/{model_name}_policy.zip"

    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail=f"Model not found: {model_name}")

    return FileResponse(
        model_path,
        media_type="application/zip",
        filename=f"{model_name}_policy.zip"
    )


@app.get("/episodes")
def list_recorded_episodes() -> List[Dict[str, Any]]:
    """List all recorded episodes"""
    if not os.path.exists(VIDEOS_DIR):
        return []

    episodes = []
    for file in os.listdir(VIDEOS_DIR):
        if file.endswith(".mp4"):
            video_path = os.path.join(VIDEOS_DIR, file)
            episodes.append({
                "filename": file,
                "path": video_path,
                "size": os.path.getsize(video_path),
                "episode_number": len(episodes)
            })

    return episodes


@app.get("/episodes/{episode_number}/video")
def get_episode_video(episode_number: int):
    """Get video file for specific episode"""
    videos = sorted([f for f in os.listdir(VIDEOS_DIR) if f.endswith(".mp4")])

    if episode_number >= len(videos):
        raise HTTPException(status_code=404, detail=f"Episode {episode_number} not found")

    video_path = os.path.join(VIDEOS_DIR, videos[episode_number])
    return FileResponse(video_path, media_type="video/mp4")


if __name__ == "__main__":
    import uvicorn

    print("🚀 Starting Lovable RoboForge Server on Lightning AI")
    print("📍 Server will be available at: https://your-studio-url:8000")
    print("📖 API docs at: https://your-studio-url:8000/docs")

    uvicorn.run(app, host="0.0.0.0", port=8000)
