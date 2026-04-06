#!/usr/bin/env python3
"""
Extract EXIF data from an image file.

Returns JSON with GPS coordinates, timestamp, compass direction, and camera info.
GPS coordinates are converted to decimal degrees for easy use with weather/zone APIs.

Usage:
    python extract_exif.py <image_path>
"""

import json
import sys
from pathlib import Path

try:
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS
except ImportError:
    print(json.dumps({
        "error": "Pillow not installed. Run: pip install Pillow --break-system-packages",
        "has_gps": False,
        "has_timestamp": False,
    }))
    sys.exit(1)


def dms_to_decimal(dms, ref):
    """Convert GPS degrees/minutes/seconds to decimal degrees."""
    try:
        degrees = float(dms[0])
        minutes = float(dms[1])
        seconds = float(dms[2])
        decimal = degrees + minutes / 60.0 + seconds / 3600.0
        if ref in ("S", "W"):
            decimal = -decimal
        return round(decimal, 6)
    except (TypeError, IndexError, ValueError):
        return None


def extract_gps(exif_data):
    """Extract GPS info from EXIF data."""
    gps_info = {}
    raw_gps = exif_data.get("GPSInfo")
    if not raw_gps:
        return None

    for key, val in raw_gps.items():
        tag = GPSTAGS.get(key, key)
        gps_info[tag] = val

    lat = gps_info.get("GPSLatitude")
    lat_ref = gps_info.get("GPSLatitudeRef")
    lon = gps_info.get("GPSLongitude")
    lon_ref = gps_info.get("GPSLongitudeRef")

    if not all([lat, lat_ref, lon, lon_ref]):
        return None

    result = {
        "latitude": dms_to_decimal(lat, lat_ref),
        "longitude": dms_to_decimal(lon, lon_ref),
    }

    # Compass direction the camera was facing (useful for sun exposure)
    img_dir = gps_info.get("GPSImgDirection")
    if img_dir is not None:
        try:
            bearing = float(img_dir)
            result["camera_bearing_degrees"] = round(bearing, 1)
            # Convert to cardinal direction
            dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
            idx = round(bearing / 22.5) % 16
            result["camera_facing"] = dirs[idx]
        except (TypeError, ValueError):
            pass

    # Altitude
    alt = gps_info.get("GPSAltitude")
    if alt is not None:
        try:
            result["altitude_meters"] = round(float(alt), 1)
        except (TypeError, ValueError):
            pass

    return result


def extract_exif(image_path):
    """Extract all useful EXIF data from an image."""
    result = {
        "file": str(image_path),
        "has_gps": False,
        "has_timestamp": False,
        "gps": None,
        "timestamp": None,
        "camera": None,
    }

    try:
        img = Image.open(image_path)
    except Exception as e:
        result["error"] = f"Cannot open image: {e}"
        return result

    exif_raw = img._getexif()
    if exif_raw is None:
        result["note"] = "No EXIF data found. Photo may have been stripped by a messaging app or screenshot tool."
        return result

    # Decode EXIF tags
    exif_data = {}
    for tag_id, value in exif_raw.items():
        tag = TAGS.get(tag_id, tag_id)
        exif_data[tag] = value

    # GPS
    gps = extract_gps(exif_data)
    if gps and gps.get("latitude") is not None:
        result["has_gps"] = True
        result["gps"] = gps

    # Timestamp
    dt = exif_data.get("DateTimeOriginal") or exif_data.get("DateTime")
    if dt:
        result["has_timestamp"] = True
        result["timestamp"] = str(dt)

    # Camera info (occasionally useful for understanding lens distortion / field of view)
    camera_info = {}
    for field in ["Make", "Model", "FocalLength", "FocalLengthIn35mmFilm"]:
        if field in exif_data:
            val = exif_data[field]
            try:
                camera_info[field] = float(val) if isinstance(val, (int, float)) else str(val)
            except (TypeError, ValueError):
                camera_info[field] = str(val)
    if camera_info:
        result["camera"] = camera_info

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python extract_exif.py <image_path>"}))
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(json.dumps({"error": f"File not found: {path}"}))
        sys.exit(1)

    data = extract_exif(path)
    print(json.dumps(data, indent=2))
