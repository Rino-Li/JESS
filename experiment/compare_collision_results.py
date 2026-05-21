import argparse
import csv
import json
from pathlib import Path
from typing import Dict, List

import matplotlib.pyplot as plt
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT_ROOT = PROJECT_ROOT / "experiment_results" / "collision_eval"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "experiment_results" / "comparison"
DEFAULT_METHOD_ORDER = ["random", "round_robin", "max_aoi", "tv_pod_like", "delta_like"]
METHOD_LABELS = {
    "random": "Random",
    "round_robin": "Round Robin",
    "max_aoi": "Max AoI",
    "tv_pod_like": "TV-PoD-like",
    "delta_like": "DELTA-like",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Summarize and visualize collision timeliness and freshness results."
    )
    parser.add_argument(
        "--input-root",
        default=str(DEFAULT_INPUT_ROOT),
        help="Directory containing one subdirectory per scheduler.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help="Directory for comparison CSV files and figures.",
    )
    parser.add_argument(
        "--methods",
        nargs="+",
        default=DEFAULT_METHOD_ORDER,
        help="Schedulers to include in the comparison.",
    )
    parser.add_argument(
        "--figure-format",
        choices=["png", "pdf", "both"],
        default="png",
        help="Figure output format.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    input_root = Path(args.input_root)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = load_summary_rows(input_root, args.methods)
    if not rows:
        raise SystemExit(f"No summary files found under {input_root}")

    write_csv(output_dir / "comparison_summary.csv", rows)
    write_latex_table(output_dir / "comparison_table.tex", rows)
    plot_figures(output_dir, rows, args.figure_format)

    print(f"Wrote comparison files to: {output_dir}")
    print(f"Included methods: {', '.join(row['scheduler'] for row in rows)}")


def load_summary_rows(input_root: Path, methods: List[str]) -> List[dict]:
    rows = []
    for method in methods:
        summary_path = input_root / method / "collision_detection_summary.json"
        if not summary_path.exists():
            print(f"Skip missing summary: {summary_path}")
            continue
        with summary_path.open("r", encoding="utf-8") as file:
            summary = json.load(file)
        rows.append(flatten_summary(summary, method))
    return rows


def flatten_summary(summary: dict, method: str) -> dict:
    return {
        "scheduler": method,
        "label": METHOD_LABELS.get(method, method),
        "evaluated_slot_count": summary.get("evaluated_slot_count", ""),
        "truth_episode_count": summary.get("truth_episode_count", ""),
        "detected_episode_count": summary.get("detected_episode_count", ""),
        "detection_rate": summary.get("detection_rate", ""),
        "miss_rate": summary.get("miss_rate", ""),
        "mean_detection_delay_ms": summary.get("mean_detection_delay_ms", ""),
        "max_detection_delay_ms": summary.get("max_detection_delay_ms", ""),
        "early_detection_rate_3_slots": summary.get("early_detection_rate_3_slots", ""),
        "early_detection_rate_5_slots": summary.get("early_detection_rate_5_slots", ""),
        "early_detection_rate_10_slots": summary.get("early_detection_rate_10_slots", ""),
        "mean_pair_skew_slots_at_detection": summary.get("mean_pair_skew_slots_at_detection", ""),
        "mean_pair_max_age_slots_at_detection": summary.get("mean_pair_max_age_slots_at_detection", ""),
        "false_alarm_episode_count": summary.get("false_alarm_episode_count", ""),
        "false_alarm_slot_count": summary.get("false_alarm_slot_count", ""),
        "mean_aoi_ms": summary.get("mean_aoi_ms", ""),
        "max_aoi_ms": summary.get("max_aoi_ms", ""),
        "mean_peak_aoi_ms": summary.get("mean_peak_aoi_ms", ""),
        "aoi_violation_probability": summary.get("aoi_violation_probability", ""),
        "agv_mean_aoi_ms": summary.get("agv_mean_aoi_ms", ""),
        "agv_max_aoi_ms": summary.get("agv_max_aoi_ms", ""),
        "agv_aoi_violation_probability": summary.get("agv_aoi_violation_probability", ""),
        "total_communication_count": summary.get("total_communication_count", ""),
        "mean_total_communication_per_slot": summary.get("mean_total_communication_per_slot", ""),
    }


def write_csv(path: Path, rows: List[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_latex_table(path: Path, rows: List[dict]) -> None:
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\caption{Collision detection timeliness and freshness comparison.}",
        r"\label{tab:collision_comparison}",
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"Method & Detection Rate & Delay (ms) & Miss Rate & AGV AoI (ms) & Comm./slot \\",
        r"\midrule",
    ]
    for row in rows:
        lines.append(
            " & ".join(
                [
                    latex_escape(row["label"]),
                    percent(row["detection_rate"]),
                    number(row["mean_detection_delay_ms"], 1),
                    percent(row["miss_rate"]),
                    number(row["agv_mean_aoi_ms"], 1),
                    number(row["mean_total_communication_per_slot"], 2),
                ]
            )
            + r" \\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
    path.write_text("\n".join(lines), encoding="utf-8")


def plot_figures(output_dir: Path, rows: List[dict], figure_format: str) -> None:
    apply_plot_style()
    labels = [row["label"] for row in rows]

    plot_grouped_bars(
        output_dir=output_dir,
        name="collision_detection_rates",
        labels=labels,
        series={
            "Detection": values(rows, "detection_rate", scale=100.0),
            "Early@500ms": values(rows, "early_detection_rate_5_slots", scale=100.0),
            "Miss": values(rows, "miss_rate", scale=100.0),
        },
        ylabel="Episode ratio (%)",
        figure_format=figure_format,
    )
    plot_single_bars(
        output_dir=output_dir,
        name="collision_detection_delay",
        labels=labels,
        values_list=values(rows, "mean_detection_delay_ms"),
        ylabel="Mean detection delay (ms)",
        figure_format=figure_format,
    )
    plot_single_bars(
        output_dir=output_dir,
        name="agv_mean_aoi",
        labels=labels,
        values_list=values(rows, "agv_mean_aoi_ms"),
        ylabel="AGV mean AoI (ms)",
        figure_format=figure_format,
    )
    plot_grouped_bars(
        output_dir=output_dir,
        name="freshness_tradeoff",
        labels=labels,
        series={
            "All-device AoI": values(rows, "mean_aoi_ms"),
            "AGV AoI": values(rows, "agv_mean_aoi_ms"),
        },
        ylabel="Mean AoI (ms)",
        figure_format=figure_format,
    )
    plot_single_bars(
        output_dir=output_dir,
        name="communication_overhead",
        labels=labels,
        values_list=values(rows, "mean_total_communication_per_slot"),
        ylabel="Communication count per slot",
        figure_format=figure_format,
    )


def apply_plot_style() -> None:
    plt.rcParams.update(
        {
            "font.size": 10,
            "font.family": "serif",
            "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
            "axes.labelsize": 10,
            "axes.titlesize": 11,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.fontsize": 9,
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.05,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
        }
    )


def plot_grouped_bars(
    output_dir: Path,
    name: str,
    labels: List[str],
    series: Dict[str, List[float]],
    ylabel: str,
    figure_format: str,
) -> None:
    x = np.arange(len(labels))
    width = 0.8 / len(series)
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for index, (series_name, series_values) in enumerate(series.items()):
        offset = (index - (len(series) - 1) / 2) * width
        ax.bar(x + offset, series_values, width, label=series_name)
    ax.set_ylabel(ylabel)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.legend(frameon=False)
    save_figure(fig, output_dir, name, figure_format)


def plot_single_bars(
    output_dir: Path,
    name: str,
    labels: List[str],
    values_list: List[float],
    ylabel: str,
    figure_format: str,
) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    bars = ax.bar(labels, values_list)
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", rotation=20)
    for bar, value in zip(bars, values_list):
        if np.isnan(value):
            continue
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.1f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    save_figure(fig, output_dir, name, figure_format)


def save_figure(fig, output_dir: Path, name: str, figure_format: str) -> None:
    formats = ["png", "pdf"] if figure_format == "both" else [figure_format]
    for fmt in formats:
        fig.savefig(output_dir / f"{name}.{fmt}")
    plt.close(fig)


def values(rows: List[dict], key: str, scale: float = 1.0) -> List[float]:
    return [to_float(row.get(key)) * scale for row in rows]


def to_float(value) -> float:
    if value in ("", None):
        return float("nan")
    return float(value)


def number(value, digits: int) -> str:
    if value in ("", None):
        return "--"
    return f"{float(value):.{digits}f}"


def percent(value) -> str:
    if value in ("", None):
        return "--"
    return f"{float(value) * 100.0:.1f}\\%"


def latex_escape(value: str) -> str:
    return value.replace("_", r"\_")


if __name__ == "__main__":
    main()
