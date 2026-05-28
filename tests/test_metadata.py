from pathlib import Path

from app.services.metadata import extract_metadata


def test_extract_metadata_reads_dji_sample() -> None:
    sample = Path("/home/rushikesh/Downloads/DJI_20260506103244_0004_T.jpeg")
    metadata = extract_metadata(sample)
    assert metadata["summary"]["make"] == "DJI"
    assert metadata["summary"]["model"] == "M4TD"
    assert metadata["summary"]["image_source"] == "InfraredCamera"
