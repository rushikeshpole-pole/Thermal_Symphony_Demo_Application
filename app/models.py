from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class UploadRecord:
    upload_id: str
    root: Path
    image_path: Path
    thermal_path: Path
    metadata_path: Path
    manifest_path: Path


@dataclass
class ThermalAnalysis:
    display_width: int
    display_height: int
    thermal_width: int
    thermal_height: int
    temperatures: np.ndarray
    metadata: dict

