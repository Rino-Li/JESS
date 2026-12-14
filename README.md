# JESS: Belief-based Distributed Scheduling for Joint-State Reliability in Industrial Digital Twins

Reference implementation of **JESS** (Joint-State rEliability aware diStributed Scheduling), a cloud–edge scheduling mechanism for collaborative digital twins (DTs) that share a constrained uplink.

## Abstract

> Industrial Digital Twins (DT) rely on continuous state updates of devices over resource-constrained channels. Existing studies adopt single-device update policies to optimize transmission. However, in industrial scenarios, some devices jointly serve the same process, and the DT consumes their states as a joint state to evolve. Updating them independently may assemble a joint state from both fresh and stale states, making it unreliable and eventually leading to incorrect evolution if it is not resolved in time. We therefore propose Joint-State rEliability aware diStributed Scheduling (JESS), which extends the update objective from the single update interval to the duration of joint state unreliability. Since neither the DT nor any device can observe the current states of others, this duration cannot be optimized directly, and JESS instead constructs an upper bound that is proved to dominate it. This upper bound is approached through an edge-cloud mechanism, where the DT broadcasts a price reflecting the contention load, and each device evaluates its update benefit through update beliefs about collaborating devices and decides whether to contend. Experiments in an industrial multi-AGV scenario demonstrate that, under heavy contention, JESS shortens the duration of joint-state unreliability by 9.1% over the strongest baseline.

## Repository overview

This repository accompanies the paper above and contains:

| Path | Contents |
|---|---|
| `core_agv/` | **Standalone reference implementation of JESS.** Self-contained; does not import from the parent project. |
| `experiment/` | Original offline experimental platform (baselines, batch runners, comparison/plotting utilities). Research code kept for reference. |
| `vc/` | MQTT collection, live visualization and raw-trace replay for the Visual Components scenario. |
| `docs/` | Metric summaries and experiment notes. |
| `assets/` | AGV icons used by the visualizer. |

The algorithm itself lives in `core_agv/` and is the recommended entry point. Data sets are **not** included in this repository.

## Requirements

| Item | Requirement | Notes |
|---|---|---|
| Python | **>= 3.9** | Verified on 3.9 and 3.14 |
| Core algorithm | **Standard library only** | JESS and the collision evaluator need no third-party packages |
| MQTT collection (optional) | `paho-mqtt >= 2.1.0` | Only needed by `vc/receive.py` |

JESS uses only `argparse`, `csv`, `json`, `math`, `random`, `statistics`, `itertools`, `collections`, `pathlib` and `typing`. A clean Python installation is sufficient to run the scheduler.

## Installation

Running the core algorithm requires no installation:

```bash
cd core_agv
python -m experiment.dist_sim --help
```

For the optional data-collection module:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r core_agv/requirements.txt
```

Alternatively, with `uv` (configuration files are provided at the repository root):

```bash
uv sync
uv run python -m experiment.dist_sim --help
```

## Data preparation

JESS consumes a fixed-slot packet trace plus matching metadata. Provide:

1. `slot_packets_100ms.csv` — per-slot packets for every device;
2. `slot_packets_100ms_metadata.json` — must contain a `device_ids` list.

Required CSV columns:

```
packet_id, slot_index, slot_start_unix, slot_end_unix, slot_elapsed_ms,
slot_size_ms, topic, device_id, device_type, message_type,
correlation_group, source_timestamp_unix, source_age_ms,
observed_in_slot, initial_backfill, payload_json,
x_mm, y_mm, z_mm, yaw_deg, component_count
```

`observed_in_slot` and `initial_backfill` are `0` / `1`; pose and count fields may be empty.

Default lookup order is `core_agv/data/processed/`, then `core_agv/data/example/`. When neither exists, pass `--trace` and `--metadata` explicitly.

## Running JESS

```bash
cd core_agv

python -m experiment.dist_sim \
  --trace /path/to/slot_packets_100ms.csv \
  --metadata /path/to/slot_packets_100ms_metadata.json
```

### Reproducing the paper configuration

The command-line defaults are tuned for general use; the paper (Table I) uses the values below. Pass them explicitly to reproduce the reported experiments:

```bash
python -m experiment.dist_sim \
  --trace /path/to/slot_packets_100ms.csv \
  --metadata /path/to/slot_packets_100ms_metadata.json \
  --rescue-value 1 \
  --preventive-kappa 0.02 \
  --cw-rho 8 \
  --price-eta 0.02 \
  --price-window 50 \
  --target-contention 2 \
  --cw0 32 \
  --cw-min 4 \
  --active-risk-distance-mm 5000
