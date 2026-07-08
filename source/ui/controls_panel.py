"""
Controls panel — transport controls, threshold, and speed selectors.
"""

from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QSlider,
    QLabel, QComboBox, QFrame, QSpinBox, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal


class ControlsPanel(QWidget):
    """
    Transport controls bar with:
      - Load Video button
      - Play / Pause / Step / Stop
      - Seek slider + frame counter
      - Speed selector
      - Threshold spinner
      - Reset Tracking button
    """

    # Signals
    load_video_requested = pyqtSignal()
    play_pause_toggled = pyqtSignal()
    stop_requested = pyqtSignal()
    step_forward_requested = pyqtSignal()
    step_backward_requested = pyqtSignal()
    seek_requested = pyqtSignal(int)
    speed_changed = pyqtSignal(float)
    threshold_changed = pyqtSignal(int)
    reset_tracking_requested = pyqtSignal()

    SPEED_OPTIONS = [
        ("0.25×", 0.25),
        ("0.5×", 0.5),
        ("1×", 1.0),
        ("2×", 2.0),
        ("4×", 4.0),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_playing = False
        self._build_ui()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 6, 8, 6)
        main_layout.setSpacing(4)

        # --- Row 1: Load + Transport + Seek ---
        row1 = QHBoxLayout()
        row1.setSpacing(4)

        # Load button
        self.btn_load = QPushButton("  Load Video")
        self.btn_load.setObjectName("loadButton")
        self.btn_load.setToolTip("Open a video file")
        self.btn_load.setMinimumWidth(110)
        self.btn_load.clicked.connect(self.load_video_requested.emit)
        row1.addWidget(self.btn_load)

        row1.addSpacing(6)

        # Transport buttons
        self.btn_step_back = QPushButton("⏮")
        self.btn_step_back.setObjectName("transportBtn")
        self.btn_step_back.setToolTip("Step backward")
        self.btn_step_back.setFixedWidth(40)
        self.btn_step_back.clicked.connect(
            self.step_backward_requested.emit
        )
        row1.addWidget(self.btn_step_back)

        self.btn_play = QPushButton("▶")
        self.btn_play.setObjectName("transportBtn")
        self.btn_play.setToolTip("Play / Pause")
        self.btn_play.setFixedWidth(50)
        self.btn_play.clicked.connect(self._on_play_pause)
        row1.addWidget(self.btn_play)

        self.btn_step_fwd = QPushButton("⏭")
        self.btn_step_fwd.setObjectName("transportBtn")
        self.btn_step_fwd.setToolTip("Step forward")
        self.btn_step_fwd.setFixedWidth(40)
        self.btn_step_fwd.clicked.connect(
            self.step_forward_requested.emit
        )
        row1.addWidget(self.btn_step_fwd)

        self.btn_stop = QPushButton("⏹")
        self.btn_stop.setObjectName("transportBtn")
        self.btn_stop.setToolTip("Stop and reset to start")
        self.btn_stop.setFixedWidth(50)
        self.btn_stop.clicked.connect(self.stop_requested.emit)
        row1.addWidget(self.btn_stop)

        row1.addSpacing(8)

        # Frame counter
        self.lbl_frame = QLabel("Frame: 0 / 0")
        self.lbl_frame.setObjectName("frameLabel")
        self.lbl_frame.setMinimumWidth(120)
        row1.addWidget(self.lbl_frame)

        # Seek slider
        self.slider_seek = QSlider(Qt.Horizontal)
        self.slider_seek.setMinimum(0)
        self.slider_seek.setMaximum(0)
        self.slider_seek.setValue(0)
        self.slider_seek.setToolTip("Seek through video")
        self.slider_seek.sliderReleased.connect(self._on_seek)
        row1.addWidget(self.slider_seek, 1)

        main_layout.addLayout(row1)

        # --- Row 2: Speed + Threshold + Reset ---
        row2 = QHBoxLayout()
        row2.setSpacing(6)

        # Speed selector
        lbl_speed = QLabel("Speed:")
        lbl_speed.setStyleSheet(
            "color: #8888aa; font-size: 12px; background: transparent;"
        )
        row2.addWidget(lbl_speed)

        self.combo_speed = QComboBox()
        self.combo_speed.setMinimumWidth(70)
        for label, _ in self.SPEED_OPTIONS:
            self.combo_speed.addItem(label)
        self.combo_speed.setCurrentIndex(2)  # Default 1×
        self.combo_speed.currentIndexChanged.connect(self._on_speed_changed)
        row2.addWidget(self.combo_speed)

        row2.addSpacing(16)

        # Threshold spinner
        lbl_thresh = QLabel("Threshold:")
        lbl_thresh.setStyleSheet(
            "color: #8888aa; font-size: 12px; background: transparent;"
        )
        row2.addWidget(lbl_thresh)

        self.spin_threshold = QSpinBox()
        self.spin_threshold.setRange(0, 255)
        self.spin_threshold.setValue(127)
        self.spin_threshold.setMinimumWidth(60)
        self.spin_threshold.setToolTip("Binary detection threshold (0-255)")
        self.spin_threshold.valueChanged.connect(
            self.threshold_changed.emit
        )
        row2.addWidget(self.spin_threshold)

        row2.addStretch()

        # Reset tracking
        self.btn_reset = QPushButton("  Reset Track")
        self.btn_reset.setObjectName("resetButton")
        self.btn_reset.setMinimumWidth(110)
        self.btn_reset.setToolTip("Clear tracked point and trajectory")
        self.btn_reset.clicked.connect(self.reset_tracking_requested.emit)
        row2.addWidget(self.btn_reset)

        main_layout.addLayout(row2)

        # Wrap in a styled frame
        self.setObjectName("controlBar")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def set_frame_range(self, total_frames: int):
        """Update the seek slider range."""
        self.slider_seek.setMaximum(max(0, total_frames - 1))

    def set_frame_position(self, frame_index: int, total: int):
        """Update frame counter label and slider position."""
        self.lbl_frame.setText(f"Frame: {frame_index} / {total}")
        self.slider_seek.blockSignals(True)
        self.slider_seek.setValue(frame_index)
        self.slider_seek.blockSignals(False)

    def set_playing(self, playing: bool):
        """Update the play/pause button icon."""
        self._is_playing = playing
        self.btn_play.setText("⏸" if playing else "▶")
        self.btn_play.setToolTip("Pause" if playing else "Play")

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_play_pause(self):
        self.play_pause_toggled.emit()

    def _on_seek(self):
        self.seek_requested.emit(self.slider_seek.value())

    def _on_speed_changed(self, index):
        _, speed_value = self.SPEED_OPTIONS[index]
        self.speed_changed.emit(speed_value)
