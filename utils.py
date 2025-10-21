"""
Utility functions and constants for tennis video processing scripts.
"""

import cv2
import os
import subprocess
import tempfile
import shutil
from typing import List, Tuple, Optional


# Constants
DEFAULT_CROP_ASPECT = 9 / 16  # portrait aspect ratio (width / height)
DEFAULT_FOLLOW_SMOOTHNESS = 0.2  # lower = smoother (more inertia)
DEFAULT_COUNTDOWN_SECONDS = 3
DEFAULT_OUTPUT_SIZE = (540, 960)  # width, height for portrait videos


def validate_video_file(video_path: str) -> None:
    """
    Validate that a video file exists and can be opened.

    Args:
        video_path: Path to the video file

    Raises:
        FileNotFoundError: If the file doesn't exist
        RuntimeError: If the file can't be opened as a video
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f"Could not open video file: {video_path}")
    cap.release()


def get_video_properties(video_path: str) -> Tuple[int, int, float, int]:
    """
    Get basic video properties.

    Args:
        video_path: Path to the video file

    Returns:
        Tuple of (width, height, fps, total_frames)
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    cap.release()
    return width, height, fps, total_frames


def calculate_crop_dimensions(
    frame_width: int, frame_height: int, aspect_ratio: float = DEFAULT_CROP_ASPECT
) -> Tuple[int, int]:
    """
    Calculate crop dimensions maintaining aspect ratio.

    Args:
        frame_width: Original frame width
        frame_height: Original frame height
        aspect_ratio: Desired aspect ratio (width/height)

    Returns:
        Tuple of (crop_width, crop_height)
    """
    crop_h = frame_height
    crop_w = int(crop_h * aspect_ratio)

    if crop_w > frame_width:
        crop_w = frame_width
        crop_h = int(crop_w / aspect_ratio)

    return crop_w, crop_h


def crop_frame(
    frame,
    center: Tuple[float, float],
    output_size: Tuple[int, int] = DEFAULT_OUTPUT_SIZE,
):
    """
    Crop a frame around a center point.

    Args:
        frame: Input frame
        center: Center point (x, y)
        output_size: Output dimensions (width, height)

    Returns:
        Cropped frame
    """
    out_w, out_h = output_size
    cx, cy = int(center[0]), int(center[1])
    h, w = frame.shape[:2]

    x1 = max(0, cx - out_w // 2)
    y1 = max(0, cy - out_h // 2)
    x2 = x1 + out_w
    y2 = y1 + out_h

    if x2 > w:
        x2 = w
        x1 = w - out_w
    if y2 > h:
        y2 = h
        y1 = h - out_h

    return frame[y1:y2, x1:x2]


def add_audio_to_video(video_path: str, audio_source: str, output_path: str) -> bool:
    """
    Add audio from audio_source to video_path using ffmpeg.

    Args:
        video_path: Path to video file (without audio)
        audio_source: Path to audio source file
        output_path: Path for output file with audio

    Returns:
        True if successful, False otherwise
    """
    print("Adding audio with ffmpeg...")

    try:
        # Check if ffmpeg is available
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)

        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            video_path,
            "-i",
            audio_source,
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-shortest",
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"Final video with audio: {output_path}")
            return True
        else:
            print(f"Audio combination failed: {result.stderr}")
            return False

    except (subprocess.CalledProcessError, FileNotFoundError):
        print("ffmpeg not found. Installing ffmpeg is recommended for audio support.")
        return False


def create_temp_video_file() -> str:
    """
    Create a temporary video file for processing.

    Returns:
        Path to temporary file
    """
    temp_video = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
    temp_video_path = temp_video.name
    temp_video.close()
    return temp_video_path


def cleanup_temp_file(file_path: str) -> None:
    """
    Clean up a temporary file.

    Args:
        file_path: Path to file to delete
    """
    try:
        os.unlink(file_path)
    except OSError:
        pass


def copy_file_with_fallback(source: str, destination: str) -> None:
    """
    Copy a file, creating destination directory if needed.

    Args:
        source: Source file path
        destination: Destination file path
    """
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    shutil.copy2(source, destination)


def format_time(seconds: float) -> str:
    """
    Format time in seconds to MM:SS format.

    Args:
        seconds: Time in seconds

    Returns:
        Formatted time string
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"


def print_progress_bar(
    current: int,
    total: int,
    prefix: str = "Progress",
    suffix: str = "Complete",
    length: int = 50,
) -> None:
    """
    Print a progress bar to console.

    Args:
        current: Current progress value
        total: Total value
        prefix: Prefix text
        suffix: Suffix text
        length: Length of progress bar
    """
    percent = 100 * (current / float(total))
    filled_length = int(length * current // total)
    bar = "█" * filled_length + "-" * (length - filled_length)
    print(f"\r{prefix} |{bar}| {percent:.1f}% {suffix}", end="\r")
    if current == total:
        print()
