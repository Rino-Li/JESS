import argparse
import json
from pathlib import Path

from .detector import run_collision_detection
from .models import CollisionConfig


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TRACE = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms.csv")
DEFAULT_METADATA = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms_metadata.json")
DEFAULT_OUTPUT_DIR = str(PROJECT_ROOT / "experiment_results" / "collision_truth")


def parse_args():
    parser = argparse.ArgumentParser(description="Detect AGV collision events from fixed-slot packet traces.")
    parser.add_argument("--trace", default=DEFAULT_TRACE, help="Path to slot packet CSV")
    parser.add_argument("--metadata", default=DEFAULT_METADATA, help="Path to slot packet metadata JSON")
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR, help="Directory for collision outputs")
    parser.add_argument("--agv-length-mm", type=float, default=1200.0)
    parser.add_argument("--agv-width-mm", type=float, default=700.0)
    parser.add_argument("--safety-margin-mm", type=float, default=100.0)
    parser.add_argument("--warning-distance-mm", type=float, default=1000.0)
    parser.add_argument("--merge-gap-slots", type=int, default=2)
    return parser.parse_args()


def main():
    args = parse_args()
    config = CollisionConfig(
        agv_length_mm=args.agv_length_mm,
        agv_width_mm=args.agv_width_mm,
        safety_margin_mm=args.safety_margin_mm,
        warning_distance_mm=args.warning_distance_mm,
        merge_gap_slots=args.merge_gap_slots,
    )
    summary = run_collision_detection(
        trace_path=args.trace,
        metadata_path=args.metadata,
        output_dir=args.output_dir,
        config=config,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
