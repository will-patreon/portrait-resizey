# Tennis Video Processing Tools

This repository contains tools for processing tennis videos, including interactive cropping and player tracking.

## Scripts

### 1. Portrait Cropper (`portrait_cropper.py`)

Interactive tool for cropping videos to portrait format by following mouse movements.

**Features:**
- Real-time mouse-guided cropping
- Smooth camera movement following
- Automatic audio preservation
- Progress bar for processing

**Usage:**
```bash
python portrait_cropper.py input.mp4
python portrait_cropper.py input.mp4 --output my_video.mp4
```

**Arguments:**
- `video_path`: Path to input video file (required)
- `--output`, `-o`: Output video filename (default: output_portrait.mp4)

### 2. Player Tracker (`player_tracker.py`)

Advanced tennis player tracking with preview mode for identifying potential issues.

**Features:**
- YOLO-based player detection and tracking
- Preview mode to identify tracking issues
- Interactive problem review
- Automatic video cropping to follow players
- Skip problematic sections

**Usage:**
```bash
python player_tracker.py tennis_match.mp4
python player_tracker.py tennis_match.mp4 --preview
python player_tracker.py tennis_match.mp4 --output tracked_players.mp4
python player_tracker.py tennis_match.mp4 --skip-sections problematic_sections.json
```

**Arguments:**
- `video_path`: Path to input video file (required)
- `--preview`: Preview video for potential tracking issues before processing
- `--output`, `-o`: Output video filename (default: players_follow.mp4)
- `--skip-sections`: JSON file with sections to skip

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Download YOLO model (automatically downloaded on first run):
```bash
# The yolov8n.pt model will be downloaded automatically
```

3. Install ffmpeg for audio support (optional but recommended):
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

## Dependencies

- `opencv-python>=4.8.0`: Computer vision operations
- `numpy>=1.24.0`: Numerical computations
- `ultralytics>=8.0.0`: YOLO model for object detection
- `supervision>=0.16.0`: Object tracking utilities
- `tqdm>=4.65.0`: Progress bars

## File Structure

```
tennis-resizer/
├── portrait_cropper.py      # Interactive portrait video cropper
├── player_tracker.py        # Tennis player tracker with preview mode
├── utils.py                 # Common utilities and functions
├── requirements.txt         # Python dependencies
├── yolov8n.pt              # YOLO model file (downloaded automatically)
└── README.md               # This file
```

## Examples

### Basic Portrait Cropping
```bash
python portrait_cropper.py tennis_match.mp4
```

### Advanced Player Tracking with Preview
```bash
python player_tracker.py tennis_match.mp4 --preview
```

### Custom Output Paths
```bash
python portrait_cropper.py input.mp4 --output my_portrait.mp4
python player_tracker.py input.mp4 --output my_tracked.mp4
```

## Notes

- Both scripts preserve original audio when ffmpeg is available
- The player tracker requires at least 2 people to be detected for proper operation
- Preview mode in player tracker helps identify sections with tracking issues
- All scripts include comprehensive help documentation accessible via `--help`
