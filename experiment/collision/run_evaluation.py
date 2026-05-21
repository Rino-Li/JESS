import argparse
import json
from pathlib import Path

from .evaluate import run_collision_evaluation
from .models import CollisionConfig


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TRACE = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms.csv")
DEFAULT_METADATA = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms_metadata.json")
DEFAULT_OUTPUT_ROOT = PROJECT_ROOT / "experiment_results" / "collision_eval"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Evaluate DT-side AGV collision detection timeliness under a scheduler."
    )
    parser.add_argument("--trace", default=DEFAULT_TRACE, help="Path to slot packet CSV")
    parser.add_argument("--metadata", default=DEFAULT_METADATA, help="Path to slot packet metadata JSON")
    parser.add_argument("--scheduler", default="max_aoi", help="Scheduler name or custom module:Class")
    parser.add_argument("--seed", type=int, default=1, help="Random seed for stochastic schedulers")
    parser.add_argument("--start-slot", type=int, default=1, help="First evaluated slot")
    parser.add_argument("--end-slot", type=int, default=None, help="Last evaluated slot, inclusive")
    parser.add_argument("--output-dir", default=None, help="Output directory")
    parser.add_argument("--freshness-k-slots", type=int, default=2)
    parser.add_argument("--early-deadline-slots", type=int, nargs="+", default=[3, 5, 10])
    parser.add_argument(
        "--aoi-threshold-ms",
        type=float,
        default=1000.0,
        help="Threshold for AoI violation probability",
    )
    parser.add_argument("--agv-length-mm", type=float, default=1200.0)
    parser.add_argument("--agv-width-mm", type=float, default=700.0)
    parser.add_argument("--safety-margin-mm", type=float, default=100.0)
    parser.add_argument("--warning-distance-mm", type=float, default=1000.0)
    parser.add_argument("--merge-gap-slots", type=int, default=2)
    return parser.parse_args()


def main():
    args = parse_args()
    output_dir = args.output_dir or str(DEFAULT_OUTPUT_ROOT / args.scheduler)
    collision_config = CollisionConfig(
        agv_length_mm=args.agv_length_mm,
        agv_width_mm=args.agv_width_mm,
        safety_margin_mm=args.safety_margin_mm,
        warning_distance_mm=args.warning_distance_mm,
        merge_gap_slots=args.merge_gap_slots,
    )
    summary = run_collision_evaluation(
        trace_path=args.trace,
        metadata_path=args.metadata,
        output_dir=output_dir,
        scheduler_name=args.scheduler,
        seed=args.seed,
        start_slot=args.start_slot,
        end_slot=args.end_slot,
        collision_config=collision_config,
        freshness_k_slots=args.freshness_k_slots,
        early_deadline_slots=args.early_deadline_slots,
        aoi_threshold_ms=args.aoi_threshold_ms,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
