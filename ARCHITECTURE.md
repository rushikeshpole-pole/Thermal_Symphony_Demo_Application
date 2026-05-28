# Architecture

## Overview

The app is a single FastAPI service that serves both:

- JSON endpoints for thermal analysis
- a static browser UI for upload and image interaction

The system is split into a few narrow parts:

1. `DjiThermalSdk`
   Runs DJI's official `dji_irp` executable and converts its `float32` raw output into a
   temperature matrix.

2. `MetadataExtractor`
   Reads EXIF and DJI XMP metadata directly from the JPEG.

3. `AnalysisService`
   Maps display coordinates to thermal coordinates and computes point/polygon statistics.

4. `UploadStore`
   Persists the original upload and derived artifacts in a per-upload directory.

## Data flow

1. User uploads a DJI thermal JPEG.
2. Server saves it in `data/uploads/<upload-id>/`.
3. DJI SDK generates a `float32` raw raster.
4. The raw raster is loaded into a NumPy array.
5. Metadata is extracted from EXIF/XMP.
6. Manifest and cached thermal data are saved.
7. Frontend requests point temperatures and polygon stats over HTTP.

## Why use the DJI CLI first

The SDK already ships with Linux binaries that can output measured temperature rasters.
Using the CLI gives us:

- real radiometric extraction now
- less native binding work up front
- a stable seam if we later replace it with direct `libdirp.so` calls

## Coordinate model

- Display image: browser-facing JPEG dimensions, typically `1280x1024`
- Thermal raster: SDK-facing thermal dimensions, often `640x512`

The app always converts browser coordinates to thermal coordinates before reading temperatures.

## Symphony fit

This repo is designed for agent orchestration:

- responsibilities are separated cleanly
- docs explain expected behavior
- tasks can target UI, metadata, SDK integration, analysis, or tests independently
- project files are small and discoverable

