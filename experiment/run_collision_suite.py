import argparse
import json
from pathlib import Path

from .collision.models import CollisionConfig
from .collision.evaluate import run_collision_evaluation
from .compare_collision_results import main as compare_main


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRACE = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms.csv")
DEFAULT_METADATA = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms_metadata.json")
DEFAULT_OUTPUT_ROOT = PROJECT_ROOT / "experiment_results" / "collision_eval"
DEFAULT_COMPARISON_DIR = PROJECT_ROOT / "experiment_results" / "comparison"
DEFAULT_METHODS = ["random", "round_robin", "max_aoi", "tv_pod_like", "delta_like"]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run collision evaluation for multiple schedulers and summarize results."
    )
    parser.add_argument("--trace", default=DEFAULT_TRACE)
    parser.add_argument("--metadata", default=DEFAULT_METADATA)
    parser.add_argument("--methods", nargs="+", default=DEFAULT_METHODS)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--start-slot", type=int, default=1)
    parser.add_argument("--end-slot", type=int, default=None)
    parser.add_argument("--output-root", default=str(DEFAULT_OUTPUT_ROOT))
    parser.add_argument("--comparison-output", default=str(DEFAULT_COMPARISON_DIR))
    parser.add_argument("--figure-format", choices=["png", "pdf", "both"], default="png")
    parser.add_argument("--freshness-k-slots", type=int, default=2)
    parser.add_argument("--early-deadline-slots", type=int, nargs="+", default=[3, 5, 10])
    parser.add_argument("--aoi-threshold-ms", type=float, default=1000.0)
    parser.add_argument("--agv-length-mm", type=float, default=1200.0)
    parser.add_argument("--agv-width-mm", type=float, default=700.0)
    parser.add_argument("--safety-margin-mm", type=float, default=100.0)
    parser.add_argument("--warning-distance-mm", type=float, default=1000.0)
    parser.add_argument("--merge-gap-slots", type=int, default=2)
    return parser.parse_args()


def main():
    args = parse_args()
    collision_config = CollisionConfig(
        agv_length_mm=args.agv_length_mm,
        agv_width_mm=args.agv_width_mm,
        safety_margin_mm=args.safety_margin_mm,
        warning_distance_mm=args.warning_distance_mm,
        merge_gap_slots=args.merge_gap_slots,
    )

    summaries = {}
    for method in args.methods:
        output_dir = str(Path(args.output_root) / method)
        print(f"Running {method} -> {output_dir}")
        summaries[method] = run_collision_evaluation(
            trace_path=args.trace,
            metadata_path=args.metadata,
            output_dir=output_dir,
            scheduler_name=method,
            seed=args.seed,
            start_slot=args.start_slot,
            end_slot=args.end_slot,
            collision_config=collision_config,
            freshness_k_slots=args.freshness_k_slots,
            early_deadline_slots=args.early_deadline_slots,
            aoi_threshold_ms=args.aoi_threshold_ms,
        )

    run_comparison(
        input_root=args.output_root,
        output_dir=args.comparison_output,
        methods=args.methods,
        figure_format=args.figure_format,
    )
    print(json.dumps({method: compact_summary(summary) for method, summary in summaries.items()}, indent=2))


def run_comparison(input_root: str, output_dir: str, methods, figure_format: str) -> None:
    import sys

    previous_argv = sys.argv
    sys.argv = [
        "compare_collision_results",
        "--input-root",
        input_root,
        "--output-dir",
        output_dir,
        "--figure-format",
        figure_format,
        "--methods",
        *methods,
    ]
    try:
        compare_main()
    finally:
        sys.argv = previous_argv


def compact_summary(summary: dict) -> dict:
    keys = [
        "detection_rate",
        "mean_detection_delay_ms",
        "miss_rate",
        "agv_mean_aoi_ms",
        "mean_aoi_ms",
        "mean_total_communication_per_slot",
    ]
    return {key: summary.get(key) for key in keys}


if __name__ == "__main__":
    main()
