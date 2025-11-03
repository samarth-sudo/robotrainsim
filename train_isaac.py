"""
Standalone Isaac Lab Training Script
Runs inside Docker container, called by Lightning AI server
"""

import os
import sys
import json
import argparse
import subprocess

# Parse environment variables
CONFIG_PATH = os.environ.get("CONFIG_PATH", "/models/temp_config.json")
TIMESTEPS = int(os.environ.get("TIMESTEPS", "100000"))
ENABLE_STREAMING = bool(int(os.environ.get("ENABLE_STREAMING", "1")))
ENABLE_RECORDING = bool(int(os.environ.get("ENABLE_RECORDING", "1")))

def map_config_to_isaac_env(config):
    """Map user config to appropriate Isaac Lab environment"""
    robot_type = config.get("robot_type", "manipulator")
    task = config.get("task", "pick_and_place")

    env_map = {
        ("manipulator", "pick_and_place"): "Isaac-Lift-Cube-Franka-v0",
        ("manipulator", "reach"): "Isaac-Reach-Franka-v0",
        ("manipulator", "stack"): "Isaac-Stack-Cube-Franka-v0",
        ("quadruped", "walk"): "Isaac-Velocity-Flat-Unitree-A1-v0",
        ("quadruped", "climb"): "Isaac-Velocity-Rough-Unitree-A1-v0",
        ("humanoid", "walk"): "Isaac-Humanoid-v0",
    }

    key = (robot_type, task)
    return env_map.get(key, "Isaac-Lift-Cube-Franka-v0")


