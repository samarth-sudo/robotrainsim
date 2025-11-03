"""
HD MuJoCo Renderer - 30 FPS with multiple cameras
Optimized for Modal GPU rendering
"""

import mujoco
import numpy as np
import time
from typing import Dict, Optional, Tuple, List


class HDMuJoCoRenderer:
    """
    High-definition MuJoCo renderer supporting 30 FPS at 1280x720

    Features:
    - External camera (rotatable, 3rd person view)
    - Robot POV camera (mounted on end-effector)
    - Optimized for GPU rendering
    - Real-time performance monitoring
    """

    def __init__(
        self,
        model: mujoco.MjModel,
        data: mujoco.MjData,
        external_size: Tuple[int, int] = (1280, 720),
        pov_size: Tuple[int, int] = (640, 480)
    ):
        """
        Initialize HD renderer

        Args:
            model: MuJoCo model
            data: MuJoCo data
            external_size: (width, height) for external camera
            pov_size: (width, height) for robot POV camera
        """
        self.model = model
        self.data = data

        # External camera setup (3rd person view)
        self.external_cam = mujoco.MjvCamera()
        self.external_cam.type = mujoco.mjtCamera.mjCAMERA_FREE
        self.external_cam.distance = 2.5
        self.external_cam.azimuth = 135
        self.external_cam.elevation = -20
        self.external_cam.lookat = np.array([0, 0, 0.5])

        # Robot POV camera settings
        self.pov_cam_id = self._find_or_create_pov_camera()

        # Create renderers
        self.external_width, self.external_height = external_size
        self.pov_width, self.pov_height = pov_size

        self.external_renderer = mujoco.Renderer(
            self.model,
            height=self.external_height,
            width=self.external_width
        )

        self.pov_renderer = mujoco.Renderer(
            self.model,
            height=self.pov_height,
            width=self.pov_width
        )

        # Performance tracking
        self.frame_count = 0
        self.start_time = time.time()
        self.last_frame_time = time.time()

    def _find_or_create_pov_camera(self) -> int:
        """Find or create robot POV camera"""
        # Try to find existing camera on end-effector
        for i in range(self.model.ncam):
            cam_name = mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_CAMERA, i)
            if cam_name and "pov" in cam_name.lower():
                return i

        # If no POV camera found, use first camera or -1
        return 0 if self.model.ncam > 0 else -1

    def render_frame(
        self,
        update_camera: bool = True,
        camera_rotation: Optional[Tuple[float, float]] = None
    ) -> Dict[str, np.ndarray]:
        """
        Render both camera views at current timestep

        Args:
            update_camera: Whether to update camera position
            camera_rotation: Optional (azimuth, elevation) for external camera

        Returns:
            Dictionary with 'external' and 'pov' frame arrays
        """
        # Update external camera if requested
        if update_camera and camera_rotation:
            self.external_cam.azimuth, self.external_cam.elevation = camera_rotation

        # Render external view
        self.external_renderer.update_scene(self.data, camera=self.external_cam)
        external_frame = self.external_renderer.render()

        # Render robot POV
        if self.pov_cam_id >= 0:
            self.pov_renderer.update_scene(self.data, camera=self.pov_cam_id)
            pov_frame = self.pov_renderer.render()
        else:
            # Fallback: render from default camera
            self.pov_renderer.update_scene(self.data)
            pov_frame = self.pov_renderer.render()

        # Update performance metrics
        self.frame_count += 1
        current_time = time.time()
        frame_time = current_time - self.last_frame_time
        self.last_frame_time = current_time

        return {
            'external': external_frame,  # (H, W, 3) RGB uint8
            'pov': pov_frame,            # (H, W, 3) RGB uint8
            'timestamp': current_time,
            'frame_number': self.frame_count,
            'frame_time': frame_time,
            'fps': 1.0 / frame_time if frame_time > 0 else 0
        }

    def render_trajectory(
        self,
        states: List[np.ndarray],
        target_fps: int = 30
    ) -> List[Dict[str, np.ndarray]]:
        """
        Render a full trajectory at specified FPS

        Args:
            states: List of MuJoCo state vectors
            target_fps: Target frames per second

        Returns:
            List of frame dictionaries
        """
        frames = []
        frame_interval = 1.0 / target_fps

        for state in states:
            # Set MuJoCo state
            self.data.qpos[:] = state[:self.model.nq]
            if len(state) > self.model.nq:
                self.data.qvel[:] = state[self.model.nq:]

            mujoco.mj_forward(self.model, self.data)

            # Render frame
            frame = self.render_frame()
            frames.append(frame)

            # Maintain target FPS
            time.sleep(max(0, frame_interval - frame['frame_time']))

        return frames

    def get_performance_stats(self) -> Dict[str, float]:
        """Get rendering performance statistics"""
        elapsed = time.time() - self.start_time
        avg_fps = self.frame_count / elapsed if elapsed > 0 else 0

        return {
            'total_frames': self.frame_count,
            'elapsed_time': elapsed,
            'average_fps': avg_fps,
            'target_fps': 30.0,
            'performance_ratio': avg_fps / 30.0
        }

    def rotate_camera(self, delta_azimuth: float, delta_elevation: float):
        """Rotate external camera by delta amounts"""
        self.external_cam.azimuth += delta_azimuth
        self.external_cam.elevation += delta_elevation

        # Clamp elevation to avoid gimbal lock
        self.external_cam.elevation = np.clip(self.external_cam.elevation, -89, 89)

    def zoom_camera(self, delta_distance: float):
        """Zoom external camera"""
        self.external_cam.distance = max(0.5, self.external_cam.distance + delta_distance)

    def reset_camera(self):
        """Reset external camera to default position"""
        self.external_cam.distance = 2.5
        self.external_cam.azimuth = 135
        self.external_cam.elevation = -20
        self.external_cam.lookat = np.array([0, 0, 0.5])

    def close(self):
        """Cleanup renderers"""
        self.external_renderer.close()
        self.pov_renderer.close()


