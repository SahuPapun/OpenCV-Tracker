"""
Tracking Engine — Headless object tracker for binary videos.

Provides contour-based detection + Lucas-Kanade optical flow tracking
with center-relative coordinate output (frame center = 0,0).
No OpenCV GUI calls — designed to be driven by a PyQt5 UI.
"""

import cv2
import numpy as np
import math
import time
import csv
import os


class TrackingResult:
    """Data class holding one frame's tracking output."""

    __slots__ = [
        "frame_index", "timestamp", "contour", "bbox",
        "tracked_point_px", "center_coords", "speed",
        "direction", "total_distance", "area",
        "bbox_width", "bbox_height", "aspect_ratio",
        "tracking_status",
    ]

    def __init__(self):
        self.frame_index = 0
        self.timestamp = 0.0
        self.contour = None
        self.bbox = None
        self.tracked_point_px = None
        self.center_coords = None
        self.speed = 0.0
        self.direction = 0.0
        self.total_distance = 0.0
        self.area = 0.0
        self.bbox_width = 0
        self.bbox_height = 0
        self.aspect_ratio = 0.0
        self.tracking_status = "OFF"


class TrackingEngine:
    """
    Headless object tracking engine.

    Usage:
        engine = TrackingEngine()
        engine.load_video("video.mp4")
        frame = engine.get_frame(0)
        engine.select_point(x, y)
        result = engine.process_frame(frame)
    """

    def __init__(self):
        # Video state
        self.cap = None
        self.video_path = None
        self.frame_width = 0
        self.frame_height = 0
        self.fps = 30.0
        self.total_frames = 0

        # Tracking state
        self.tracking_enabled = False
        self.selected_point = None
        self.trajectory = []
        self.prev_gray = None
        self.frame_count = 0
        self.tracking_data = []

        # Motion stats
        self.prev_position = None
        self.total_distance = 0.0

        # Velocity prediction for recovery
        self._velocity = np.array([0.0, 0.0], dtype=np.float64)

        # Optical flow parameters
        self.lk_params = dict(
            winSize=(21, 21),
            maxLevel=3,
            criteria=(
                cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT,
                30, 0.01
            ),
        )

        # Detection threshold (adjustable)
        self.threshold = 127

        # Timing
        self.start_time = None

    # ------------------------------------------------------------------
    # Video I/O
    # ------------------------------------------------------------------

    def load_video(self, path: str) -> bool:
        """Load a video file. Returns True on success."""
        if self.cap is not None:
            self.cap.release()

        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            self.cap = None
            return False

        self.video_path = path
        self.frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))

        self.reset()
        return True

    def get_frame(self, index: int):
        """Read a specific frame by index. Returns the BGR frame or None."""
        if self.cap is None:
            return None

        self.cap.set(cv2.CAP_PROP_POS_FRAMES, index)
        ret, frame = self.cap.read()
        return frame if ret else None

    def release(self):
        """Release video resources."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    # ------------------------------------------------------------------
    # Tracking control
    # ------------------------------------------------------------------

    def select_point(self, px_x: int, px_y: int):
        """Start tracking from the given pixel coordinate."""
        self.selected_point = (int(px_x), int(px_y))
        self.tracking_enabled = True
        self.trajectory = [self.selected_point]
        self.prev_position = self.selected_point
        self.total_distance = 0.0
        self._velocity = np.array([0.0, 0.0], dtype=np.float64)

    def reset(self):
        """Reset all tracking state."""
        self.tracking_enabled = False
        self.selected_point = None
        self.trajectory = []
        self.prev_gray = None
        self.frame_count = 0
        self.tracking_data = []
        self.prev_position = None
        self.total_distance = 0.0
        self._velocity = np.array([0.0, 0.0], dtype=np.float64)
        self.start_time = None

    def set_threshold(self, value: int):
        """Set the binary threshold for contour detection (0–255)."""
        self.threshold = max(0, min(255, value))

    # ------------------------------------------------------------------
    # Core processing
    # ------------------------------------------------------------------

    def process_frame(self, frame) -> TrackingResult:
        """
        Process a single frame and return tracking results.
        Does NOT modify the frame — overlays are drawn by the UI.
        """
        if self.start_time is None:
            self.start_time = time.time()

        self.frame_count += 1
        result = TrackingResult()
        result.frame_index = self.frame_count
        result.timestamp = time.time() - self.start_time

        # Convert to grayscale
        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame.copy()

        # Detect contour
        contour, bbox = self._detect_contour(frame)
        result.contour = contour
        result.bbox = bbox

        # Shape stats
        if contour is not None and bbox is not None:
            result.area = cv2.contourArea(contour)
            x, y, w, h = bbox
            result.bbox_width = w
            result.bbox_height = h
            result.aspect_ratio = w / h if h > 0 else 0.0

        # Track point
        if self.tracking_enabled and self.selected_point is not None:
            tracked = self._track_point(gray, contour)

            if tracked is not None:
                self.selected_point = tracked
                self.trajectory.append(tracked)

                # Update velocity for prediction
                if self.prev_position is not None:
                    dx = tracked[0] - self.prev_position[0]
                    dy = tracked[1] - self.prev_position[1]
                    self._velocity = 0.7 * self._velocity + 0.3 * np.array(
                        [dx, dy], dtype=np.float64
                    )

                # Motion stats
                speed, direction, total_dist = self._calc_motion(tracked)
                result.speed = speed
                result.direction = direction
                result.total_distance = total_dist
                result.tracking_status = "ON"
            else:
                result.tracking_status = "LOST"

            result.tracked_point_px = self.selected_point

            # Center-relative coordinates
            if self.selected_point is not None:
                cx = self.selected_point[0] - (self.frame_width / 2.0)
                cy = (self.frame_height / 2.0) - self.selected_point[1]
                result.center_coords = (round(cx, 1), round(cy, 1))

        self.prev_gray = gray.copy()

        # Store for export
        self.tracking_data.append(result)

        return result

    # ------------------------------------------------------------------
    # Detection
    # ------------------------------------------------------------------

    def _detect_contour(self, frame):
        """Detect the largest contour in the frame."""
        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame

        _, binary = cv2.threshold(
            gray, self.threshold, 255, cv2.THRESH_BINARY
        )
        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        if not contours:
            return None, None

        largest = max(contours, key=cv2.contourArea)

        # Filter out noise — minimum area
        if cv2.contourArea(largest) < 100:
            return None, None

        bbox = cv2.boundingRect(largest)
        return largest, bbox

    # ------------------------------------------------------------------
    # Point tracking
    # ------------------------------------------------------------------

    def _track_point(self, curr_gray, contour):
        """Track the selected point using optical flow + contour correction."""
        if self.selected_point is None:
            return None

        # Check if point is very near the edge
        margin = 10
        x, y = self.selected_point
        near_edge = (x <= margin or x >= self.frame_width - margin or 
                     y <= margin or y >= self.frame_height - margin)

        tracked = None

        # Step 1: Optical flow
        if self.prev_gray is not None:
            tracked = self._optical_flow_track(
                self.prev_gray, curr_gray, self.selected_point
            )
            
            if tracked == "OUT_OF_BOUNDS":
                return None

        # If optical flow failed and we were near the edge, it probably exited.
        if tracked is None and near_edge:
            return None

        # Step 2: Validate against contour
        if tracked is not None and contour is not None:
            if not self._point_in_contour(tracked, contour):
                # Optical flow drifted outside — snap to nearest contour point
                tracked = self._nearest_contour_point(tracked, contour)

        # Step 3: Recovery if optical flow failed
        if tracked is None and contour is not None:
            tracked = self._recover_point(contour)

        # Step 4: Velocity-based prediction as last resort
        if tracked is None and self.prev_position is not None:
            speed = np.linalg.norm(self._velocity)
            if speed > 0.5:
                predicted = (
                    int(self.prev_position[0] + self._velocity[0]),
                    int(self.prev_position[1] + self._velocity[1]),
                )
                # Bounds check for prediction
                if not (0 <= predicted[0] < self.frame_width and 0 <= predicted[1] < self.frame_height):
                    return None
                    
                # Only use prediction if it's inside contour
                if contour is not None and self._point_in_contour(
                    predicted, contour
                ):
                    tracked = predicted

        # Safety check: prevent huge jumps to completely different objects
        if tracked is not None and self.selected_point is not None:
            dist = math.hypot(tracked[0] - self.selected_point[0], tracked[1] - self.selected_point[1])
            max_jump = max(50.0, np.linalg.norm(self._velocity) * 4)
            if dist > max_jump:
                return None

        return tracked

    def _optical_flow_track(self, prev_gray, curr_gray, point):
        """Track a point using Lucas-Kanade optical flow."""
        p0 = np.array([point], dtype=np.float32).reshape(-1, 1, 2)
        p1, status, error = cv2.calcOpticalFlowPyrLK(
            prev_gray, curr_gray, p0, None, **self.lk_params
        )

        if status is not None and status[0] == 1:
            new_x = int(round(p1[0][0][0]))
            new_y = int(round(p1[0][0][1]))
            # Bounds check
            if 0 <= new_x < self.frame_width and 0 <= new_y < self.frame_height:
                return (new_x, new_y)
            else:
                return "OUT_OF_BOUNDS"

        return None

    def _recover_point(self, contour):
        """Recover tracking point when optical flow fails."""
        if contour is None:
            return None

        # Try 1: Check if last known point is still inside
        if self.selected_point is not None:
            if self._point_in_contour(self.selected_point, contour):
                return self.selected_point

        # Try 2: Use contour centroid
        center = np.mean(contour.reshape(-1, 2), axis=0)
        center_pt = (int(center[0]), int(center[1]))
        if self._point_in_contour(center_pt, contour):
            return center_pt

        # Try 3: Nearest point on contour to last known position
        if self.selected_point is not None:
            return self._nearest_contour_point(self.selected_point, contour)

        return center_pt

    def _point_in_contour(self, point, contour):
        """Check if a point is inside a contour."""
        pt = (int(point[0]), int(point[1]))
        return cv2.pointPolygonTest(contour, pt, False) >= 0

    def _nearest_contour_point(self, point, contour):
        """Find the nearest point on a contour to the given point."""
        pts = contour.reshape(-1, 2).astype(np.float64)
        target = np.array(point, dtype=np.float64)
        dists = np.sqrt(np.sum((pts - target) ** 2, axis=1))
        idx = np.argmin(dists)
        return (int(pts[idx][0]), int(pts[idx][1]))

    # ------------------------------------------------------------------
    # Motion statistics
    # ------------------------------------------------------------------

    def _calc_motion(self, current_point):
        """Calculate speed, direction, and cumulative distance."""
        if self.prev_position is None:
            self.prev_position = current_point
            return 0.0, 0.0, 0.0

        dx = current_point[0] - self.prev_position[0]
        dy = current_point[1] - self.prev_position[1]
        distance = math.sqrt(dx ** 2 + dy ** 2)
        self.total_distance += distance

        speed = distance
        direction = math.degrees(math.atan2(-dy, dx))  # -dy for math Y-up

        self.prev_position = current_point
        return speed, direction, self.total_distance

    # ------------------------------------------------------------------
    # Data export
    # ------------------------------------------------------------------

    def export_csv(self, path: str):
        """Export all tracking data to a CSV file."""
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Frame", "Timestamp", "Pixel_X", "Pixel_Y",
                "Center_X", "Center_Y", "Area",
                "BBox_Width", "BBox_Height", "Aspect_Ratio",
                "Speed", "Direction", "Total_Distance", "Status",
            ])

            for r in self.tracking_data:
                px_x = r.tracked_point_px[0] if r.tracked_point_px else ""
                px_y = r.tracked_point_px[1] if r.tracked_point_px else ""
                cx = r.center_coords[0] if r.center_coords else ""
                cy = r.center_coords[1] if r.center_coords else ""

                writer.writerow([
                    r.frame_index,
                    f"{r.timestamp:.3f}",
                    px_x, px_y, cx, cy,
                    f"{r.area:.0f}",
                    r.bbox_width, r.bbox_height,
                    f"{r.aspect_ratio:.3f}",
                    f"{r.speed:.3f}",
                    f"{r.direction:.1f}",
                    f"{r.total_distance:.1f}",
                    r.tracking_status,
                ])

    def get_trajectory(self):
        """Return the full trajectory as a list of (x, y) tuples."""
        return list(self.trajectory)