```

Correspondence with the paper's notation:

| Paper | CLI flag | Paper value | Code default |
|---|---|---:|---:|
| `V_th` (recovery value) | `--rescue-value` | 1 | 1000 |
| `κ` (excess-load weight) | `--preventive-kappa` | 0.02 | 1.0 |
| `ρ` (priority differentiation) | `--cw-rho` | 8 | 1.0 |
| `η` (price step size) | `--price-eta` | 0.02 | 0.05 |
| `M` (price window) | `--price-window` | 50 | 50 |
| `Ū` (target contention load) | `--target-contention` | 2 | 4.0 |
| `CW0` (base contention window) | `--cw0` | 32 | 32.0 |
| `CW_min` | `--cw-min` | 4 | 1.0 |
| 5000 mm proximity groups | `--active-risk-distance-mm` | 5000 | 2 × warning distance |

Other frequently used flags: `--seed`, `--start-slot`, `--end-slot`, `--packets-per-slot`, `--node-error-threshold`, `--link-success-prob`, `--ack-erasure-prob`. Use `--help` for the full list.

## Source code guide

The implementation is organized along the paper's problem decomposition:

| File | Role in the paper |
|---|---|
| `core_agv/experiment/dist_sim.py` | JESS main loop and decision rule. `run_distributed_simulation` drives slot-by-slot scheduling; `build_dist_decisions` builds the one-step reliability benefit; `error_belief` implements the age-conditioned risk parameter `b_j(t) = Ψ_j(A_j(t))` (Eq. 13–14); `rescue_probability_two_node` evaluates the peer-load distribution by dynamic programming (Eq. 15–22); `contention_window` maps net benefit to the backoff window (Eq. 25); `broadcast_ack` models ACK overhearing used for public AoI reconstruction. |
| `core_agv/experiment/twin.py` | DT-side replica update, AoI and state-error evolution. |
| `core_agv/experiment/thresholds.py` | Resolves task thresholds, including the group threshold `g_k` used by the surrogate objective. |
| `core_agv/experiment/models.py` | Data structures: `Packet`, `SlotFrame`, `TwinRecord`. |
| `core_agv/experiment/data_loader.py` | CSV/metadata loading and slot assembly. |
| `core_agv/experiment/paths.py` | Default trace locations. |
| `core_agv/experiment/collision/` | Collision geometry, truth-side risk-event detection, and DT-side evaluation (detection ratio, detection delay, group AoII, unreliability probability). |

Reading order: `run_distributed_simulation` → `build_dist_decisions` → `error_belief` → `rescue_probability_two_node` → `contention_window` → `broadcast_ack`; the twin update is in `twin.py`, and application-layer metrics are in `collision/evaluate.py`.

**Scope note.** The implementation instantiates collaborative groups as two-AGV risk pairs derived from proximity, which is the experimental setting reported in the paper. The scheduler is myopic (one-step), consistent with Section IV-C of the paper; it is an offline simulator, not a deployed MAC protocol.

## Outputs

Results are written to `core_agv/experiment_results/dist_sim/`:

| File | Contents |
|---|---|
| `collision_detection_summary.json` | Detection ratio, detection delay, false alarms, freshness, group metrics, communication statistics |
| `episode_detection_metrics.csv` | Per-episode detection flag, delay and replica age at detection |
| `truth_collision_events.csv` / `dt_collision_events.csv` | Risk events on the truth side and the DT side |
| `group_aoii_metrics.csv` | State error, group lag, group unavailability, pair time skew |
| `freshness_device_aoi.csv` | Per-device AoI and update records per slot |
| `competition_timeseries.csv` | Node benefit, belief error, contention and backoff traces |
| `price_timeseries.csv` | Price, contention entrants and successful uploads |

## Expected results

The paper reports that under 18-AGV contention JESS improves the collision-risk detection ratio by 31.9% over DELTA and 27.2% over AoV, and reduces true group AoII by 43.1% relative to TV-PoD and 9.1% relative to DELTA. Gains grow with fleet size and channel contention; at 6 AGVs, where contention is mild, DELTA remains competitive.

## License

MIT License. See [LICENSE](LICENSE).

## Contact

This repository accompanies an anonymous submission. For questions about the code, please open an issue.
