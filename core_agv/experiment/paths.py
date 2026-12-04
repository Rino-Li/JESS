"""Defaults are local to this standalone core folder."""
from pathlib import Path
from typing import Tuple


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def default_trace_paths() -> Tuple[str, str]:
    """Prefer captured/processed data; otherwise run the bundled short example."""
    processed = PROJECT_ROOT / "data" / "processed"
    trace_name = "slot_packets_100ms.csv"
    metadata_name = "slot_packets_100ms_metadata.json"
    if (processed / trace_name).is_file() and (processed / metadata_name).is_file():
        directory = processed
    else:
        directory = PROJECT_ROOT / "data" / "example"
    return str(directory / trace_name), str(directory / metadata_name)
