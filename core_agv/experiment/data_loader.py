import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

from .models import Packet, SlotFrame


def load_metadata(path: str) -> dict:
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)


def load_slot_frames(trace_path: str, device_order: List[str]) -> List[SlotFrame]:
    by_slot: Dict[int, List[Packet]] = defaultdict(list)

    with Path(trace_path).open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            packet = packet_from_row(row)
            by_slot[packet.slot_index].append(packet)

    frames = []
    order_index = {device_id: index for index, device_id in enumerate(device_order)}
    for slot_index in sorted(by_slot):
        packets = sorted(
            by_slot[slot_index],
            key=lambda packet: order_index.get(packet.device_id, len(order_index)),
        )
        packets_by_device = {packet.device_id: packet for packet in packets}
        first_packet = packets[0]
        frames.append(
            SlotFrame(
                slot_index=slot_index,
                slot_start_unix=first_packet.slot_start_unix,
                slot_end_unix=first_packet.slot_end_unix,
                slot_elapsed_ms=first_packet.slot_elapsed_ms,
                slot_size_ms=first_packet.slot_size_ms,
                packets=packets_by_device,
            )
        )

    return frames


def load_trace(trace_path: str, metadata_path: str) -> Tuple[List[SlotFrame], dict]:
    metadata = load_metadata(metadata_path)
    device_order = metadata["device_ids"]
    frames = load_slot_frames(trace_path, device_order)
    return frames, metadata


def packet_from_row(row: dict) -> Packet:
    return Packet(
        packet_id=int(row["packet_id"]),
        slot_index=int(row["slot_index"]),
        slot_start_unix=float(row["slot_start_unix"]),
        slot_end_unix=float(row["slot_end_unix"]),
        slot_elapsed_ms=int(row["slot_elapsed_ms"]),
        slot_size_ms=int(row["slot_size_ms"]),
        topic=row["topic"],
        device_id=row["device_id"],
        device_type=row["device_type"],
        message_type=row["message_type"],
        correlation_group=row["correlation_group"],
        source_timestamp_unix=float(row["source_timestamp_unix"]),
        source_age_ms=float(row["source_age_ms"]),
        observed_in_slot=row["observed_in_slot"] == "1",
        initial_backfill=row["initial_backfill"] == "1",
        payload_json=row["payload_json"],
        x_mm=parse_optional_float(row["x_mm"]),
        y_mm=parse_optional_float(row["y_mm"]),
        z_mm=parse_optional_float(row["z_mm"]),
        yaw_deg=parse_optional_float(row["yaw_deg"]),
        component_count=parse_optional_int(row["component_count"]),
    )


def parse_optional_float(value: str):
    return float(value) if value else None


def parse_optional_int(value: str):
    return int(value) if value else None

