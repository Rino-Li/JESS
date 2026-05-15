# AoI Experiment Platform

This package runs offline AoI scheduling experiments on `data/processed/slot_packets_100ms.csv`.

## Run Built-in Schedulers

```powershell
uv run python -m experiment.run_aoi --scheduler max_aoi --output experiment_results/aoi/max_aoi
uv run python -m experiment.run_aoi --scheduler round_robin --output experiment_results/aoi/round_robin
uv run python -m experiment.run_aoi --scheduler random --seed 1 --output experiment_results/aoi/random
```

Use `--aoi-threshold-ms` to change the threshold used by AoI violation probability.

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