def main():
    """Main training function"""
    import torch
    import numpy as np
    import time
    import cv2
    import base64

    # Load config
    with open(CONFIG_PATH, 'r') as f:
        config = json.load(f)

    print("🔍 Verifying Isaac Lab environment...")

    # Initialize Isaac Lab
    from isaaclab.app import AppLauncher

    # Launch Isaac Sim in headless mode with cameras enabled
    app_launcher = AppLauncher(headless=True, enable_cameras=True)
    simulation_app = app_launcher.app

    # Import after AppLauncher
    import gymnasium as gym
    from stable_baselines3 import PPO
    from stable_baselines3.common.callbacks import BaseCallback

    # Try to import SB3 wrapper
    try:
        from isaaclab_rl.sb3 import Sb3VecEnvWrapper
        print("✅ Isaac Lab SB3 integration available")
    except ImportError as e:
        print(f"⚠️  SB3 wrapper not found: {e}")
        print("   Installing stable-baselines3 integration...")
        subprocess.run([sys.executable, "-m", "pip", "install", "stable-baselines3"], check=True)
        from isaaclab_rl.sb3 import Sb3VecEnvWrapper
        print("✅ SB3 integration installed")

    from isaaclab.sensors import Camera, CameraCfg
    import isaaclab.sim as sim_utils

    print(f"🚀 Isaac Lab Training Started")
    print(f"   GPU: {torch.cuda.get_device_name(0)}")
    print(f"   Config: {config['name']} ({config.get('dof', 6)} DOF)")
    print(f"   Robot Type: {config.get('robot_type', 'manipulator')}")
    print(f"   Task: {config.get('task', 'pick_and_place')}")

    # Map config to environment
    env_id = map_config_to_isaac_env(config)
    print(f"   Environment: {env_id}")

    # Create environment
    num_envs = 48

    env = gym.make(
        env_id,
        num_envs=num_envs,
        render_mode="rgb_array" if ENABLE_STREAMING else None
    )

    # Add video recording if enabled
    if ENABLE_RECORDING:
        video_kwargs = {
            "video_folder": "/models/videos",
            "step_trigger": lambda step: step % 2000 == 0,
            "video_length": 200,
            "disable_logger": True,
        }
        env = gym.wrappers.RecordVideo(env, **video_kwargs)
        print("   💾 Video recording enabled")

    # Wrap for Stable-Baselines3
    env = Sb3VecEnvWrapper(env)

    # Frame buffer for streaming
    frame_buffer = []

    # Training callback
    class StreamingCallback(BaseCallback):
        def __init__(self):
            super().__init__()
            self.episode_count = 0
            self.episode_rewards = []
            self.step_count = 0
            self.current_episode_reward = 0
            self.success_count = 0

        def _on_step(self) -> bool:
            self.step_count += 1

            # Track rewards
            if len(self.locals.get("rewards", [])) > 0:
                self.current_episode_reward += self.locals["rewards"][0]

            # Check for episode end
            if len(self.locals.get("dones", [])) > 0 and self.locals["dones"][0]:
                self.episode_rewards.append(self.current_episode_reward)
                self.episode_count += 1

                # Check success
                if len(self.locals.get("infos", [])) > 0:
                    info = self.locals["infos"][0]
                    if isinstance(info, dict) and info.get("is_success", False):
                        self.success_count += 1

                self.current_episode_reward = 0

            # Capture frames for streaming every 50 steps
            if ENABLE_STREAMING and self.step_count % 50 == 0:
                try:
                    frame = env.render()
                    if frame is not None:
                        # Add overlay
                        font = cv2.FONT_HERSHEY_SIMPLEX
                        cv2.putText(frame, f"Step: {self.step_count:,}", (10, 30),
                                   font, 0.6, (0, 255, 0), 2)
                        cv2.putText(frame, f"Episode: {self.episode_count}", (10, 60),
                                   font, 0.6, (255, 255, 255), 2)

                        # Encode as JPEG
                        success, encoded = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                        if success:
                            frame_buffer.append(base64.b64encode(encoded.tobytes()).decode('utf-8'))
                            if len(frame_buffer) > 100:
                                frame_buffer.pop(0)
                except Exception as e:
                    print(f"Frame capture error: {e}")

            # Log progress every 2000 steps
            if self.step_count % 2000 == 0:
                elapsed = time.time() - self.start_time if hasattr(self, 'start_time') else 0
                fps = self.step_count / elapsed if elapsed > 0 else 0
                mean_reward = np.mean(self.episode_rewards[-10:]) if self.episode_rewards else 0
                success_rate = self.success_count / max(1, self.episode_count)

                print(f"   ⏱️  Step {self.step_count:,}/{TIMESTEPS:,} | "
                      f"FPS: {fps:.0f} | "
                      f"Episodes: {self.episode_count} | "
                      f"Mean Reward: {mean_reward:.2f} | "
                      f"Success: {success_rate:.1%}")

            return True

        def _on_rollout_start(self):
            if not hasattr(self, 'start_time'):
                self.start_time = time.time()

    # Create PPO model
    print("🎓 Creating PPO model...")
    model = PPO(
        "MlpPolicy",
        env,
        device="cuda",
        n_steps=2048,
        batch_size=64,
        n_epochs=10,
        learning_rate=3e-4,
        gamma=0.99,
        verbose=1,
        tensorboard_log="/models/tensorboard"
    )

    print("🎓 Training started...")

    # Train
    callback = StreamingCallback()
    model.learn(
        total_timesteps=TIMESTEPS,
        callback=callback,
        progress_bar=True
    )

    print("✅ Training complete!")

    # Save model
    model_name = config['name'].lower().replace(' ', '_')
    model_path = f"/models/{model_name}_policy.zip"
    model.save(model_path)

    print(f"💾 Model saved: {model_path}")

    # Evaluation
    print("🧪 Running evaluation...")
    n_eval_episodes = 20
    episode_rewards = []
    success_count = 0

    for ep in range(n_eval_episodes):
        obs = env.reset()
        done = False
        episode_reward = 0

        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, done, info = env.step(action)
            episode_reward += reward[0] if isinstance(reward, (list, np.ndarray)) else reward

            if isinstance(info, list) and len(info) > 0:
                if isinstance(info[0], dict) and info[0].get("is_success", False):
                    success_count += 1
                    break

        episode_rewards.append(episode_reward)

    env.close()
    simulation_app.close()

    mean_reward = np.mean(episode_rewards)
    std_reward = np.std(episode_rewards)
    success_rate = success_count / n_eval_episodes

    print(f"📊 Evaluation: {mean_reward:.2f} ± {std_reward:.2f}")
    print(f"📊 Success Rate: {success_rate:.1%}")

    # Output result as JSON
    result = {
        "model_path": model_path,
        "mean_reward": float(mean_reward),
        "std_reward": float(std_reward),
        "success_rate": float(success_rate),
        "n_eval_episodes": n_eval_episodes,
        "training_timesteps": TIMESTEPS,
        "success": True,
        "preview_frames": frame_buffer[-10:] if frame_buffer else [],
        "total_frames_captured": len(frame_buffer),
        "environment": env_id,
        "num_episodes_trained": callback.episode_count
    }

    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
