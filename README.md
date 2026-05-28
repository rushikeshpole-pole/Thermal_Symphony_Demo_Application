# DJI Thermal Symphony Demo

This project is a small web app for exploring DJI thermal JPEGs end to end:

- upload a DJI thermal JPEG
- inspect EXIF/XMP metadata
- click on the image to read temperature at a point
- draw polygon annotations and get min, max, and mean temperature

It is intentionally structured so it can later be used with OpenAI Symphony:

- clear setup and run commands
- documented architecture
- repo-local workflow guidance for agents
- narrow service boundaries around DJI SDK integration

## What makes this demo real

The backend uses DJI's official Thermal SDK command line utility to generate a `float32`
temperature raster from a radiometric JPEG. The visible JPEG is used only for display.
Temperature values come from the radiometric payload, not from the false-color palette.

## Current scope

- Supports DJI thermal JPEG upload and local analysis.
- Reads EXIF and DJI XMP metadata from the JPEG.
- Uses the DJI CLI shipped in the Thermal SDK for measurement extraction.
- Supports point lookup and polygon statistics.

## Requirements

- Python 3.10+
- Linux x64
- DJI Thermal SDK downloaded locally under `vendor/dji`

The repository includes a helper download script for the SDK:

```bash
./scripts/fetch_dji_sdk.sh
```

## Setup

```bash
cd /home/rushikesh/dji-thermal-symphony-demo
cp .env.example .env
make setup
```

## Run

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8010
```

Open:

```text
http://127.0.0.1:8010
```

## Tests

```bash
make test
```

## Notes for future GitHub repo setup

- Do not commit `vendor/dji/` unless you have reviewed DJI's license terms.
- Do not commit user upload data under `data/uploads/`.
- When this becomes a real GitHub repo, keep `WORKFLOW.md`, `ARCHITECTURE.md`, and `CONTRIBUTING.md`
  in the root so Symphony/Codex agents can orient quickly.

