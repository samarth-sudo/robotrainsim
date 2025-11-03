"""
Replay Generator - Creates playable replays from recorded episodes
"""

import cv2
import numpy as np
from typing import List, Optional, Tuple
import os


class ReplayGenerator:
    """
    Generate video replays with annotations and overlays

    Features:
    - Side-by-side camera views
    - Metric overlays
    - Slow motion
    - Highlight detection
    """

    def __init__(self, fps: int = 30):
        """
        Args:
            fps: Output video frame rate
        """
        self.fps = fps

    def create_side_by_side_video(
        self,
        episode_dir: str,
        output_path: str,
        show_metrics: bool = True
    ):
        """
        Create side-by-side video (external + POV cameras)

        Args:
            episode_dir: Path to episode directory
            output_path: Output video path
            show_metrics: Whether to overlay metrics
        """
        # Load episode data
        data = np.load(os.path.join(episode_dir, "data.npz"))
        rewards = data['rewards']

        # TODO: Load and combine frames
        # This is a placeholder - full implementation would load actual frames
        print(f"📹 Generating replay: {output_path}")

    def add_metric_overlay(
        self,
        frame: np.ndarray,
        episode_number: int,
        frame_number: int,
        reward: float,
        total_reward: float
    ) -> np.ndarray:
        """
        Add metric overlay to frame

        Args:
            frame: Input frame
            episode_number: Episode number
            frame_number: Current frame
            reward: Step reward
            total_reward: Cumulative reward

        Returns:
            Frame with overlays
        """
        overlay = frame.copy()

        # Add semi-transparent background for metrics
        cv2.rectangle(overlay, (10, 10), (300, 150), (0, 0, 0), -1)
        overlay = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

        # Add text
        font = cv2.FONT_HERSHEY_SIMPLEX
        y_offset = 40

        cv2.putText(overlay, f"Episode: {episode_number}",
                   (20, y_offset), font, 0.6, (255, 255, 255), 2)

        cv2.putText(overlay, f"Frame: {frame_number}",
                   (20, y_offset + 30), font, 0.6, (255, 255, 255), 2)

        cv2.putText(overlay, f"Reward: {reward:.2f}",
                   (20, y_offset + 60), font, 0.6, (0, 255, 0), 2)

        cv2.putText(overlay, f"Total: {total_reward:.2f}",
                   (20, y_offset + 90), font, 0.6, (0, 255, 255), 2)

        return overlay
