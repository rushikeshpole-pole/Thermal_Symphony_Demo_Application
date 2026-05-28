from __future__ import annotations

import shutil
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.services.analysis import map_display_to_thermal, point_temperature, polygon_stats
from app.services.dji_sdk import DjiSdkUnavailableError, DjiThermalSdk
from app.services.metadata import extract_metadata
from app.services.storage import UploadStore

app = FastAPI(title="DJI Thermal Symphony Demo")
store = UploadStore()
sdk = DjiThermalSdk()


class PointRequest(BaseModel):
    x: float
    y: float


class PolygonPoint(BaseModel):
    x: float
    y: float


class PolygonRequest(BaseModel):
    points: list[PolygonPoint]


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}


@app.post("/api/uploads")
async def create_upload(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith((".jpg", ".jpeg")):
        raise HTTPException(status_code=400, detail="Only JPEG uploads are supported")

    record = store.create(file.filename)
    with record.image_path.open("wb") as handle:
        shutil.copyfileobj(file.file, handle)

    metadata = extract_metadata(record.image_path)
    try:
        temperatures, thermal_width, thermal_height = sdk.measure(record.image_path)
    except DjiSdkUnavailableError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"DJI measurement failed: {exc}") from exc

    store.save_temperatures(record, temperatures)
    store.save_metadata(record, metadata)
    manifest = {
        "upload_id": record.upload_id,
        "filename": record.image_path.name,
        "display_width": metadata["display_dimensions"]["width"],
        "display_height": metadata["display_dimensions"]["height"],
        "thermal_width": thermal_width,
        "thermal_height": thermal_height,
        "image_url": f"/api/uploads/{record.upload_id}/image",
        "temperature_summary": {
            "min": float(temperatures.min()),
            "max": float(temperatures.max()),
            "mean": float(temperatures.mean()),
        },
    }
    store.save_manifest(record, manifest)
    return {**manifest, "metadata": metadata}


@app.get("/api/uploads/{upload_id}")
def get_upload(upload_id: str) -> dict:
    try:
        record = store.get(upload_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Upload not found") from exc

    manifest = store.load_manifest(record)
    metadata = store.load_metadata(record)
    return {**manifest, "metadata": metadata}


@app.get("/api/uploads/{upload_id}/image")
def get_upload_image(upload_id: str) -> FileResponse:
    try:
        record = store.get(upload_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Upload not found") from exc
    return FileResponse(record.image_path)


@app.post("/api/uploads/{upload_id}/point")
def get_point_temperature(upload_id: str, request: PointRequest) -> dict:
    try:
        record = store.get(upload_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Upload not found") from exc

    manifest = store.load_manifest(record)
    temperatures = store.load_temperatures(record)
    mapped = map_display_to_thermal(
        request.x,
        request.y,
        manifest["display_width"],
        manifest["display_height"],
        manifest["thermal_width"],
        manifest["thermal_height"],
    )
    temperature = point_temperature(temperatures, mapped)
    return {
        "temperature": temperature,
        "display_point": {"x": request.x, "y": request.y},
        "thermal_point": {"x": mapped.thermal_x, "y": mapped.thermal_y},
    }


@app.post("/api/uploads/{upload_id}/polygon")
def get_polygon_stats(upload_id: str, request: PolygonRequest) -> dict:
    if len(request.points) < 3:
        raise HTTPException(status_code=400, detail="Polygon requires at least 3 points")

    try:
        record = store.get(upload_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Upload not found") from exc

    manifest = store.load_manifest(record)
    temperatures = store.load_temperatures(record)
    thermal_polygon = []
    for point in request.points:
        mapped = map_display_to_thermal(
            point.x,
            point.y,
            manifest["display_width"],
            manifest["display_height"],
            manifest["thermal_width"],
            manifest["thermal_height"],
        )
        thermal_polygon.append((mapped.thermal_x, mapped.thermal_y))

    try:
        stats = polygon_stats(temperatures, thermal_polygon)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return stats


@app.get("/")
def root() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")


app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

