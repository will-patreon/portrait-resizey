# Portrait Resizey

A simple and interactive tool for cropping videos to portrait format by following mouse movements in real-time.

## Features

- **Interactive Mouse-Guided Cropping**: Move your mouse to guide the crop box in real-time
- **Smooth Camera Movement**: The cropped video follows your mouse movements with smooth transitions
- **Audio Preservation**: Maintains original audio when ffmpeg is available
- **Progress Tracking**: Real-time progress bar during video processing
- **Flexible Output**: Customizable output filename

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install ffmpeg for audio support (optional but recommended):
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

## Usage

### Basic Usage
```bash
python portrait_cropper.py input.mp4
```

### Custom Output Path
```bash
python portrait_cropper.py input.mp4 --output my_portrait_video.mp4
```

### Command Line Arguments
- `video_path`: Path to input video file (required)
- `--output`, `-o`: Output video filename (default: output_portrait.mp4)

## How It Works

1. **Load Video**: The script loads your input video and displays it in a window
2. **Interactive Cropping**: Move your mouse around the video window to guide the crop box
3. **Real-time Preview**: Watch as the crop box follows your mouse movements smoothly
4. **Process Video**: The script processes the entire video, applying the mouse-guided cropping
5. **Output**: Saves the cropped portrait video with preserved audio

## Dependencies

- `opencv-python>=4.8.0`: Computer vision operations
- `numpy>=1.24.0`: Numerical computations
- `tqdm>=4.65.0`: Progress bars

## File Structure

```
portrait-resizey/
├── portrait_cropper.py      # Main interactive portrait cropper
├── utils.py                 # Utility functions
├── requirements.txt         # Python dependencies
├── input.mp4               # Sample input video
├── yolov8n.pt             # YOLO model (if needed for future features)
└── README.md              # This file
```

## Examples

![Example of Portrait Cropping](example.png)

### Basic Portrait Cropping
```bash
python portrait_cropper.py input.mp4
```

### Custom Output
```bash
python portrait_cropper.py input.mp4 --output my_cropped_video.mp4
```

## Tips

- Move your mouse smoothly for best results
- The crop box will follow your mouse movements in real-time
- Original audio is preserved when ffmpeg is installed
- The tool works best with videos that have clear subjects to follow

## Notes

- Requires at least Python 3.7+
- Audio preservation requires ffmpeg to be installed
- The tool includes comprehensive help documentation accessible via `--help`