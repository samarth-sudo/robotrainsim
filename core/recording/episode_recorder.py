"""
Episode Recorder - Records and saves best training episodes
"""

import numpy as np
import cv2
import json
import os
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import imageio


@dataclass
class EpisodeFrame:
    """Single frame from an episode"""
    frame_number: int
    external_frame: np.ndarray
    pov_frame: np.ndarray
    observation: np.ndarray
    action: np.ndarray
    reward: float
    done: bool
    info: Dict


@dataclass
class EpisodeMetadata:
    """Metadata for a recorded episode"""
    episode_number: int
    total_reward: float
    episode_length: int
    success: bool
    timestamp: str
    config_name: str
    average_reward: float
    max_reward: float
    min_reward: float


class EpisodeRecorder:
    """
    Records training episodes for replay and analysis

    Features:
    - Auto-save best episodes
    - Video generation (MP4)
    - Thumbnail creation
    - Episode metadata tracking
    """

    def __init__(
        self,
        save_dir: str = "/models/replays",
        max_episodes: int = 10,
        min_reward_threshold: Optional[float] = None,
        save_videos: bool = True,
        video_fps: int = 30
    ):
        """
        Initialize episode recorder

        Args:
            save_dir: Directory to save episodes
            max_episodes: Maximum episodes to keep
            min_reward_threshold: Minimum reward to save episode
            save_videos: Whether to save as video files
            video_fps: Video frame rate
        """
        self.save_dir = save_dir
        self.max_episodes = max_episodes
        self.min_reward_threshold = min_reward_threshold
        self.save_videos = save_videos
        self.video_fps = video_fps

        # Current episode buffer
        self.current_episode_frames: List[EpisodeFrame] = []
        self.episode_count = 0

        # Best episodes list (sorted by reward)
        self.best_episodes: List[EpisodeMetadata] = []

        # Create save directory
        os.makedirs(save_dir, exist_ok=True)

    def add_frame(
        self,
        external_frame: np.ndarray,
        pov_frame: np.ndarray,
        observation: np.ndarray,
        action: np.ndarray,
        reward: float,
        done: bool,
        info: Dict
    ):
        """
        Add a frame to current episode

        Args:
            external_frame: External camera frame
            pov_frame: Robot POV camera frame
            observation: Environment observation
            action: Action taken
            reward: Reward received
            done: Episode done flag
            info: Additional info
        """
        frame = EpisodeFrame(
            frame_number=len(self.current_episode_frames),
            external_frame=external_frame,
            pov_frame=pov_frame,
            observation=observation,
            action=action,
            reward=reward,
            done=done,
            info=info
        )

        self.current_episode_frames.append(frame)

        if done:
            self._finalize_episode()

    def _finalize_episode(self):
        """Process and save episode if it meets criteria"""
        if not self.current_episode_frames:
            return

        # Calculate episode metrics
        total_reward = sum(f.reward for f in self.current_episode_frames)
        episode_length = len(self.current_episode_frames)
        rewards = [f.reward for f in self.current_episode_frames]

        # Check success (from last frame info)
        success = self.current_episode_frames[-1].info.get('is_success', False)

        # Create metadata
        metadata = EpisodeMetadata(
            episode_number=self.episode_count,
            total_reward=total_reward,
            episode_length=episode_length,
            success=success,
            timestamp=datetime.now().isoformat(),
            config_name="robot",  # TODO: Get from config
            average_reward=np.mean(rewards),
            max_reward=max(rewards),
            min_reward=min(rewards)
        )

        # Check if episode should be saved
        should_save = self._should_save_episode(metadata)

        if should_save:
            self._save_episode(metadata)

        # Clear buffer
        self.current_episode_frames = []
        self.episode_count += 1

    def _should_save_episode(self, metadata: EpisodeMetadata) -> bool:
        """Determine if episode should be saved"""

        # Check minimum reward threshold
        if self.min_reward_threshold is not None:
            if metadata.total_reward < self.min_reward_threshold:
                return False

        # If we haven't hit max episodes, save it
        if len(self.best_episodes) < self.max_episodes:
            return True

        # Otherwise, check if it's better than worst saved episode
        worst_episode = min(self.best_episodes, key=lambda e: e.total_reward)
        return metadata.total_reward > worst_episode.total_reward

    def _save_episode(self, metadata: EpisodeMetadata):
        """Save episode to disk"""

        episode_dir = os.path.join(self.save_dir, f"episode_{metadata.episode_number}")
        os.makedirs(episode_dir, exist_ok=True)

        # Save metadata
        metadata_path = os.path.join(episode_dir, "metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(asdict(metadata), f, indent=2)

        # Save video if enabled
        if self.save_videos:
            video_path = os.path.join(episode_dir, "episode.mp4")
            self._save_video(video_path)

            # Generate thumbnail
            thumbnail_path = os.path.join(episode_dir, "thumbnail.jpg")
            self._generate_thumbnail(thumbnail_path)

        # Save raw data (optional, for analysis)
        data_path = os.path.join(episode_dir, "data.npz")
        self._save_raw_data(data_path)

        # Update best episodes list
        self.best_episodes.append(metadata)
        self.best_episodes.sort(key=lambda e: e.total_reward, reverse=True)

        # Keep only top N episodes
        if len(self.best_episodes) > self.max_episodes:
            # Remove worst episode files
            worst = self.best_episodes.pop()
            worst_dir = os.path.join(self.save_dir, f"episode_{worst.episode_number}")
            if os.path.exists(worst_dir):
                import shutil
                shutil.rmtree(worst_dir)

        print(f"💾 Saved episode {metadata.episode_number} (reward: {metadata.total_reward:.2f})")

    def _save_video(self, video_path: str):
        """Save episode as MP4 video"""

        if not self.current_episode_frames:
            return

        # Use external camera frames
        frames = [f.external_frame for f in self.current_episode_frames]

        # Convert RGB to BGR for OpenCV
        frames_bgr = [cv2.cvtColor(f, cv2.COLOR_RGB2BGR) for f in frames]

        # Write video using imageio (better codec support)
        with imageio.get_writer(video_path, fps=self.video_fps, codec='libx264') as writer:
            for frame in frames:
                writer.append_data(frame)

        print(f"   📹 Video saved: {video_path}")

    def _generate_thumbnail(self, thumbnail_path: str):
        """Generate thumbnail from middle frame"""

        if not self.current_episode_frames:
            return

        # Get middle frame
        mid_idx = len(self.current_episode_frames) // 2
        mid_frame = self.current_episode_frames[mid_idx].external_frame

        # Convert RGB to BGR and save
        mid_frame_bgr = cv2.cvtColor(mid_frame, cv2.COLOR_RGB2BGR)
        cv2.imwrite(thumbnail_path, mid_frame_bgr)

    def _save_raw_data(self, data_path: str):
        """Save raw episode data for analysis"""

        observations = np.array([f.observation for f in self.current_episode_frames])
        actions = np.array([f.action for f in self.current_episode_frames])
        rewards = np.array([f.reward for f in self.current_episode_frames])

        np.savez_compressed(
            data_path,
            observations=observations,
            actions=actions,
            rewards=rewards
        )

    def get_best_episodes(self) -> List[EpisodeMetadata]:
        """Get list of best recorded episodes"""
        return sorted(self.best_episodes, key=lambda e: e.total_reward, reverse=True)

    def get_episode_stats(self) -> Dict:
        """Get recording statistics"""
        if not self.best_episodes:
            return {
                'total_recorded': 0,
                'best_reward': 0,
                'average_reward': 0,
                'success_rate': 0
            }

        rewards = [e.total_reward for e in self.best_episodes]
        successes = sum(1 for e in self.best_episodes if e.success)

        return {
            'total_recorded': len(self.best_episodes),
            'best_reward': max(rewards),
            'average_reward': np.mean(rewards),
            'worst_reward': min(rewards),
            'success_rate': successes / len(self.best_episodes) * 100
        }


class RecordingCallback:
    """
    Callback for recording episodes during training
    Compatible with Stable-Baselines3
    """

    def __init__(
        self,
        recorder: EpisodeRecorder,
        renderer,
        record_frequency: int = 1
    ):
        """
        Args:
            recorder: EpisodeRecorder instance
            renderer: HDMuJoCoRenderer instance
            record_frequency: Record every N episodes
        """
        self.recorder = recorder
        self.renderer = renderer
        self.record_frequency = record_frequency
        self.episode_count = 0
        self.should_record = False

    def on_episode_start(self):
        """Called at start of episode"""
        self.should_record = (self.episode_count % self.record_frequency == 0)

    def on_step(self, observation, action, reward, done, info):
        """Called at each step"""
        if not self.should_record:
            return

        # Render frames
        frames = self.renderer.render_frame()

        # Record frame
        self.recorder.add_frame(
            external_frame=frames['external'],
            pov_frame=frames['pov'],
            observation=observation,
            action=action,
            reward=reward,
            done=done,
            info=info
        )

    def on_episode_end(self):
        """Called at end of episode"""
        self.episode_count += 1


def load_episode_metadata(episode_dir: str) -> Optional[EpisodeMetadata]:
    """
    Load episode metadata from directory

    Args:
        episode_dir: Path to episode directory

    Returns:
        EpisodeMetadata or None if not found
    """
    metadata_path = os.path.join(episode_dir, "metadata.json")

    if not os.path.exists(metadata_path):
        return None

    with open(metadata_path, 'r') as f:
        data = json.load(f)

    return EpisodeMetadata(**data)


def list_recorded_episodes(save_dir: str) -> List[Dict]:
    """
    List all recorded episodes in directory

    Args:
        save_dir: Directory containing episodes

    Returns:
        List of episode info dictionaries
    """
    if not os.path.exists(save_dir):
        return []

    episodes = []

    for item in os.listdir(save_dir):
        episode_dir = os.path.join(save_dir, item)

        if not os.path.isdir(episode_dir):
            continue

        metadata = load_episode_metadata(episode_dir)

        if metadata:
            episodes.append({
                'metadata': asdict(metadata),
                'video_path': os.path.join(episode_dir, "episode.mp4"),
                'thumbnail_path': os.path.join(episode_dir, "thumbnail.jpg"),
                'data_path': os.path.join(episode_dir, "data.npz")
            })

    # Sort by reward
    episodes.sort(key=lambda e: e['metadata']['total_reward'], reverse=True)

    return episodes
