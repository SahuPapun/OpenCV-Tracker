"""
Video display widget with click-to-track and overlay rendering.

Renders OpenCV frames as QPixmap with:
  - Blue bounding box (full body)
  - Yellow small box (tracked point precision)
  - Red crosshair (main tracking point)
  - Red trajectory line
  - Grey origin crosshair (frame center = 0,0)
"""

import cv2
import numpy as np
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QSizePolicy
from PyQt5.QtGui import QImage, QPixmap, QPainter
from PyQt5.QtCore import Qt, pyqtSignal, QPoint


class VideoWidget(QWidget):
    """Widget that displays video frames and handles click-to-track."""

    # Emitted when user clicks on the video — sends (pixel_x, pixel_y)
    # in original frame coordinates.
    point_selected = pyqtSignal(int, int)

    # Colors (BGR for OpenCV drawing)
    COLOR_BLUE_BOX = (255, 180, 0)       # Blue — full body bbox
    COLOR_YELLOW_BOX = (0, 215, 255)     # Yellow — point precision box
    COLOR_RED_CROSS = (0, 0, 255)        # Red — main tracking crosshair
    COLOR_TRAJECTORY = (0, 0, 255)       # Red — trajectory line
    COLOR_ORIGIN = (60, 60, 60)          # Dark grey — origin cross
    COLOR_CONTOUR = (0, 200, 0)          # Green — contour outline

    YELLOW_BOX_SIZE = 30    # px, side length of yellow box
    CROSS_ARM_LENGTH = 14   # px, arm length of red crosshair

    def __init__(self, parent=None):
        super().__init__(parent)

        self._display_label = QLabel()
        self._display_label.setAlignment(Qt.AlignCenter)
        self._display_label.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding
        )
        self._display_label.setMinimumSize(320, 240)
        self._display_label.setObjectName("videoFrame")
        self._display_label.setStyleSheet(
            "background-color: #000000; border: 2px solid #1a1a2e; "
            "border-radius: 12px;"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._display_label)

        # Current display state
        self._current_pixmap = None
        self._frame_width = 0
        self._frame_height = 0

        # Placeholder text
        self._display_label.setText(
            "\n\n\n🎬  Load a video to begin\n\n"
            "Click on the object to start tracking"
        )
        self._display_label.setStyleSheet(
            self._display_label.styleSheet()
            + " color: #555577; font-size: 16px; font-weight: 600;"
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def display_frame(self, frame, result=None, trajectory=None):
        """
        Render a frame with tracking overlays.

        Args:
            frame: BGR numpy array (the raw video frame).
            result: TrackingResult from the engine (or None).
            trajectory: List of (x, y) pixel tuples for the trajectory.
        """
        if frame is None:
            return

        display = frame.copy()
        h, w = display.shape[:2]
        self._frame_width = w
        self._frame_height = h

        # 1. Draw origin crosshair (frame center)
        cx, cy = w // 2, h // 2
        cv2.line(display, (0, cy), (w, cy), self.COLOR_ORIGIN, 1)
        cv2.line(display, (cx, 0), (cx, h), self.COLOR_ORIGIN, 1)

        if result is not None:
            # 2. Draw contour outline (green, thin)
            if result.contour is not None:
                cv2.drawContours(
                    display, [result.contour], -1,
                    self.COLOR_CONTOUR, 1
                )

            # 3. Blue bounding box — full body
            if result.bbox is not None:
                bx, by, bw, bh = result.bbox
                cv2.rectangle(
                    display,
                    (bx, by), (bx + bw, by + bh),
                    self.COLOR_BLUE_BOX, 2
                )

            # 4. Trajectory line
            if trajectory and len(trajectory) > 1:
                pts = np.array(trajectory, np.int32).reshape(-1, 1, 2)
                cv2.polylines(
                    display, [pts], False,
                    self.COLOR_TRAJECTORY, 2, cv2.LINE_AA
                )

            # 5. Yellow precision box + Red crosshair at tracked point
            if result.tracked_point_px is not None:
                px, py = result.tracked_point_px

                # Yellow box
                half = self.YELLOW_BOX_SIZE // 2
                cv2.rectangle(
                    display,
                    (px - half, py - half), (px + half, py + half),
                    self.COLOR_YELLOW_BOX, 2
                )

                # Red cross (✕ shape)
                arm = self.CROSS_ARM_LENGTH
                cv2.line(
                    display,
                    (px - arm, py - arm), (px + arm, py + arm),
                    self.COLOR_RED_CROSS, 2, cv2.LINE_AA
                )
                cv2.line(
                    display,
                    (px - arm, py + arm), (px + arm, py - arm),
                    self.COLOR_RED_CROSS, 2, cv2.LINE_AA
                )

        # Ensure frame is 3-channel BGR before color conversion
        if len(display.shape) == 2:
            display = cv2.cvtColor(display, cv2.COLOR_GRAY2BGR)

        # Convert BGR → RGB → QImage → QPixmap
        rgb = cv2.cvtColor(display, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * w
        qimg = QImage(
            rgb.data, w, h, bytes_per_line,
            QImage.Format_RGB888
        ).copy()  # .copy() ensures Qt owns the pixel data (prevents GC crash)

        pixmap = QPixmap.fromImage(qimg)
        self._current_pixmap = pixmap

        # Scale to fit the label while keeping aspect ratio
        scaled = pixmap.scaled(
            self._display_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self._display_label.setPixmap(scaled)

    def clear(self):
        """Clear the display."""
        self._display_label.clear()
        self._display_label.setText(
            "\n\n\n🎬  Load a video to begin"
        )
        self._current_pixmap = None

    # ------------------------------------------------------------------
    # Mouse click → frame coordinates
    # ------------------------------------------------------------------

    def mousePressEvent(self, event):
        """Convert widget click to original frame pixel coordinates."""
        if (
            self._current_pixmap is None
            or self._frame_width == 0
            or self._frame_height == 0
        ):
            return

        if event.button() != Qt.LeftButton:
            return

        # Get the label's pixmap rect within the label
        label_size = self._display_label.size()
        pixmap = self._display_label.pixmap()
        if pixmap is None:
            return

        pm_w = pixmap.width()
        pm_h = pixmap.height()

        # Calculate offset (centered in label)
        label_pos = self._display_label.mapFrom(self, event.pos())
        offset_x = (label_size.width() - pm_w) / 2.0
        offset_y = (label_size.height() - pm_h) / 2.0

        # Position within the scaled pixmap
        px = label_pos.x() - offset_x
        py = label_pos.y() - offset_y

        if px < 0 or py < 0 or px >= pm_w or py >= pm_h:
            return  # Outside the pixmap

        # Scale back to original frame coordinates
        scale_x = self._frame_width / pm_w
        scale_y = self._frame_height / pm_h

        frame_x = int(px * scale_x)
        frame_y = int(py * scale_y)

        # Clamp
        frame_x = max(0, min(self._frame_width - 1, frame_x))
        frame_y = max(0, min(self._frame_height - 1, frame_y))

        self.point_selected.emit(frame_x, frame_y)

    def resizeEvent(self, event):
        """Re-scale pixmap on resize."""
        super().resizeEvent(event)
        if self._current_pixmap is not None:
            scaled = self._current_pixmap.scaled(
                self._display_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self._display_label.setPixmap(scaled)
