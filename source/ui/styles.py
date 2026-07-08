"""
Dark theme stylesheet for the PyQt5 Tracker application.
Uses a deep navy/charcoal palette with blue, yellow, and red accents
matching the tracking markers.
"""

DARK_THEME = """
/* ============================================================
   GLOBAL
   ============================================================ */
QWidget {
    background-color: #0f0f1a;
    color: #e0e0e0;
    font-family: "Segoe UI", "Inter", "Roboto", sans-serif;
    font-size: 13px;
}

/* ============================================================
   MAIN WINDOW
   ============================================================ */
QMainWindow {
    background-color: #0f0f1a;
}

QMainWindow::separator {
    background-color: #1a1a2e;
    width: 2px;
    height: 2px;
}

/* ============================================================
   BUTTONS
   ============================================================ */
QPushButton {
    background-color: #1a1a2e;
    color: #e0e0e0;
    border: 1px solid #2a2a4a;
    border-radius: 8px;
    padding: 8px 18px;
    font-weight: 600;
    font-size: 13px;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #252545;
    border: 1px solid #4fc3f7;
    color: #ffffff;
}

QPushButton:pressed {
    background-color: #4fc3f7;
    color: #0f0f1a;
}

QPushButton:disabled {
    background-color: #12121f;
    color: #555555;
    border: 1px solid #1a1a2e;
}

QPushButton#loadButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1565c0, stop:1 #1e88e5);
    color: #ffffff;
    border: none;
    font-size: 14px;
    padding: 10px 24px;
    border-radius: 10px;
}

QPushButton#loadButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1e88e5, stop:1 #42a5f5);
}

QPushButton#exportButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #2e7d32, stop:1 #43a047);
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 8px 20px;
}

QPushButton#exportButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #43a047, stop:1 #66bb6a);
}

QPushButton#resetButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #c62828, stop:1 #e53935);
    color: #ffffff;
    border: none;
    border-radius: 8px;
}

QPushButton#resetButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #e53935, stop:1 #ef5350);
}

/* Transport buttons (play, pause, step) */
QPushButton#transportBtn {
    background-color: #1a1a2e;
    border: 1px solid #2a2a4a;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 16px;
    min-width: 36px;
    min-height: 28px;
}

QPushButton#transportBtn:hover {
    background-color: #252545;
    border-color: #4fc3f7;
}

QPushButton#transportBtn:pressed {
    background-color: #4fc3f7;
    color: #0f0f1a;
}

/* ============================================================
   SLIDERS
   ============================================================ */
QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #1a1a2e;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #4fc3f7;
    border: 2px solid #29b6f6;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 9px;
}

QSlider::handle:horizontal:hover {
    background: #81d4fa;
    border-color: #4fc3f7;
}

QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1565c0, stop:1 #4fc3f7);
    border-radius: 3px;
}

/* ============================================================
   LABELS
   ============================================================ */
QLabel {
    color: #b0b0b0;
    background: transparent;
}

QLabel#titleLabel {
    font-size: 18px;
    font-weight: 700;
    color: #ffffff;
}

QLabel#statValue {
    font-size: 15px;
    font-weight: 700;
    color: #4fc3f7;
}

QLabel#statLabel {
    font-size: 11px;
    color: #666680;
    font-weight: 500;
}

QLabel#frameLabel {
    font-size: 13px;
    font-weight: 600;
    color: #e0e0e0;
}

QLabel#coordLabel {
    font-family: "Consolas", "Courier New", monospace;
    font-size: 14px;
    font-weight: 700;
    color: #ef5350;
}

QLabel#statusOn {
    color: #66bb6a;
    font-weight: 700;
}

QLabel#statusOff {
    color: #555555;
    font-weight: 600;
}

/* ============================================================
   TABLE
   ============================================================ */
QTableWidget {
    background-color: #12121f;
    alternate-background-color: #151528;
    border: 1px solid #1a1a2e;
    border-radius: 8px;
    gridline-color: #1a1a2e;
    selection-background-color: #1a3a5c;
    selection-color: #ffffff;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 11px;
}

QTableWidget::item {
    padding: 4px 8px;
    border: none;
}

QHeaderView::section {
    background-color: #1a1a2e;
    color: #8888aa;
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-weight: 600;
    font-size: 10px;
    text-transform: uppercase;
    padding: 4px 8px;
    border: none;
    border-bottom: 2px solid #4fc3f7;
}

QHeaderView::section:hover {
    color: #ffffff;
}

/* ============================================================
   SCROLLBAR
   ============================================================ */
QScrollBar:vertical {
    background: #0f0f1a;
    width: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #2a2a4a;
    min-height: 30px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #4fc3f7;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background: #0f0f1a;
    height: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background: #2a2a4a;
    min-width: 30px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover {
    background: #4fc3f7;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ============================================================
   COMBO BOX
   ============================================================ */
QComboBox {
    background-color: #1a1a2e;
    color: #e0e0e0;
    border: 1px solid #2a2a4a;
    border-radius: 6px;
    padding: 5px 10px;
    min-width: 60px;
}

QComboBox:hover {
    border-color: #4fc3f7;
}

QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #1a1a2e;
    color: #e0e0e0;
    border: 1px solid #2a2a4a;
    selection-background-color: #1a3a5c;
}

/* ============================================================
   GROUP BOX / FRAMES
   ============================================================ */
QFrame#card {
    background-color: #12121f;
    border: 1px solid #1a1a2e;
    border-radius: 12px;
    padding: 12px;
}

QFrame#videoFrame {
    background-color: #000000;
    border: 2px solid #1a1a2e;
    border-radius: 12px;
}

QFrame#zoomFrame {
    background-color: #0a0a14;
    border: 2px solid #1a1a2e;
    border-radius: 10px;
}

QFrame#controlBar {
    background-color: #12121f;
    border: 1px solid #1a1a2e;
    border-radius: 10px;
    padding: 6px;
}

QFrame#separator {
    background-color: #2a2a4a;
    max-height: 1px;
}

/* ============================================================
   SPLITTER
   ============================================================ */
QSplitter::handle {
    background-color: #1a1a2e;
    width: 3px;
    height: 3px;
}

QSplitter::handle:hover {
    background-color: #4fc3f7;
}

/* ============================================================
   TOOLTIP
   ============================================================ */
QToolTip {
    background-color: #1a1a2e;
    color: #ffffff;
    border: 1px solid #4fc3f7;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}

/* ============================================================
   SPIN BOX
   ============================================================ */
QSpinBox {
    background-color: #1a1a2e;
    color: #e0e0e0;
    border: 1px solid #2a2a4a;
    border-radius: 6px;
    padding: 4px 8px;
}

QSpinBox:hover {
    border-color: #4fc3f7;
}
"""
