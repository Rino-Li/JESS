import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Optional

from .data_loader import load_trace
from .models import SimulationConfig, SlotFrame
from .schedulers import create_scheduler
from .twin import DigitalTwin


def run_simulation(config: SimulationConfig) -> dict:
    frames, metadata = load_trace(config.trace_path, config.metadata_path)
    device_order = metadata["device_ids"]
    frames_by_slot = {frame.slot_index: frame for frame in frames}
    validate_frames(frames, device_order)

    if 0 not in frames_by_slot:
        raise ValueError("Warm start requires slot 0 in trace")

    start_slot = max(config.start_slot, 1)
    last_available_slot = max(frames_by_slot)
    end_slot = config.end_slot if config.end_slot is not None else last_available_slot
    end_slot = min(end_slot, last_available_slot)
    if start_slot > end_slot:
        raise ValueError(f"Invalid slot range: start_slot={start_slot}, end_slot={end_slot}")

    twin = DigitalTwin(device_order)
    twin.warm_start(frames_by_slot[0].packets.values())
    scheduler = create_scheduler(config.scheduler_name, device_order, seed=config.seed)

    slot_metrics = []
    device_aoi_rows = []

    for slot_index in range(start_slot, end_slot + 1):
        slot = frames_by_slot[slot_index]
        selected_packet = scheduler.select(slot, twin)
        selected_peak_aoi_ms = twin.aoi_ms_at(selected_packet.device_id, slot.slot_end_unix)
        selected_peak_aoi_slots = twin.aoi_slots_at(selected_packet.device_id, slot.slot_index + 1)
        reporting_overhead_count = scheduler.reporting_overhead_count(
            slot=slot,
            twin=twin,
            selected_packet=selected_packet,
        )
        data_transmission_count = scheduler.data_transmission_count(selected_packet)
        twin.update(selected_packet)

        device_rows, slot_summary = collect_aoi_rows(
            slot=slot,
            twin=twin,
            device_order=device_order,
            selected_device_id=selected_packet.device_id,
            selected_peak_aoi_ms=selected_peak_aoi_ms,
            selected_peak_aoi_slots=selected_peak_aoi_slots,
            aoi_threshold_ms=config.aoi_threshold_ms,
            reporting_overhead_count=reporting_overhead_count,
            data_transmission_count=data_transmission_count,
        )
        device_aoi_rows.extend(device_rows)
        slot_metrics.append(slot_summary)

    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "slot_metrics.csv", slot_metrics)
    write_csv(output_dir / "device_aoi.csv", device_aoi_rows)
    summary = build_summary(
        config=config,
        metadata=metadata,
        slot_metrics=slot_metrics,
        device_aoi_rows=device_aoi_rows,
        start_slot=start_slot,
        end_slot=end_slot,
    )
    write_json(output_dir / "summary.json", summary)
    return summary


def validate_frames(frames: List[SlotFrame], device_order: List[str]) -> None:
    expected = set(device_order)
    for frame in frames:
        actual = set(frame.packets)
        if actual != expected:
            missing = sorted(expected - actual)
            extra = sorted(actual - expected)
            raise ValueError(
                f"Slot {frame.slot_index} device mismatch. missing={missing}, extra={extra}"
            )


def collect_aoi_rows(
    slot: SlotFrame,
    twin: DigitalTwin,
    device_order: List[str],
    selected_device_id: str,
    selected_peak_aoi_ms: float,
    selected_peak_aoi_slots: int,
    aoi_threshold_ms: float,
    reporting_overhead_count: int,
    data_transmission_count: int,
):
    device_rows = []
    aoi_values = []
    aoi_slot_values = []
    violation_count = 0

    for device_id in device_order:
        packet = slot.packets[device_id]
        aoi_ms = twin.aoi_ms_at(device_id, slot.slot_end_unix)
        aoi_slots = twin.aoi_slots_at(device_id, slot.slot_index + 1)
        is_selected = device_id == selected_device_id
        is_violation = aoi_ms > aoi_threshold_ms
        aoi_values.append(aoi_ms)
        aoi_slot_values.append(aoi_slots)
        if is_violation:
            violation_count += 1
        device_rows.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "device_id": device_id,
                "selected": "1" if is_selected else "0",
                "aoi_ms": f"{aoi_ms:.3f}",
                "aoi_slots": aoi_slots,
                "aoi_violation": "1" if is_violation else "0",
                "peak_aoi_ms": f"{selected_peak_aoi_ms:.3f}" if is_selected else "",
                "peak_aoi_slots": selected_peak_aoi_slots if is_selected else "",
                "dt_packet_id": twin.packet_id_for(device_id),
                "candidate_packet_id": packet.packet_id,
                "candidate_generation_slot": packet.slot_index,
                "candidate_generation_time_unix": f"{packet.slot_start_unix:.6f}",
            }
        )

    total_communication_count = reporting_overhead_count + data_transmission_count
    slot_summary = {
        "slot_index": slot.slot_index,
        "slot_elapsed_ms": slot.slot_elapsed_ms,
        "selected_device_id": selected_device_id,
        "selected_packet_id": slot.packets[selected_device_id].packet_id,
        "selected_peak_aoi_ms": f"{selected_peak_aoi_ms:.3f}",
        "selected_peak_aoi_slots": selected_peak_aoi_slots,
        "mean_aoi_ms": f"{mean(aoi_values):.3f}",
        "max_aoi_ms": f"{max(aoi_values):.3f}",
        "min_aoi_ms": f"{min(aoi_values):.3f}",
        "mean_aoi_slots": f"{mean(aoi_slot_values):.3f}",
        "max_aoi_slots": max(aoi_slot_values),
        "min_aoi_slots": min(aoi_slot_values),
        "aoi_violation_count": violation_count,
        "aoi_violation_ratio": f"{violation_count / len(device_order):.6f}",
        "reporting_overhead_count": reporting_overhead_count,
        "data_transmission_count": data_transmission_count,
        "total_communication_count": total_communication_count,
    }
    return device_rows, slot_summary


