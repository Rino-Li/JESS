# VC AGV Digital Twin Experiment Project

This project has two main parts:

1. `vc/`: collect, parse, save, visualize, and replay data from Visual Components.
2. `experiment/`: build fixed-slot packet traces and run offline digital-twin scheduling experiments.

## Directory Layout

- `vc/receive.py`: MQTT receiver for AGV poses and feeder/sink component counts.
- `vc/visualize_agv.py`: online AGV visualization.
- `vc/replay_raw_trace.py`: offline replay from collected raw trace.
- `experiment/build_slot_packets.py`: convert raw trace into fixed-slot packet traces.
- `experiment/run_aoi.py`: run AoI scheduling experiments.
- `experiment/schedulers/`: built-in and custom scheduler interfaces.
- `data/raw/`: raw logs collected from Visual Components.
- `data/processed/`: processed fixed-slot experiment traces.
- `assets/agv_icons/`: AGV icon images used by visualization.
- `docs/`: idea summaries and related-work notes.

## Common Commands

Collect VC data:

```powershell
uv run python -m vc.receive
```

Visualize live AGV states:

```powershell
uv run python -m vc.visualize_agv
```

Replay collected raw trace:

```powershell
uv run python -m vc.replay_raw_trace
```

Rebuild fixed-slot packets:

```powershell
uv run python -m experiment.build_slot_packets
```

Run an AoI experiment:

```powershell
uv run python -m experiment.run_aoi --scheduler max_aoi
```
