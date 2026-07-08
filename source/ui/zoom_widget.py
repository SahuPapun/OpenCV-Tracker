"""
Zoom widget — shows a magnified region around the tracked point.
"""

import cv2
import numpy as np
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt


class ZoomWidget(QWidget):
    """Magnified view centered on the tracked point."""

    ZOOM_DISPLAY_SIZE = 200
    ZOOM_FACTOR = 3.0

    def __init__(self, parent=None):
        super().__init__(parent)

        self._label = QLabel()
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setFixedSize(self.ZOOM_DISPLAY_SIZE, self.ZOOM_DISPLAY_SIZE)
        self._label.setObjectName("zoomFrame")
        self._label.setStyleSheet(
            "background-color: #0a0a14; border: 2px solid #1a1a2e; "
            "border-radius: 10px;"
        )

        title = QLabel("🔍 Zoom View")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "color: #8888aa; font-size: 12px; font-weight: 600; "
            "background: transparent; padding: 4px;"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)
        layout.addWidget(title)
        layout.addWidget(self._label, alignment=Qt.AlignCenter)

        self._show_empty()

    def update_zoom(self, frame, center_point):
        """
        Update the zoom view with a region around center_point.

        Args:
            frame: The raw BGR frame (with or without overlays).
            center_point: (x, y) pixel coords of the tracked point.
        """
        if frame is None or center_point is None:
            self._show_empty()
            return

        x, y = int(center_point[0]), int(center_point[1])
        h, w = frame.shape[:2]

        # Region size in the original frame
        region_size = int(self.ZOOM_DISPLAY_SIZE / self.ZOOM_FACTOR)
        half = region_size // 2

        x1 = max(0, x - half)
        y1 = max(0, y - half)
        x2 = min(w, x + half)
        y2 = min(h, y + half)

        region = frame[y1:y2, x1:x2]
        if region.size == 0:
            self._show_empty()
            return

        zoomed = cv2.resize(
            region,
            (self.ZOOM_DISPLAY_SIZE, self.ZOOM_DISPLAY_SIZE),
            interpolation=cv2.INTER_NEAREST
        )

        # Draw crosshair at center of zoomed view
        zc = self.ZOOM_DISPLAY_SIZE // 2
        cv2.line(zoomed, (zc - 10, zc), (zc + 10, zc), (0, 0, 255), 1)
        cv2.line(zoomed, (zc, zc - 10), (zc, zc + 10), (0, 0, 255), 1)

        # Convert to QPixmap (handle both BGR and grayscale)
        if len(zoomed.shape) == 2:
            zoomed = cv2.cvtColor(zoomed, cv2.COLOR_GRAY2BGR)
        rgb = cv2.cvtColor(zoomed, cv2.COLOR_BGR2RGB)
        qimg = QImage(
            rgb.data, rgb.shape[1], rgb.shape[0],
            3 * rgb.shape[1], QImage.Format_RGB888
        ).copy()  # .copy() prevents GC crash
        self._label.setPixmap(QPixmap.fromImage(qimg))

    def _show_empty(self):
        """Show a black placeholder."""
        black = np.zeros(
            (self.ZOOM_DISPLAY_SIZE, self.ZOOM_DISPLAY_SIZE, 3),
            dtype=np.uint8
        )
        qimg = QImage(
            black.data, self.ZOOM_DISPLAY_SIZE, self.ZOOM_DISPLAY_SIZE,
            3 * self.ZOOM_DISPLAY_SIZE, QImage.Format_RGB888
        ).copy()  # .copy() prevents GC crash
        self._label.setPixmap(QPixmap.fromImage(qimg))

    def clear(self):
        """Reset to empty view."""
        self._show_empty()