def build_summary(
    config: SimulationConfig,
    metadata: dict,
    slot_metrics: List[dict],
    device_aoi_rows: List[dict],
    start_slot: int,
    end_slot: int,
) -> dict:
    per_device: Dict[str, List[float]] = {device_id: [] for device_id in metadata["device_ids"]}
    per_device_peak: Dict[str, List[float]] = {device_id: [] for device_id in metadata["device_ids"]}
    per_device_violation: Dict[str, List[int]] = {device_id: [] for device_id in metadata["device_ids"]}
    for row in device_aoi_rows:
        per_device[row["device_id"]].append(float(row["aoi_ms"]))
        per_device_violation[row["device_id"]].append(int(row["aoi_violation"]))
        if row["peak_aoi_ms"]:
            per_device_peak[row["device_id"]].append(float(row["peak_aoi_ms"]))

    all_aoi = [float(row["aoi_ms"]) for row in device_aoi_rows]
    peak_aoi = [float(row["peak_aoi_ms"]) for row in device_aoi_rows if row["peak_aoi_ms"]]
    violation_values = [int(row["aoi_violation"]) for row in device_aoi_rows]
    reporting_overheads = [int(row["reporting_overhead_count"]) for row in slot_metrics]
    data_transmissions = [int(row["data_transmission_count"]) for row in slot_metrics]
    total_communications = [int(row["total_communication_count"]) for row in slot_metrics]
    return {
        "scheduler": config.scheduler_name,
        "seed": config.seed,
        "trace_path": config.trace_path,
        "metadata_path": config.metadata_path,
        "start_slot": start_slot,
        "end_slot": end_slot,
        "evaluated_slot_count": len(slot_metrics),
        "device_count": len(metadata["device_ids"]),
        "slot_ms": metadata["slot_ms"],
        "aoi_threshold_ms": config.aoi_threshold_ms,
        "mean_aoi_ms": mean(all_aoi) if all_aoi else 0.0,
        "max_aoi_ms": max(all_aoi) if all_aoi else 0.0,
        "mean_slot_max_aoi_ms": mean(float(row["max_aoi_ms"]) for row in slot_metrics)
        if slot_metrics
        else 0.0,
        "mean_peak_aoi_ms": mean(peak_aoi) if peak_aoi else 0.0,
        "max_peak_aoi_ms": max(peak_aoi) if peak_aoi else 0.0,
        "aoi_violation_probability": mean(violation_values) if violation_values else 0.0,
        "total_reporting_overhead": sum(reporting_overheads),
        "mean_reporting_overhead_per_slot": mean(reporting_overheads) if reporting_overheads else 0.0,
        "total_data_transmissions": sum(data_transmissions),
        "mean_data_transmissions_per_slot": mean(data_transmissions) if data_transmissions else 0.0,
        "total_communication_count": sum(total_communications),
        "mean_total_communication_per_slot": mean(total_communications)
        if total_communications
        else 0.0,
        "per_device_mean_aoi_ms": {
            device_id: mean(values) if values else 0.0
            for device_id, values in per_device.items()
        },
        "per_device_mean_peak_aoi_ms": {
            device_id: mean(values) if values else 0.0
            for device_id, values in per_device_peak.items()
        },
        "per_device_aoi_violation_probability": {
            device_id: mean(values) if values else 0.0
            for device_id, values in per_device_violation.items()
        },
    }


def write_csv(path: Path, rows: List[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, data: dict) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