class RenderCallback:
    """Callback for rendering during training"""

    def __init__(self, renderer: HDMuJoCoRenderer, render_frequency: int = 1):
        """
        Args:
            renderer: HDMuJoCoRenderer instance
            render_frequency: Render every N steps (1 = every step, 2 = every other step)
        """
        self.renderer = renderer
        self.render_frequency = render_frequency
        self.step_count = 0
        self.frames = []

    def __call__(self, locals_dict: Dict, globals_dict: Dict) -> bool:
        """Called during training"""
        self.step_count += 1

        if self.step_count % self.render_frequency == 0:
            # Render current state
            frame = self.renderer.render_frame()
            self.frames.append(frame)

        return True  # Continue training

    def get_frames(self) -> List[Dict[str, np.ndarray]]:
        """Get all rendered frames"""
        return self.frames

    def clear_frames(self):
        """Clear frame buffer"""
        self.frames = []


# Utility functions
def create_renderer_from_env(env, external_size=(1280, 720), pov_size=(640, 480)):
    """
    Create HD renderer from Gymnasium environment

    Args:
        env: Gymnasium environment with MuJoCo model
        external_size: External camera resolution
        pov_size: POV camera resolution

    Returns:
        HDMuJoCoRenderer instance
    """
    if not hasattr(env, 'model') or not hasattr(env, 'data'):
        raise ValueError("Environment must have 'model' and 'data' attributes")

    return HDMuJoCoRenderer(
        env.model,
        env.data,
        external_size=external_size,
        pov_size=pov_size
    )


def render_episode_video(
    renderer: HDMuJoCoRenderer,
    states: List[np.ndarray],
    output_path: str,
    fps: int = 30,
    codec: str = 'mp4v'
):
    """
    Render and save episode as video

    Args:
        renderer: HDMuJoCoRenderer instance
        states: List of state vectors
        output_path: Output video file path
        fps: Video frame rate
        codec: Video codec
    """
    import cv2

    # Render all frames
    frames = renderer.render_trajectory(states, target_fps=fps)

    # Setup video writer
    height, width = frames[0]['external'].shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*codec)
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    # Write frames
    for frame in frames:
        # Convert RGB to BGR for OpenCV
        bgr_frame = cv2.cvtColor(frame['external'], cv2.COLOR_RGB2BGR)
        out.write(bgr_frame)

    out.release()
    print(f"✅ Video saved to: {output_path}")
