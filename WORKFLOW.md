---
project:
  name: dji-thermal-symphony-demo
  focus: >
    A Symphony-friendly demo web app for DJI thermal JPEG analysis with real radiometric
    temperature lookup and polygon statistics.
checks:
  required:
    - make test
repo_rules:
  avoid_unrelated_refactors: true
  preserve_vendor_boundary: true
  keep_docs_current: true
---

# Agent Workflow

You are working on a demo repo intended for later use with OpenAI Symphony.

## Primary goals

1. Keep the app working end to end for DJI thermal JPEG analysis.
2. Keep the repository easy for future agents to understand.
3. Prefer small, testable edits over broad rewrites.

## Required reading order

1. `README.md`
2. `ARCHITECTURE.md`
3. `CONTRIBUTING.md`
4. Relevant code under `app/services/`

## Important constraints

- Temperatures must come from DJI radiometric extraction, not from display colors.
- The visible JPEG and the thermal raster can have different dimensions.
- Any coordinate work must respect display-to-thermal scaling.
- Keep DJI SDK integration behind service boundaries.
- If the DJI SDK is missing, fail clearly and document the blocker.

## Completion standard

Before finishing:

- run `make test`
- describe any manual validation performed
- mention any assumptions about DJI SDK availability or sample image format

