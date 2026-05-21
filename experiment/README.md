# AoI Experiment Platform

This package runs offline AoI scheduling experiments on `data/processed/slot_packets_100ms.csv`.

## Run Built-in Schedulers

```powershell
uv run python -m experiment.run_aoi --scheduler max_aoi --output experiment_results/aoi/max_aoi
uv run python -m experiment.run_aoi --scheduler round_robin --output experiment_results/aoi/round_robin
uv run python -m experiment.run_aoi --scheduler random --seed 1 --output experiment_results/aoi/random
uv run python -m experiment.run_aoi --scheduler tv_pod_like --seed 1 --output experiment_results/aoi/tv_pod_like
uv run python -m experiment.run_aoi --scheduler delta_like --output experiment_results/aoi/delta_like
```

Use `--aoi-threshold-ms` to change the threshold used by AoI violation probability.

Built-in schedulers:

- `random`: randomly selects one device per slot.
- `round_robin`: cycles through devices in metadata order.
- `max_aoi`: selects the device with the largest pre-slot AoI.
- `tv_pod_like`: samples `TV_POD_D` devices and prefers sampled devices with VAoI at least `TV_POD_GAMMA`; defaults are `TV_POD_D=3`, `TV_POD_GAMMA=1`.
- `delta_like`: prioritizes devices whose semantic AoII exceeds `DELTA_AOII_THRESHOLD`; defaults are `DELTA_AOII_THRESHOLD=500.0`, `DELTA_YAW_WEIGHT_MM_PER_DEG=5.0`.

## Output Files

- `slot_metrics.csv`: one row per slot with selected packet, average AoI, max AoI, selected peak AoI, AoI violation ratio, and communication counts.
- `device_aoi.csv`: one row per device per slot with device AoI, violation flag, selected flag, and selected-device peak AoI.
- `summary.json`: aggregate metrics, including average AoI, peak AoI, AoI violation probability, and communication overhead.

## Add a New Scheduler

Create a class that inherits `experiment.schedulers.base.Scheduler`.

```python
from experiment.schedulers.base import Scheduler


class MyScheduler(Scheduler):
    def select(self, slot, twin):
        candidates = self.ordered_candidates(slot)
        pre_slot_aoi = twin.pre_slot_aoi_by_device(slot.slot_start_unix)
        return max(candidates, key=lambda packet: pre_slot_aoi[packet.device_id])

    def reporting_overhead_count(self, slot, twin, selected_packet):
        return 0
```

Then run it with `module:Class`:

```powershell
uv run python -m experiment.run_aoi --scheduler experiment.schedulers.my_scheduler:MyScheduler
```

The platform handles trace loading, DT update, AoI calculation, metric export, and summary generation.

## Collision Detection

The collision module reads fixed-slot packet traces and exports truth-side AGV risk events.

```powershell
uv run python -m experiment.collision.run_detection --output-dir experiment_results/collision_truth
```

It writes `slot_collision_events.csv`, `collision_episodes.csv`, and `collision_summary.json`.

## Collision Timeliness Evaluation

Run a scheduler through the DT replay loop and compare DT-side collision discovery against truth-side collision episodes.

```powershell
uv run python -m experiment.collision.run_evaluation --scheduler max_aoi --output-dir experiment_results/collision_eval/max_aoi
uv run python -m experiment.collision.run_evaluation --scheduler tv_pod_like --seed 1 --output-dir experiment_results/collision_eval/tv_pod_like
uv run python -m experiment.collision.run_evaluation --scheduler delta_like --output-dir experiment_results/collision_eval/delta_like
```

Key parameters:

- `--freshness-k-slots`: requires both AGVs in a detected pair to be fresh enough; default is `2`.
- `--early-deadline-slots`: deadlines used for early detection rates; default is `3 5 10`.
- `--start-slot` and `--end-slot`: evaluate a subset of the trace.

Outputs include `dt_collision_events.csv`, `dt_collision_episodes.csv`, `episode_detection_metrics.csv`, `false_alarm_episodes.csv`, `pair_state_timeseries.csv`, and `collision_detection_summary.json`.

The same run also exports freshness metrics:

- `freshness_slot_metrics.csv`: per-slot average AoI, max AoI, peak AoI, AoI violation ratio, and AGV-only AoI metrics.
- `freshness_device_aoi.csv`: per-slot per-device AoI, selected flag, peak AoI for the selected packet, and violation flag.
- `collision_detection_summary.json`: includes both collision metrics and freshness metrics such as `mean_aoi_ms`, `max_aoi_ms`, `aoi_violation_probability`, `agv_mean_aoi_ms`, and `agv_aoi_violation_probability`.

## Compare Schedulers

After running `run_evaluation` for multiple schedulers, summarize results and generate figures:

```powershell
uv run python -m experiment.compare_collision_results --input-root experiment_results/collision_eval --output-dir experiment_results/comparison --figure-format png
```

For quick smoke-test outputs:

```powershell
uv run python -m experiment.compare_collision_results --input-root experiment_results/collision_eval_smoke --output-dir experiment_results/comparison_smoke --figure-format png
```

Outputs include `comparison_summary.csv`, `comparison_table.tex`, and figures for detection rate, detection delay, freshness tradeoff, AGV mean AoI, and communication overhead.

You can also run all built-in baselines and generate the comparison in one command:

```powershell
uv run python -m experiment.run_collision_suite --output-root experiment_results/collision_eval --comparison-output experiment_results/comparison --figure-format png
```
