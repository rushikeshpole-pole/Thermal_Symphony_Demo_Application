# Contributing

## Development rules

- Keep changes scoped to the issue being worked on.
- Do not replace the DJI SDK output with palette-derived fake temperatures.
- Treat temperature values as coming from the radiometric raster only.
- Preserve upload artifacts and manifests unless the task explicitly changes storage behavior.
- Add or update tests when changing coordinate mapping or stats calculations.

## Validation

Before considering work complete:

```bash
make test
```

For app behavior changes, also:

- upload one of the sample DJI JPEGs
- verify point lookup
- verify polygon min/max/mean

