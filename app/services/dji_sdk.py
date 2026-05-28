from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from app.config import DJI_LINUX_BIN


class DjiSdkUnavailableError(RuntimeError):
    pass


class DjiThermalSdk:
    def __init__(self, bin_root: Path | None = None) -> None:
        self.bin_root = (bin_root or DJI_LINUX_BIN).resolve()
        self.executable = self.bin_root / "dji_irp"

    def _ensure_available(self) -> None:
        if not self.executable.exists():
            raise DjiSdkUnavailableError(
                f"DJI SDK executable is missing: {self.executable}. Run scripts/fetch_dji_sdk.sh first."
            )

    def measure(self, image_path: Path) -> tuple[np.ndarray, int, int]:
        self._ensure_available()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "measure_float.raw"
            env = os.environ.copy()
            env["LD_LIBRARY_PATH"] = str(self.bin_root)
            command = [
                str(self.executable),
                "-s",
                str(image_path),
                "-a",
                "measure",
                "-o",
                str(output_path),
                "--measurefmt",
                "float32",
            ]
            result = subprocess.run(
                command,
                cwd=self.bin_root,
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )

            width_match = re.search(r"image\s+width\s+:\s+(\d+)", result.stdout)
            height_match = re.search(r"image height\s+:\s+(\d+)", result.stdout)
            if not width_match or not height_match:
                raise RuntimeError(f"Could not read thermal dimensions from DJI output:\n{result.stdout}")

            width = int(width_match.group(1))
            height = int(height_match.group(1))
            raster = np.fromfile(output_path, dtype="<f4")
            expected = width * height
            if raster.size != expected:
                raise RuntimeError(f"Unexpected raster size {raster.size}; expected {expected}")
            return raster.reshape((height, width)), width, height

