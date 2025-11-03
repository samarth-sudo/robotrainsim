"""
Frame Streamer - Encodes and streams frames for real-time visualization
Optimized for 30 FPS HD streaming from Modal GPU to browser
"""

import cv2
import numpy as np
import base64
import time
from typing import Dict, Optional, Tuple
from queue import Queue, Full
import asyncio


class FrameStreamer:
    """
    High-performance frame streamer for real-time visualization

    Features:
    - JPEG compression for bandwidth efficiency
    - Frame buffering for smooth playback
    - Adaptive quality based on network conditions
    - Metrics tracking (FPS, latency)
    """

    def __init__(
        self,
        target_fps: int = 30,
        jpeg_quality: int = 85,
        buffer_size: int = 5,
        max_width: int = 1280
    ):
        """
        Initialize frame streamer

        Args:
            target_fps: Target frames per second
            jpeg_quality: JPEG compression quality (0-100)
            buffer_size: Number of frames to buffer
            max_width: Maximum frame width (for bandwidth control)
        """
        self.target_fps = target_fps
        self.frame_interval = 1.0 / target_fps
        self.jpeg_quality = jpeg_quality
        self.max_width = max_width

        # Frame buffer (thread-safe queue)
        self.buffer = Queue(maxsize=buffer_size)

        # Performance metrics
        self.frames_sent = 0
        self.bytes_sent = 0
        self.start_time = time.time()
        self.last_frame_time = time.time()

        # Adaptive quality
        self.adaptive_quality = True
        self.min_quality = 60
        self.max_quality = 95

    def encode_frame(
        self,
        frame: np.ndarray,
        camera_name: str = "external",
        resize: bool = True
    ) -> Dict[str, any]:
        """
        Encode a single frame as JPEG

        Args:
            frame: RGB frame array (H, W, 3)
            camera_name: Name of camera (for labeling)
            resize: Whether to resize if too large

        Returns:
            Dictionary with encoded frame and metadata
        """
        # Resize if needed
        if resize and frame.shape[1] > self.max_width:
            scale = self.max_width / frame.shape[1]
            new_width = self.max_width
            new_height = int(frame.shape[0] * scale)
            frame = cv2.resize(frame, (new_width, new_height))

        # Encode as JPEG
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality]
        success, encoded = cv2.imencode('.jpg', frame, encode_params)

        if not success:
            raise RuntimeError("Failed to encode frame")

        # Convert to base64
        frame_bytes = encoded.tobytes()
        frame_b64 = base64.b64encode(frame_bytes).decode('utf-8')

        # Update metrics
        self.frames_sent += 1
        self.bytes_sent += len(frame_bytes)

        current_time = time.time()
        frame_time = current_time - self.last_frame_time
        self.last_frame_time = current_time

        return {
            'camera': camera_name,
            'data': f'data:image/jpeg;base64,{frame_b64}',
            'timestamp': current_time,
            'frame_number': self.frames_sent,
            'size_bytes': len(frame_bytes),
            'quality': self.jpeg_quality,
            'fps': 1.0 / frame_time if frame_time > 0 else 0,
            'resolution': (frame.shape[1], frame.shape[0])
        }

    def encode_multi_camera(
        self,
        frames: Dict[str, np.ndarray],
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Encode multiple camera frames

        Args:
            frames: Dictionary of {camera_name: frame_array}
            metadata: Optional metadata to include (metrics, etc.)

        Returns:
            Combined dictionary with all encoded frames
        """
        result = {
            'timestamp': time.time(),
            'cameras': {}
        }

        # Encode each camera
        for camera_name, frame in frames.items():
            encoded = self.encode_frame(frame, camera_name)
            result['cameras'][camera_name] = encoded

        # Add metadata
        if metadata:
            result['metadata'] = metadata

        # Add streaming stats
        result['stats'] = self.get_stats()

        return result

    def get_stats(self) -> Dict:
        """Get streaming performance statistics"""
        elapsed = time.time() - self.start_time
        avg_fps = self.frames_sent / elapsed if elapsed > 0 else 0
        bandwidth_mbps = (self.bytes_sent * 8) / (elapsed * 1_000_000) if elapsed > 0 else 0

        return {
            'frames_sent': self.frames_sent,
            'bytes_sent': self.bytes_sent,
            'elapsed_time': elapsed,
            'average_fps': avg_fps,
            'bandwidth_mbps': bandwidth_mbps,
            'current_quality': self.jpeg_quality,
            'buffer_size': self.buffer.qsize()
        }

    def adjust_quality(self, target_bandwidth_mbps: float):
        """
        Adjust JPEG quality to meet bandwidth target

        Args:
            target_bandwidth_mbps: Target bandwidth in Mbps
        """
        if not self.adaptive_quality:
            return

        stats = self.get_stats()
        current_bandwidth = stats['bandwidth_mbps']

        if current_bandwidth > target_bandwidth_mbps * 1.1:
            # Reduce quality
            self.jpeg_quality = max(
                self.min_quality,
                self.jpeg_quality - 5
            )
        elif current_bandwidth < target_bandwidth_mbps * 0.9:
            # Increase quality
            self.jpeg_quality = min(
                self.max_quality,
                self.jpeg_quality + 5
            )

    def reset_stats(self):
        """Reset performance statistics"""
        self.frames_sent = 0
        self.bytes_sent = 0
        self.start_time = time.time()
        self.last_frame_time = time.time()


class StreamingCallback:
    """
    Callback for streaming frames during training
    Compatible with Stable-Baselines3
    """

    def __init__(
        self,
        renderer,
        streamer: FrameStreamer,
        stream_frequency: int = 1,
        websocket_handler=None
    ):
        """
        Args:
            renderer: HDMuJoCoRenderer instance
            streamer: FrameStreamer instance
            stream_frequency: Stream every N steps (1 = every step)
            websocket_handler: Optional WebSocket handler to send frames to
        """
        self.renderer = renderer
        self.streamer = streamer
        self.stream_frequency = stream_frequency
        self.websocket_handler = websocket_handler
        self.step_count = 0

    def __call__(self, locals_dict: Dict, globals_dict: Dict) -> bool:
        """Called by Stable-Baselines3 during training"""
        self.step_count += 1

        if self.step_count % self.stream_frequency == 0:
            # Render current state
            frames = self.renderer.render_frame()

            # Encode for streaming
            encoded = self.streamer.encode_multi_camera({
                'external': frames['external'],
                'pov': frames['pov']
            }, metadata={
                'step': self.step_count,
                'frame_time': frames.get('frame_time', 0)
            })

            # Send via WebSocket if handler provided
            if self.websocket_handler:
                asyncio.create_task(
                    self.websocket_handler.broadcast(encoded)
                )

        return True  # Continue training


def create_streaming_pipeline(
    renderer,
    target_fps: int = 30,
    jpeg_quality: int = 85
) -> Tuple[FrameStreamer, StreamingCallback]:
    """
    Create complete streaming pipeline

    Args:
        renderer: HDMuJoCoRenderer instance
        target_fps: Target streaming FPS
        jpeg_quality: JPEG quality

    Returns:
        Tuple of (FrameStreamer, StreamingCallback)
    """
    streamer = FrameStreamer(
        target_fps=target_fps,
        jpeg_quality=jpeg_quality
    )

    callback = StreamingCallback(
        renderer=renderer,
        streamer=streamer
    )

    return streamer, callback
