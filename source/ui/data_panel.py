"""
Data panel — live tracking coordinate table with CSV export.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QLabel, QHeaderView,
    QFileDialog, QAbstractItemView
)
from PyQt5.QtCore import Qt


class DataPanel(QWidget):
    """
    Table showing per-frame tracking data:
      Frame | Timestamp | X (center) | Y (center) | Area | Speed | Dir | Status
    Plus an Export CSV button.
    """

    COLUMNS = [
        "Frame", "Time", "X", "Y",
        "Area", "Speed", "Dir °", "Status"
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(6)

        # Header row
        header = QHBoxLayout()

        title = QLabel("📊  Tracking Data")
        title.setStyleSheet(
            "font-size: 14px; font-weight: 700; color: #e0e0e0; "
            "background: transparent;"
        )
        header.addWidget(title)

        header.addStretch()

        self.lbl_count = QLabel("0 rows")
        self.lbl_count.setStyleSheet(
            "color: #666680; font-size: 12px; background: transparent;"
        )
        header.addWidget(self.lbl_count)

        self.btn_export = QPushButton("💾  Export CSV")
        self.btn_export.setObjectName("exportButton")
        self.btn_export.setToolTip("Export tracking data as CSV")
        self.btn_export.clicked.connect(self._on_export)
        header.addWidget(self.btn_export)

        layout.addLayout(header)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)

        # Column sizing
        hdr = self.table.horizontalHeader()
        hdr.setStretchLastSection(True)
        hdr.setSectionResizeMode(QHeaderView.Interactive)
        hdr.setDefaultSectionSize(80)
        hdr.resizeSection(0, 60)   # Frame
        hdr.resizeSection(1, 70)   # Time
        hdr.resizeSection(2, 80)   # X
        hdr.resizeSection(3, 80)   # Y
        hdr.resizeSection(4, 70)   # Area
        hdr.resizeSection(5, 70)   # Speed
        hdr.resizeSection(6, 65)   # Dir
        hdr.resizeSection(7, 70)   # Status

        layout.addWidget(self.table)

        # Store engine reference for export
        self._engine = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def set_engine(self, engine):
        """Store engine reference for CSV export."""
        self._engine = engine

    def add_row(self, result):
        """Append a tracking result row to the table."""
        row = self.table.rowCount()
        self.table.insertRow(row)

        # Frame
        self._set_cell(row, 0, str(result.frame_index))

        # Timestamp
        self._set_cell(row, 1, f"{result.timestamp:.2f}")

        # X, Y (center-relative)
        if result.center_coords is not None:
            self._set_cell(row, 2, f"{result.center_coords[0]:+.1f}")
            self._set_cell(row, 3, f"{result.center_coords[1]:+.1f}")
        else:
            self._set_cell(row, 2, "—")
            self._set_cell(row, 3, "—")

        # Area
        self._set_cell(row, 4, f"{result.area:.0f}" if result.area > 0 else "—")

        # Speed
        self._set_cell(
            row, 5,
            f"{result.speed:.1f}" if result.tracking_status == "ON" else "—"
        )

        # Direction
        self._set_cell(
            row, 6,
            f"{result.direction:.0f}" if result.tracking_status == "ON" else "—"
        )

        # Status
        status_item = QTableWidgetItem(result.tracking_status)
        if result.tracking_status == "ON":
            status_item.setForeground(Qt.green)
        elif result.tracking_status == "LOST":
            status_item.setForeground(Qt.red)
        else:
            status_item.setForeground(Qt.gray)
        status_item.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(row, 7, status_item)

        # Update count
        self.lbl_count.setText(f"{row + 1} rows")

        # Auto-scroll to bottom
        self.table.scrollToBottom()

    def clear(self):
        """Remove all rows."""
        self.table.setRowCount(0)
        self.lbl_count.setText("0 rows")

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _set_cell(self, row, col, text):
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(row, col, item)

    def _on_export(self):
        if self._engine is None:
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "Export Tracking Data", "tracking_data.csv",
            "CSV Files (*.csv);;All Files (*)"
        )
        if path:
            self._engine.export_csv(path)
