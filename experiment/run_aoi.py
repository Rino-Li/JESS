import argparse
import json
from pathlib import Path

from .models import SimulationConfig
from .simulator import run_simulation


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRACE = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms.csv")
DEFAULT_METADATA = str(PROJECT_ROOT / "data" / "processed" / "slot_packets_100ms_metadata.json")
DEFAULT_OUTPUT_ROOT = PROJECT_ROOT / "experiment_results" / "aoi"


def parse_args():
    parser = argparse.ArgumentParser(description="Run the basic AoI digital-twin simulation.")
    parser.add_argument(
        "--trace",
        default=DEFAULT_TRACE,
        help="Path to fixed-slot packet trace CSV",
    )
    parser.add_argument(
        "--metadata",
        default=DEFAULT_METADATA,
        help="Path to packet trace metadata JSON",
    )
    parser.add_argument(
        "--scheduler",
        default="max_aoi",
        help=(
            "Scheduler to evaluate: round_robin, random, max_aoi, tv_pod_like, "
            "delta_like, or custom module:Class"
        ),
    )
    parser.add_argument("--seed", type=int, default=1, help="Random seed for stochastic schedulers")
    parser.add_argument("--start-slot", type=int, default=1, help="First evaluated slot")
    parser.add_argument("--end-slot", type=int, default=None, help="Last evaluated slot, inclusive")
    parser.add_argument(
        "--aoi-threshold-ms",
        type=float,
        default=1000.0,
        help="Threshold for AoI violation probability",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output directory. Defaults to experiment_results/aoi/<scheduler>",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    output_dir = args.output or str(DEFAULT_OUTPUT_ROOT / args.scheduler)
    config = SimulationConfig(
        trace_path=args.trace,
        metadata_path=args.metadata,
        scheduler_name=args.scheduler,
        output_dir=output_dir,
        seed=args.seed,
        start_slot=args.start_slot,
        end_slot=args.end_slot,
        aoi_threshold_ms=args.aoi_threshold_ms,
    )
    summary = run_simulation(config)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
