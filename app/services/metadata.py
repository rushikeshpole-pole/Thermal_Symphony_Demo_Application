from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from PIL import ExifTags, Image


def _normalize_value(value: Any) -> Any:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if isinstance(value, (list, tuple)):
        return [_normalize_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _normalize_value(item) for key, item in value.items()}
    try:
        return float(value)
    except (TypeError, ValueError):
        return str(value)


def _parse_xmp_block(content: bytes) -> dict[str, Any]:
    start = content.find(b"<x:xmpmeta")
    end = content.find(b"</x:xmpmeta>")
    if start == -1 or end == -1:
        return {}

    xmp_bytes = content[start : end + len(b"</x:xmpmeta>")]
    root = ElementTree.fromstring(xmp_bytes)
    description = root.find(".//{http://www.w3.org/1999/02/22-rdf-syntax-ns#}Description")
    if description is None:
        return {}

    extracted: dict[str, Any] = {}
    for key, value in description.attrib.items():
        if "}" in key:
            key = key.split("}", 1)[1]
        extracted[key] = value
    return extracted


def extract_metadata(image_path: Path) -> dict[str, Any]:
    with image_path.open("rb") as handle:
        content = handle.read()

    with Image.open(image_path) as image:
        exif = image.getexif()
        width, height = image.size

    exif_data = {}
    for tag_id, value in exif.items():
        tag = ExifTags.TAGS.get(tag_id, str(tag_id))
        exif_data[tag] = _normalize_value(value)

    xmp = _parse_xmp_block(content)
    return {
        "display_dimensions": {"width": width, "height": height},
        "exif": exif_data,
        "xmp": xmp,
        "summary": {
            "make": exif_data.get("Make"),
            "model": exif_data.get("Model"),
            "captured_at": exif_data.get("DateTimeOriginal"),
            "palette": exif_data.get("ImageDescription"),
            "gps_latitude": xmp.get("GpsLatitude"),
            "gps_longitude": xmp.get("GpsLongitude"),
            "absolute_altitude": xmp.get("AbsoluteAltitude"),
            "relative_altitude": xmp.get("RelativeAltitude"),
            "gimbal_pitch_degree": xmp.get("GimbalPitchDegree"),
            "gimbal_yaw_degree": xmp.get("GimbalYawDegree"),
            "image_source": xmp.get("ImageSource"),
        },
    }
