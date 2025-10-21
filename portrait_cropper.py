"""
Interactive Portrait Video Cropper

This script allows you to interactively crop a video to portrait format by moving your mouse
to guide the crop box. The cropped video follows your mouse movements smoothly and maintains
the original audio.

Usage:
    python portrait_cropper.py <video_file> [--output OUTPUT_PATH]

Examples:
    python portrait_cropper.py input.mp4
    python portrait_cropper.py input.mp4 --output my_portrait_video.mp4
"""

import cv2
import os
import sys
import argparse
import numpy as np
from tqdm import tqdm
from utils import (
    validate_video_file,
    get_video_properties,
    calculate_crop_dimensions,
    add_audio_to_video,
    DEFAULT_FOLLOW_SMOOTHNESS,
    DEFAULT_COUNTDOWN_SECONDS,
)

# Global mouse position
mouse_x, mouse_y = None, None


def on_mouse(event, x, y, flags, param):
    """Update the mouse position continuously (no clicking needed)."""
    global mouse_x, mouse_y
    mouse_x, mouse_y = x, y


def interactive_crop_selection(video_path):
    """
    Play video, crop box follows mouse smoothly, record per-frame positions.

    Args:
        video_path: Path to input video file

    Returns:
        Tuple of (positions, crop_width, crop_height, fps)
    """
    global mouse_x, mouse_y

    validate_video_file(video_path)
    w, h, fps, _ = get_video_properties(video_path)

    # Calculate crop dimensions
    crop_w, crop_h = calculate_crop_dimensions(w, h)

    # Start centered
    cx, cy = w // 2, h // 2
    mouse_x, mouse_y = cx, cy

    positions = []
    cv2.namedWindow("Crop Overlay")
    cv2.setMouseCallback("Crop Overlay", on_mouse)

    # Capture the first frame for countdown overlay
    cap = cv2.VideoCapture(video_path)
    ret, first_frame = cap.read()
    if not ret:
        raise RuntimeError("Failed to read first frame for countdown.")

    # Countdown overlay
    for i in range(DEFAULT_COUNTDOWN_SECONDS, 0, -1):
        frame = first_frame.copy()
        cv2.putText(
            frame,
            f"Starting in {i}...",
            (w // 4, h // 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            2,
            (0, 255, 0),
            4,
        )
        cv2.imshow("Crop Overlay", frame)
        cv2.waitKey(1000)

    print("Move your mouse to guide the crop box. Press 'q' to finish recording.")

    # Reset video to start
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # If mouse not moved yet, stay at center
        if mouse_x is None or mouse_y is None:
            mouse_x, mouse_y = cx, cy

        # Smooth follow
        cx = int(
            (1 - DEFAULT_FOLLOW_SMOOTHNESS) * cx + DEFAULT_FOLLOW_SMOOTHNESS * mouse_x
        )
        cy = int(
            (1 - DEFAULT_FOLLOW_SMOOTHNESS) * cy + DEFAULT_FOLLOW_SMOOTHNESS * mouse_y
        )

        # Keep box inside bounds
        x1 = int(np.clip(cx - crop_w // 2, 0, w - crop_w))
        y1 = int(np.clip(cy - crop_h // 2, 0, h - crop_h))
        x2 = x1 + crop_w
        y2 = y1 + crop_h

        # Draw rectangle
        display = frame.copy()
        cv2.rectangle(display, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.imshow("Crop Overlay", display)

        positions.append((x1, y1))

        key = cv2.waitKey(int(1000 / fps))
        if key & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"Recorded {len(positions)} frames.")
    return positions, crop_w, crop_h, fps


def crop_video(video_path, positions, crop_w, crop_h, fps, output_path):
    """
    Crop video frames based on recorded positions.

    Args:
        video_path: Path to input video file
        positions: List of (x, y) crop positions for each frame
        crop_w: Crop width in pixels
        crop_h: Crop height in pixels
        fps: Video frame rate
        output_path: Path for output cropped video
    """
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if len(positions) < total_frames:
        positions.extend([positions[-1]] * (total_frames - len(positions)))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (crop_w, crop_h))

    print("Cropping video...")
    frame_idx = 0

    for _ in tqdm(range(total_frames), desc="Processing frames"):
        ret, frame = cap.read()
        if not ret:
            break

        x, y = positions[min(frame_idx, len(positions) - 1)]
        cropped = frame[y : y + crop_h, x : x + crop_w]
        out.write(cropped)
        frame_idx += 1

    cap.release()
    out.release()
    print(f"Cropped video saved: {output_path}")


def main():
    """
    Main function to run the interactive portrait video cropper.

    Parses command line arguments and orchestrates the video cropping process.
    """
    parser = argparse.ArgumentParser(
        description="Interactive Portrait Video Cropper - Crop videos to portrait format by following mouse movements",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s input.mp4
  %(prog)s input.mp4 --output my_portrait_video.mp4
        """,
    )

    parser.add_argument("video_path", help="Path to input video file")

    parser.add_argument(
        "--output",
        "-o",
        default="output_portrait.mp4",
        help="Output video filename (default: output_portrait.mp4)",
    )

    args = parser.parse_args()

    try:
        validate_video_file(args.video_path)
    except (FileNotFoundError, RuntimeError) as e:
        print(f"Error: {e}")
        sys.exit(1)

    # Generate temporary filename for video without audio
    temp_output = "temp_portrait_noaudio.mp4"

    print(f"Processing video: {args.video_path}")
    print(f"Output: {args.output}")

    # Interactive crop selection
    positions, cw, ch, fps = interactive_crop_selection(args.video_path)

    # Crop video
    crop_video(args.video_path, positions, cw, ch, fps, temp_output)

    # Add audio
    success = add_audio_to_video(temp_output, args.video_path, args.output)

    # Clean up temporary file
    if os.path.exists(temp_output):
        os.remove(temp_output)

    if success:
        print(f"Successfully created portrait video: {args.output}")
    else:
        print(f"Video created without audio: {temp_output}")


if __name__ == "__main__":
    main()
