# Backlog Seeds

These are good first issues when you create the Linear project for Symphony evaluation.

## Suggested initial issues

1. Add annotation persistence per upload.
2. Show hottest and coldest point markers automatically after upload.
3. Add rectangle annotation mode alongside polygon mode.
4. Export point and polygon measurements as JSON.
5. Add upload gallery with recent analyses.
6. Improve metadata formatting for EXIF and DJI XMP fields.
7. Add measurement parameter controls for emissivity, ambient temperature, and distance.
8. Add backend cache invalidation for deleted uploads.
9. Add API integration tests for upload, point, and polygon endpoints.
10. Add error banner when DJI SDK is missing or incompatible.

## Example issue format

Title: Add rectangle annotation mode

Description:
Users should be able to drag a rectangle on top of the thermal image and get min, max, and mean
temperature for the enclosed area.

Acceptance Criteria:
- Dragging on the image creates a rectangle annotation.
- Rectangle stats are computed from the thermal raster, not the display palette.
- Existing point mode and polygon mode still work.
- Add tests for coordinate mapping and rectangle stats.

Validation:
- Run `make test`
- Upload a DJI thermal JPEG
- Draw a rectangle and verify stats are returned
