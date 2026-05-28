from __future__ import annotations

import json
import uuid
from pathlib import Path

import numpy as np

from app.config import UPLOAD_ROOT
from app.models import UploadRecord


class UploadStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or UPLOAD_ROOT).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def create(self, filename: str) -> UploadRecord:
        upload_id = uuid.uuid4().hex[:12]
        upload_root = self.root / upload_id
        upload_root.mkdir(parents=True, exist_ok=False)
        image_path = upload_root / filename
        thermal_path = upload_root / "temperatures.npy"
        metadata_path = upload_root / "metadata.json"
        manifest_path = upload_root / "manifest.json"
        return UploadRecord(upload_id, upload_root, image_path, thermal_path, metadata_path, manifest_path)

    def get(self, upload_id: str) -> UploadRecord:
        upload_root = self.root / upload_id
        if not upload_root.exists():
            raise FileNotFoundError(upload_id)
        images = [path for path in upload_root.iterdir() if path.suffix.lower() in {".jpg", ".jpeg"}]
        if not images:
            raise FileNotFoundError(f"No image for upload {upload_id}")
        image_path = images[0]
        return UploadRecord(
            upload_id=upload_id,
            root=upload_root,
            image_path=image_path,
            thermal_path=upload_root / "temperatures.npy",
            metadata_path=upload_root / "metadata.json",
            manifest_path=upload_root / "manifest.json",
        )

    @staticmethod
    def save_temperatures(record: UploadRecord, temperatures: np.ndarray) -> None:
        np.save(record.thermal_path, temperatures)

    @staticmethod
    def load_temperatures(record: UploadRecord) -> np.ndarray:
        return np.load(record.thermal_path)

    @staticmethod
    def save_metadata(record: UploadRecord, metadata: dict) -> None:
        record.metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    @staticmethod
    def load_metadata(record: UploadRecord) -> dict:
        return json.loads(record.metadata_path.read_text(encoding="utf-8"))

    @staticmethod
    def save_manifest(record: UploadRecord, manifest: dict) -> None:
        record.manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    @staticmethod
    def load_manifest(record: UploadRecord) -> dict:
        return json.loads(record.manifest_path.read_text(encoding="utf-8"))

