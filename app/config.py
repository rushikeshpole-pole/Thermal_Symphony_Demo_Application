from __future__ import annotations

import os
from pathlib import Path


def _env_path(name: str, default: str) -> Path:
    return Path(os.environ.get(name, default)).expanduser().resolve()


APP_ROOT = Path(__file__).resolve().parent.parent
UPLOAD_ROOT = _env_path("THERMAL_DEMO_UPLOAD_ROOT", str(APP_ROOT / "data" / "uploads"))
DJI_SDK_ROOT = _env_path("DJI_SDK_ROOT", str(APP_ROOT / "vendor" / "dji"))
DJI_LINUX_BIN = DJI_SDK_ROOT / "utility" / "bin" / "linux" / "release_x64"

