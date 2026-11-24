#!/usr/bin/env python3
"""
Process a player headshot for edinaboysgolf.com roster.

Takes any input image, detects the face, crops to a square centered on the face
with appropriate headroom, resizes to 400x400, and saves as optimized JPEG.

Usage:
  python3 ops/process-player-photo.py <input_image> <player_name>

Example:
  python3 ops/process-player-photo.py ~/photo.jpg "Chase Larson"
  → saves to repo/public/images/players/chase-larson.jpg

If face detection fails, falls back to center crop of the upper portion
(most headshots have the face in the upper-center).
"""

import sys
import os
import cv2
import numpy as np
from PIL import Image

# Config
OUTPUT_SIZE = 400  # px square
JPEG_QUALITY = 85
REPO_PLAYERS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public/images/players")

# Face padding: how much space around the face (as fraction of face size)
# Higher = more body/background visible. 1.8 works well for head+shoulders in a circle.
FACE_PADDING = 1.8


def detect_face(img_cv):
    """Detect the largest face using OpenCV's Haar cascade."""
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

    # Try the frontal face cascade
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50),
    )

    if len(faces) == 0:
        # Try alt cascade (better with angled faces)
        alt_path = cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml"
        alt_cascade = cv2.CascadeClassifier(alt_path)
        faces = alt_cascade.detectMultiScale(
            gray,
            scaleFactor=1.05,
            minNeighbors=3,
            minSize=(50, 50),
        )

    if len(faces) == 0:
        return None

    # Return the largest face
    areas = [w * h for (x, y, w, h) in faces]
    largest = faces[np.argmax(areas)]
    return tuple(largest)


def crop_around_face(img_pil, face_rect):
    """Crop a square region centered on the face with padding."""
    img_w, img_h = img_pil.size
    fx, fy, fw, fh = face_rect

    # Center of face
    cx = fx + fw // 2
    cy = fy + fh // 2

    # Square size based on face size + padding
    face_size = max(fw, fh)
    crop_size = int(face_size * FACE_PADDING)

    # Shift center up slightly so there's more headroom and less chin-cropping
    # This accounts for the fact that circle crops lose the corners
    cy_adjusted = cy - int(face_size * 0.05)

    # Calculate crop box
    x1 = cx - crop_size // 2
    y1 = cy_adjusted - crop_size // 2
    x2 = x1 + crop_size
    y2 = y1 + crop_size

    # Clamp to image bounds, keeping it square
    if x1 < 0:
        x2 -= x1
        x1 = 0
    if y1 < 0:
        y2 -= y1
        y1 = 0
    if x2 > img_w:
        x1 -= (x2 - img_w)
        x2 = img_w
    if y2 > img_h:
        y1 -= (y2 - img_h)
        y2 = img_h

    # Final clamp
    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(img_w, x2)
    y2 = min(img_h, y2)

    # If we can't get a perfect square due to image bounds, take what we can
    actual_w = x2 - x1
    actual_h = y2 - y1
    side = min(actual_w, actual_h)

    # Re-center the square
    x1 = cx - side // 2
    y1 = cy_adjusted - side // 2
    x1 = max(0, min(x1, img_w - side))
    y1 = max(0, min(y1, img_h - side))

    return img_pil.crop((x1, y1, x1 + side, y1 + side))


def center_crop_fallback(img_pil):
    """Fallback: square crop from upper-center (assumes face is there)."""
    img_w, img_h = img_pil.size
    side = min(img_w, img_h)

    x1 = (img_w - side) // 2
    # Bias toward top of image where face usually is
    y1 = max(0, int(img_h * 0.05))

    # Make sure we don't go out of bounds
    if y1 + side > img_h:
        y1 = img_h - side

    return img_pil.crop((x1, y1, x1 + side, y1 + side))


def name_to_filename(name):
    """Convert player name to filename: 'Chase Larson' → 'chase-larson.jpg'"""
    return name.lower().replace(" ", "-").replace("'", "") + ".jpg"


def process_photo(input_path, player_name):
    """Main processing pipeline."""
    # Load with OpenCV for face detection
    img_cv = cv2.imread(input_path)
    if img_cv is None:
        print(f"ERROR: Could not read image: {input_path}")
        sys.exit(1)

    print(f"Input: {input_path} ({img_cv.shape[1]}x{img_cv.shape[0]})")

    # Detect face
    face = detect_face(img_cv)

    # Load with PIL for cropping/saving (better quality)
    img_pil = Image.open(input_path)

    # Handle EXIF rotation
    from PIL import ImageOps
    img_pil = ImageOps.exif_transpose(img_pil)

    if face is not None:
        fx, fy, fw, fh = face
        print(f"Face detected: ({fx}, {fy}) {fw}x{fh}")
        cropped = crop_around_face(img_pil, face)
    else:
        print("No face detected — using center-crop fallback")
        cropped = center_crop_fallback(img_pil)

    # Resize to output size
    cropped = cropped.resize((OUTPUT_SIZE, OUTPUT_SIZE), Image.LANCZOS)

    # Convert to RGB if needed (handles RGBA, palette, etc.)
    if cropped.mode != "RGB":
        cropped = cropped.convert("RGB")

    # Save
    filename = name_to_filename(player_name)
    output_path = os.path.join(REPO_PLAYERS_DIR, filename)
    os.makedirs(REPO_PLAYERS_DIR, exist_ok=True)

    cropped.save(output_path, "JPEG", quality=JPEG_QUALITY, optimize=True)

    file_size = os.path.getsize(output_path)
    print(f"Output: {output_path}")
    print(f"Size: {OUTPUT_SIZE}x{OUTPUT_SIZE}px, {file_size / 1024:.1f} KB")

    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 ops/process-player-photo.py <input_image> <player_name>")
        print('Example: python3 ops/process-player-photo.py ~/photo.jpg "Chase Larson"')
        sys.exit(1)

    input_path = sys.argv[1]
    player_name = sys.argv[2]

    if not os.path.exists(input_path):
        print(f"ERROR: File not found: {input_path}")
        sys.exit(1)

    output = process_photo(input_path, player_name)
    print(f"\nDone. To add to golfData.json, set photo: \"/images/players/{name_to_filename(player_name)}\"")
