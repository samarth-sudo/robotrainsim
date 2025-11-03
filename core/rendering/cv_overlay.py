"""
Computer Vision Overlay System
Adds object detection bounding boxes and labels to robot POV camera
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional


class CVOverlay:
    """
    Add computer vision visualizations to camera frames

    Supports:
    - Color-based object detection
    - Bounding box drawing
    - Label overlays
    - Confidence scores
    - Distance estimation
    """

    def __init__(self, detection_type: str = "color_based"):
        """
        Args:
            detection_type: Type of detection ("color_based" or "yolo")
        """
        self.detection_type = detection_type
        self.color_ranges = self._initialize_color_ranges()

        # Visual settings
        self.bbox_thickness = 2
        self.text_font = cv2.FONT_HERSHEY_SIMPLEX
        self.text_scale = 0.6
        self.text_thickness = 2

    def _initialize_color_ranges(self) -> Dict[str, Tuple]:
        """Initialize HSV color ranges for detection"""
        return {
            'red': ((0, 100, 100), (10, 255, 255)),
            'blue': ((100, 100, 100), (130, 255, 255)),
            'green': ((40, 50, 50), (80, 255, 255)),
            'yellow': ((20, 100, 100), (30, 255, 255)),
        }

    def detect_objects(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect objects in frame

        Args:
            frame: RGB image array (H, W, 3)

        Returns:
            List of detection dictionaries with keys:
            - class: object class name
            - bbox: (x, y, w, h) bounding box
            - confidence: detection confidence
            - center: (cx, cy) center point
        """
        if self.detection_type == "color_based":
            return self._detect_by_color(frame)
        elif self.detection_type == "yolo":
            return self._detect_with_yolo(frame)
        else:
            return []

    def _detect_by_color(self, frame: np.ndarray) -> List[Dict]:
        """Fast color-based detection"""
        detections = []

        # Convert to HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)

        for color_name, (lower, upper) in self.color_ranges.items():
            # Create mask
            mask = cv2.inRange(hsv, lower, upper)

            # Morphological operations to remove noise
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

            # Find contours
            contours, _ = cv2.findContours(
                mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )

            for contour in contours:
                area = cv2.contourArea(contour)

                # Filter small detections (noise)
                if area < 100:  # Minimum area threshold
                    continue

                x, y, w, h = cv2.boundingRect(contour)

                # Calculate center
                cx = x + w // 2
                cy = y + h // 2

                # Estimate confidence based on area and shape
                confidence = min(area / 1000.0, 1.0)

                detections.append({
                    'class': f'{color_name}_object',
                    'bbox': (x, y, w, h),
                    'confidence': confidence,
                    'center': (cx, cy),
                    'area': area
                })

        return detections

    def _detect_with_yolo(self, frame: np.ndarray) -> List[Dict]:
        """YOLO-based detection (requires ultralytics)"""
        try:
            from ultralytics import YOLO

            if not hasattr(self, 'yolo_model'):
                # Load model (cached)
                self.yolo_model = YOLO('yolov8n.pt')  # Nano model for speed

            # Run inference
            results = self.yolo_model(frame, verbose=False)

            detections = []
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    # Extract box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    x, y, w, h = int(x1), int(y1), int(x2-x1), int(y2-y1)

                    # Class and confidence
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])

                    detections.append({
                        'class': r.names[cls],
                        'bbox': (x, y, w, h),
                        'confidence': conf,
                        'center': (x + w//2, y + h//2),
                        'area': w * h
                    })

            return detections

        except ImportError:
            print("⚠️  YOLO not available, falling back to color detection")
            return self._detect_by_color(frame)

    def draw_detections(
        self,
        frame: np.ndarray,
        detections: List[Dict],
        show_confidence: bool = True,
        show_center: bool = True
    ) -> np.ndarray:
        """
        Draw detection overlays on frame

        Args:
            frame: RGB image array
            detections: List of detection dictionaries
            show_confidence: Whether to show confidence scores
            show_center: Whether to show center points

        Returns:
            Frame with overlays drawn
        """
        overlay = frame.copy()

        for det in detections:
            x, y, w, h = det['bbox']
            class_name = det['class']
            confidence = det['confidence']
            cx, cy = det['center']

            # Choose color based on class
            color = self._get_color_for_class(class_name)

            # Draw bounding box
            cv2.rectangle(
                overlay,
                (x, y),
                (x + w, y + h),
                color,
                self.bbox_thickness
            )

            # Draw label
            label = class_name
            if show_confidence:
                label += f" {confidence:.2f}"

            # Label background
            (label_w, label_h), _ = cv2.getTextSize(
                label, self.text_font, self.text_scale, self.text_thickness
            )

            cv2.rectangle(
                overlay,
                (x, y - label_h - 10),
                (x + label_w, y),
                color,
                -1  # Filled
            )

            # Label text
            cv2.putText(
                overlay,
                label,
                (x, y - 5),
                self.text_font,
                self.text_scale,
                (255, 255, 255),  # White text
                self.text_thickness
            )

            # Draw center point
            if show_center:
                cv2.circle(overlay, (cx, cy), 5, color, -1)
                cv2.circle(overlay, (cx, cy), 7, (255, 255, 255), 1)

        return overlay

    def _get_color_for_class(self, class_name: str) -> Tuple[int, int, int]:
        """Get BGR color for object class"""
        color_map = {
            'red': (0, 0, 255),
            'blue': (255, 0, 0),
            'green': (0, 255, 0),
            'yellow': (0, 255, 255),
        }

        for color_key in color_map:
            if color_key in class_name.lower():
                return color_map[color_key]

        # Default color (cyan)
        return (255, 255, 0)

    def add_grid_overlay(self, frame: np.ndarray, grid_size: int = 50) -> np.ndarray:
        """Add reference grid to frame"""
        h, w = frame.shape[:2]
        overlay = frame.copy()

        # Draw vertical lines
        for x in range(0, w, grid_size):
            cv2.line(overlay, (x, 0), (x, h), (128, 128, 128), 1)

        # Draw horizontal lines
        for y in range(0, h, grid_size):
            cv2.line(overlay, (0, y), (w, y), (128, 128, 128), 1)

        # Add alpha blending
        alpha = 0.3
        result = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        return result

    def add_crosshair(self, frame: np.ndarray) -> np.ndarray:
        """Add crosshair to center of frame"""
        h, w = frame.shape[:2]
        cx, cy = w // 2, h // 2
        size = 20

        overlay = frame.copy()

        # Draw crosshair
        cv2.line(overlay, (cx - size, cy), (cx + size, cy), (0, 255, 0), 2)
        cv2.line(overlay, (cx, cy - size), (cx, cy + size), (0, 255, 0), 2)
        cv2.circle(overlay, (cx, cy), size // 2, (0, 255, 0), 2)

        return overlay

    def process_frame(
        self,
        frame: np.ndarray,
        add_grid: bool = False,
        add_crosshair: bool = True
    ) -> Tuple[np.ndarray, List[Dict]]:
        """
        Full pipeline: detect + draw overlays

        Args:
            frame: Input RGB frame
            add_grid: Add reference grid
            add_crosshair: Add center crosshair

        Returns:
            Tuple of (processed_frame, detections)
        """
        # Detect objects
        detections = self.detect_objects(frame)

        # Draw detections
        result = self.draw_detections(frame, detections)

        # Add optional overlays
        if add_grid:
            result = self.add_grid_overlay(result)

        if add_crosshair:
            result = self.add_crosshair(result)

        return result, detections
