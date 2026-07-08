# OpenCV Binary Video Object Tracking System

A classical OpenCV-based system with a modern **PyQt5 GUI** for tracking a single moving object in bichromatic (binary) videos. This project uses traditional computer vision techniques.

## Features

- **Modern PyQt5 UI**: Dark-themed, responsive user interface
- **Contour-based Detection**: Detects objects using OpenCV contour analysis
- **Point Tracking**: Track any point on the object using Lucas-Kanade optical flow
- **Shape/Size Adaptation**: Tracks objects even as they change size and shape
- **Zoom View**: Provides a 3× magnified view around the tracked point
- **Real-time Statistics**: Displays frame number, speed, direction, area, and bounding box size
- **Center-Relative Coordinates**: Coordinates are automatically calculated relative to the frame center (0,0)
- **Data Export**: Export tracking coordinates and statistics to CSV
- **Playback Controls**: Play, pause, step frame-by-frame, seek, and adjust playback speed

## Prerequisites

- Python 3.7+
- A virtual environment (recommended)

## Getting Started

### Step 1: Clone or download the repository

```bash
git clone <https://github.com/SahuPapun/OpenCV-Tracker>
cd OpenCV-Tracker-main
```

### Step 2: Create a virtual environment

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python source/tracker_app.py
```

## Usage Instructions

1. Click **📂 Load Video** and select your binary video file (e.g., `videos/binary_video.mp4`).
2. **Click anywhere on the object** in the video to select a tracking point.
3. The system will start tracking and display:
   - 🔵 **Blue Box**: Full body bounding box
   - 🟡 **Yellow Box**: Tracked point precision box
   - 🔴 **Red Crosshair**: Main tracking point
   - 🔴 **Red Line**: Trajectory path
4. Use the transport controls (▶, ⏸, ⏭, ⏮) to control playback.
5. Adjust the **Speed** or **Threshold** dynamically.
6. Click **💾 Export CSV** in the data panel to save your tracking data.

## Project Structure

```
OpenCV-Tracker-main/
├── source/
│   ├── tracker_app.py        # Main PyQt5 application entry point
│   ├── tracking_engine.py    # Headless OpenCV tracking engine
│   └── ui/                   # PyQt5 UI components
│       ├── __init__.py
│       ├── main_window.py    # Main window assembly
│       ├── video_widget.py   # Video display and overlays
│       ├── controls_panel.py # Transport and settings controls
│       ├── data_panel.py     # Tracking data table and CSV export
│       ├── zoom_widget.py    # Magnified point view
│       └── styles.py         # Dark theme stylesheet
├── videos/                   # Sample videos
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Technical Details

- **Detection**: `cv2.findContours()` with area-based filtering and binary thresholding
- **Tracking**: Lucas-Kanade optical flow (`cv2.calcOpticalFlowPyrLK`)
- **Correction**: Point-in-contour test with nearest-point correction
- **GUI Engine**: PyQt5 with custom QPainter/QPixmap rendering
