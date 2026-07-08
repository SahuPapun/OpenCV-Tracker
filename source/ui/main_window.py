"""
Main window — top-level layout that wires together all components.
"""

import os
import cv2
import numpy as np

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QFrame, QLabel, QFileDialog, QApplication
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

from ui.video_widget import VideoWidget
from ui.controls_panel import ControlsPanel
from ui.data_panel import DataPanel
from ui.zoom_widget import ZoomWidget
from ui.styles import DARK_THEME
from tracking_engine import TrackingEngine


class StatsCard(QFrame):
    """A small card showing live tracking statistics."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumWidth(260)
        self.setStyleSheet(
            "QFrame#card { background-color: #12121f; "
            "border: 1px solid #1a1a2e; border-radius: 12px; padding: 12px; }"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Use a safe fallback font family for all text to prevent metric issues
        BASE_FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
        MONO_FONT = "'Consolas', 'Courier New', monospace"

        title = QLabel("Live Stats")
        title.setMinimumHeight(24)
        title.setStyleSheet(
            f"font-family: {BASE_FONT}; font-size: 14px; font-weight: 700; "
            "color: #ffffff; background: transparent; min-height: 24px;"
        )
        layout.addWidget(title)

        # Coordinate display — X and Y on separate lines
        self.lbl_coord_title = QLabel("Position (center = 0, 0)")
        self.lbl_coord_title.setMinimumHeight(20)
        self.lbl_coord_title.setStyleSheet(
            f"font-family: {BASE_FONT}; color: #666680; font-size: 11px; "
            "background: transparent; min-height: 20px;"
        )
        layout.addWidget(self.lbl_coord_title)

        self.lbl_coord_x = QLabel("X:  --")
        self.lbl_coord_x.setMinimumHeight(22)
        self.lbl_coord_x.setStyleSheet(
            f"font-family: {MONO_FONT}; font-size: 15px; font-weight: 700; "
            "color: #ef5350; background: transparent; min-height: 22px;"
        )
        layout.addWidget(self.lbl_coord_x)

        self.lbl_coord_y = QLabel("Y:  --")
        self.lbl_coord_y.setMinimumHeight(22)
        self.lbl_coord_y.setStyleSheet(
            f"font-family: {MONO_FONT}; font-size: 15px; font-weight: 700; "
            "color: #ef5350; background: transparent; min-height: 22px;"
        )
        layout.addWidget(self.lbl_coord_y)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background-color: #2a2a4a; max-height: 1px; margin: 4px 0;")
        layout.addWidget(sep)

        # Stats grid
        self._stat_labels = {}
        stats_info = [
            ("frame", "Frame", "--"),
            ("speed", "Speed", "-- px/f"),
            ("direction", "Direction", "--"),
            ("distance", "Distance", "-- px"),
            ("area", "Area", "--"),
            ("bbox", "BBox", "--"),
            ("aspect", "Ratio", "--"),
            ("status", "Status", "OFF"),
        ]

        for key, label_text, default_val in stats_info:
            row = QHBoxLayout()
            row.setSpacing(6)
            
            lbl = QLabel(label_text)
            lbl.setMinimumHeight(22)
            lbl.setStyleSheet(
                f"font-family: {BASE_FONT}; color: #666680; font-size: 12px; "
                "font-weight: 500; background: transparent; min-height: 22px;"
            )
            lbl.setMinimumWidth(65)
            
            val = QLabel(default_val)
            val.setMinimumHeight(22)
            val.setStyleSheet(
                f"font-family: {BASE_FONT}; color: #4fc3f7; font-size: 13px; "
                "font-weight: 700; background: transparent; min-height: 22px;"
            )
            val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            val.setWordWrap(False)  # Disabling word wrap as it can mess with heights
            
            row.addWidget(lbl)
            row.addStretch()
            row.addWidget(val)
            layout.addLayout(row)
            self._stat_labels[key] = val

        layout.addStretch()

    def update_stats(self, result, total_frames):
        """Update all stat labels from a TrackingResult."""
        if result.center_coords is not None:
            self.lbl_coord_x.setText(
                f"X:  {result.center_coords[0]:+.1f}"
            )
            self.lbl_coord_y.setText(
                f"Y:  {result.center_coords[1]:+.1f}"
            )
        else:
            self.lbl_coord_x.setText("X:  --")
            self.lbl_coord_y.setText("Y:  --")

        self._stat_labels["frame"].setText(
            f"{result.frame_index}/{total_frames}"
        )
        self._stat_labels["speed"].setText(f"{result.speed:.1f} px/f")
        self._stat_labels["direction"].setText(f"{result.direction:.1f}")
        self._stat_labels["distance"].setText(
            f"{result.total_distance:.0f} px"
        )
        self._stat_labels["area"].setText(f"{result.area:.0f}")
        self._stat_labels["bbox"].setText(
            f"{result.bbox_width} x {result.bbox_height}"
        )
        self._stat_labels["aspect"].setText(f"{result.aspect_ratio:.2f}")

        status = result.tracking_status
        BASE_FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
        if status == "ON":
            self._stat_labels["status"].setText("TRACKING")
            self._stat_labels["status"].setStyleSheet(
                f"font-family: {BASE_FONT}; color: #66bb6a; font-size: 13px; "
                "font-weight: 700; background: transparent; min-height: 22px;"
            )
        elif status == "LOST":
            self._stat_labels["status"].setText("LOST")
            self._stat_labels["status"].setStyleSheet(
                f"font-family: {BASE_FONT}; color: #ef5350; font-size: 13px; "
                "font-weight: 700; background: transparent; min-height: 22px;"
            )
        else:
            self._stat_labels["status"].setText("OFF")
            self._stat_labels["status"].setStyleSheet(
                f"font-family: {BASE_FONT}; color: #555555; font-size: 13px; "
                "font-weight: 700; background: transparent; min-height: 22px;"
            )

    def reset(self):
        self.lbl_coord_x.setText("X:  --")
        self.lbl_coord_y.setText("Y:  --")
        BASE_FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
        for key, lbl in self._stat_labels.items():
            if key == "status":
                lbl.setText("OFF")
                lbl.setStyleSheet(
                    f"font-family: {BASE_FONT}; color: #555555; font-size: 13px; "
                    "font-weight: 700; background: transparent; min-height: 22px;"
                )
            else:
                lbl.setText("--")


class MainWindow(QMainWindow):
    """Top-level application window."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle("OpenCV Tracker")
        self.setMinimumSize(1100, 700)
        self.resize(1400, 850)

        # Apply dark theme
        self.setStyleSheet(DARK_THEME)

        # Core engine
        self.engine = TrackingEngine()

        # Playback state
        self._current_frame_index = 0
        self._is_playing = False
        self._playback_speed = 1.0
        self._current_raw_frame = None

        # Playback timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timer_tick)

        self._build_ui()
        self._connect_signals()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(8, 8, 8, 8)
        root_layout.setSpacing(6)

        # --- Top area: Video + Right panel ---
        top_splitter = QSplitter(Qt.Horizontal)

        # Left: video
        self.video_widget = VideoWidget()
        top_splitter.addWidget(self.video_widget)

        # Right: zoom + stats
        right_panel = QWidget()
        right_panel.setMinimumWidth(270)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(4, 0, 4, 0)
        right_layout.setSpacing(8)

        self.zoom_widget = ZoomWidget()
        right_layout.addWidget(self.zoom_widget)

        self.stats_card = StatsCard()
        right_layout.addWidget(self.stats_card, 1)

        top_splitter.addWidget(right_panel)

        # Set initial sizes (pixels) — video gets ~75%, right panel ~25%
        top_splitter.setSizes([1050, 350])
        top_splitter.setStretchFactor(0, 3)
        top_splitter.setStretchFactor(1, 1)

        # --- Main vertical splitter: top area + data table ---
        main_splitter = QSplitter(Qt.Vertical)
        main_splitter.addWidget(top_splitter)

        self.data_panel = DataPanel()
        main_splitter.addWidget(self.data_panel)

        # 70% video, 30% table
        main_splitter.setStretchFactor(0, 7)
        main_splitter.setStretchFactor(1, 3)

        root_layout.addWidget(main_splitter, 1)

        # --- Bottom: controls bar ---
        self.controls = ControlsPanel()
        root_layout.addWidget(self.controls)

    # ------------------------------------------------------------------
    # Signal wiring
    # ------------------------------------------------------------------

    def _connect_signals(self):
        # Controls → actions
        self.controls.load_video_requested.connect(self._on_load_video)
        self.controls.play_pause_toggled.connect(self._on_play_pause)
        self.controls.stop_requested.connect(self._on_stop)
        self.controls.step_forward_requested.connect(self._on_step_forward)
        self.controls.step_backward_requested.connect(self._on_step_backward)
        self.controls.seek_requested.connect(self._on_seek)
        self.controls.speed_changed.connect(self._on_speed_changed)
        self.controls.threshold_changed.connect(self._on_threshold_changed)
        self.controls.reset_tracking_requested.connect(
            self._on_reset_tracking
        )

        # Video widget click → select tracking point
        self.video_widget.point_selected.connect(self._on_point_selected)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _on_load_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Video File", "",
            "Video Files (*.mp4 *.avi *.mkv *.mov *.wmv);;All Files (*)"
        )
        if not path:
            return

        success = self.engine.load_video(path)
        if not success:
            return

        self._current_frame_index = 0
        self._is_playing = False
        self.controls.set_playing(False)
        self.controls.set_frame_range(self.engine.total_frames)
        self.data_panel.clear()
        self.data_panel.set_engine(self.engine)
        self.stats_card.reset()

        # Show first frame
        self._show_frame(0)

        self.setWindowTitle(
            f"OpenCV Tracker — {os.path.basename(path)}"
        )

    def _on_play_pause(self):
        if self.engine.cap is None:
            return

        self._is_playing = not self._is_playing
        self.controls.set_playing(self._is_playing)

        if self._is_playing:
            interval = int(1000.0 / (self.engine.fps * self._playback_speed))
            self._timer.start(max(1, interval))
        else:
            self._timer.stop()

    def _on_stop(self):
        self._timer.stop()
        self._is_playing = False
        self.controls.set_playing(False)
        self._current_frame_index = 0
        self.engine.reset()
        self.data_panel.clear()
        self.stats_card.reset()
        self.zoom_widget.clear()
        self._show_frame(0)

    def _on_step_forward(self):
        if self.engine.cap is None:
            return
        self._timer.stop()
        self._is_playing = False
        self.controls.set_playing(False)
        if self._current_frame_index < self.engine.total_frames - 1:
            self._current_frame_index += 1
            self._process_and_display(self._current_frame_index)

    def _on_step_backward(self):
        if self.engine.cap is None:
            return
        self._timer.stop()
        self._is_playing = False
        self.controls.set_playing(False)
        if self._current_frame_index > 0:
            self._current_frame_index -= 1
            # For backward step, we just show the frame without processing
            # (tracking only works forward)
            self._show_frame(self._current_frame_index)

    def _on_seek(self, frame_index):
        if self.engine.cap is None:
            return
        was_playing = self._is_playing
        self._timer.stop()
        self._is_playing = False

        self._current_frame_index = frame_index
        # Reset tracking state for seek (tracking is sequential)
        self.engine.prev_gray = None
        self._show_frame(frame_index)

        if was_playing:
            self._is_playing = True
            self.controls.set_playing(True)
            interval = int(1000.0 / (self.engine.fps * self._playback_speed))
            self._timer.start(max(1, interval))

    def _on_speed_changed(self, speed):
        self._playback_speed = speed
        if self._is_playing:
            interval = int(1000.0 / (self.engine.fps * self._playback_speed))
            self._timer.start(max(1, interval))

    def _on_threshold_changed(self, value):
        self.engine.set_threshold(value)
        # Re-display current frame with new threshold
        if self._current_raw_frame is not None and not self._is_playing:
            # Undo the frame_count increment since this is a re-process
            self.engine.frame_count -= 1
            result = self.engine.process_frame(self._current_raw_frame)
            # Remove the duplicate tracking_data entry
            if self.engine.tracking_data:
                self.engine.tracking_data.pop()
            self.video_widget.display_frame(
                self._current_raw_frame, result,
                self.engine.get_trajectory()
            )

    def _on_reset_tracking(self):
        self.engine.tracking_enabled = False
        self.engine.selected_point = None
        self.engine.trajectory = []
        self.engine.prev_position = None
        self.engine.total_distance = 0.0
        self.engine.tracking_data = []
        self.data_panel.clear()
        self.stats_card.reset()
        self.zoom_widget.clear()

        # Re-display current frame without tracking overlays
        if self._current_raw_frame is not None:
            self._show_frame(self._current_frame_index)

    def _on_point_selected(self, x, y):
        """User clicked a point on the video to start tracking."""
        self.engine.select_point(x, y)
        self.data_panel.clear()
        self.stats_card.reset()

        # Re-process current frame to show the selection
        if self._current_raw_frame is not None:
            # Undo the frame_count increment since this is a re-process
            self.engine.frame_count -= 1
            result = self.engine.process_frame(self._current_raw_frame)
            self.video_widget.display_frame(
                self._current_raw_frame, result,
                self.engine.get_trajectory()
            )
            self.stats_card.update_stats(result, self.engine.total_frames)
            self.data_panel.add_row(result)
            self.zoom_widget.update_zoom(
                self._current_raw_frame, result.tracked_point_px
            )

    # ------------------------------------------------------------------
    # Playback
    # ------------------------------------------------------------------

    def _on_timer_tick(self):
        """Called by QTimer during playback."""
        if self._current_frame_index >= self.engine.total_frames - 1:
            self._timer.stop()
            self._is_playing = False
            self.controls.set_playing(False)
            return

        self._current_frame_index += 1
        self._process_and_display(self._current_frame_index)

    def _show_frame(self, index):
        """Display a frame without running tracking (for seek/stop)."""
        frame = self.engine.get_frame(index)
        if frame is None:
            return

        self._current_raw_frame = frame
        self.video_widget.display_frame(frame)
        self.controls.set_frame_position(index, self.engine.total_frames)

    def _process_and_display(self, index):
        """Read, process, and display a frame with full tracking."""
        frame = self.engine.get_frame(index)
        if frame is None:
            return

        self._current_raw_frame = frame
        result = self.engine.process_frame(frame)

        self.video_widget.display_frame(
            frame, result, self.engine.get_trajectory()
        )
        self.controls.set_frame_position(index, self.engine.total_frames)
        self.stats_card.update_stats(result, self.engine.total_frames)

        if self.engine.tracking_enabled:
            self.data_panel.add_row(result)
            self.zoom_widget.update_zoom(frame, result.tracked_point_px)

    # ------------------------------------------------------------------
    # Cleanup
    # ------------------------------------------------------------------

    def closeEvent(self, event):
        self._timer.stop()
        self.engine.release()
        super().closeEvent(event)
