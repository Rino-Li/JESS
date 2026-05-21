import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = str(PROJECT_ROOT / "data" / "raw" / "raw_trace.csv")
DEFAULT_SLOT_MS = 100
DEFAULT_OUTPUT_DIR = str(PROJECT_ROOT / "data" / "processed")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert raw_trace.csv into fixed-slot packet traces for DT scheduling experiments."
    )
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Path to raw_trace.csv")
    parser.add_argument("--slot-ms", type=int, default=DEFAULT_SLOT_MS, help="Fixed slot size in milliseconds")
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for processed outputs",
    )
    parser.add_argument(
        "--no-backfill-initial",
        action="store_true",
        help="Do not backfill slots before a device's first observation",
    )
    return parser.parse_args()


def load_rows(path):
    with Path(path).open("r", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    for row in rows:
        row["recorded_at_unix"] = float(row["recorded_at_unix"])
    rows.sort(key=lambda item: item["recorded_at_unix"])
    return rows


def build_device_observations(rows):
    by_device = defaultdict(list)
    device_types = {}

    for row in rows:
        device_id = row["device_id"]
        device_type = row["device_type"]
        device_types[device_id] = device_type
        by_device[device_id].append(normalize_observation(row))

    return by_device, device_types


def normalize_observation(row):
    if row["message_type"] == "pose":
        payload = {
            "x_mm": float(row["x_mm"]),
            "y_mm": float(row["y_mm"]),
            "z_mm": float(row["z_mm"]),
            "yaw_deg": float(row["yaw_deg"]),
        }
    elif row["message_type"] == "component_count":
        payload = {
            "component_count": int(row["component_count"]),
        }
    else:
        raise ValueError(f"Unknown message_type: {row['message_type']}")

    return {
        "timestamp": row["recorded_at_unix"],
        "topic": row["topic"],
        "device_id": row["device_id"],
        "device_type": row["device_type"],
        "message_type": row["message_type"],
        "raw_payload": row["raw_payload"],
        "payload": payload,
    }


def device_sort_key(device_id):
    suffix = "".join(ch for ch in device_id if ch.isdigit())
    return (device_id.rstrip(suffix), int(suffix) if suffix else -1, device_id)


def build_slot_rows(rows, slot_seconds, backfill_initial):
    if not rows:
        return [], {}

    device_observations, device_types = build_device_observations(rows)
    device_ids = sorted(device_observations.keys(), key=device_sort_key)

    raw_start_time = rows[0]["recorded_at_unix"]
    end_time = rows[-1]["recorded_at_unix"]
    effective_start_time = max(observations[0]["timestamp"] for observations in device_observations.values())
    start_time = effective_start_time
    slot_count = int(math.floor((end_time - start_time) / slot_seconds)) + 1

    slot_rows = []
    packet_id = 0

    first_observation = {device_id: observations[0] for device_id, observations in device_observations.items()}
    observation_indices = {device_id: 0 for device_id in device_ids}
    latest_observation = {device_id: None for device_id in device_ids}

    for slot_index in range(slot_count):
        slot_start = start_time + slot_index * slot_seconds
        slot_end = slot_start + slot_seconds
        observed_in_slot = set()

        for device_id in device_ids:
            observations = device_observations[device_id]
            index = observation_indices[device_id]

            while index < len(observations) and observations[index]["timestamp"] < slot_end + 1e-12:
                latest_observation[device_id] = observations[index]
                if observations[index]["timestamp"] >= slot_start - 1e-12:
                    observed_in_slot.add(device_id)
                index += 1

            observation_indices[device_id] = index

        for device_id in device_ids:
            observation = latest_observation[device_id]
            initial_backfill = False

            if observation is None and backfill_initial:
                observation = first_observation[device_id]
                initial_backfill = True

            if observation is None:
                continue

            if slot_index == 0 and observation["timestamp"] < slot_start:
                initial_backfill = True

            packet_id += 1
            age_ms = max((slot_end - observation["timestamp"]) * 1000.0, 0.0)
            slot_rows.append(
                make_packet_row(
                    packet_id=packet_id,
                    slot_index=slot_index,
                    slot_start=slot_start,
                    slot_end=slot_end,
                    slot_seconds=slot_seconds,
                    observation=observation,
                    observed_now=device_id in observed_in_slot,
                    initial_backfill=initial_backfill,
                    age_ms=age_ms,
                )
            )

    metadata = build_metadata(
        rows=rows,
        device_ids=device_ids,
        device_types=device_types,
        device_observations=device_observations,
        slot_seconds=slot_seconds,
        slot_count=slot_count,
        backfill_initial=backfill_initial,
        output_packet_count=packet_id,
        raw_start_time=raw_start_time,
        effective_start_time=effective_start_time,
    )
    return slot_rows, metadata


def make_packet_row(packet_id, slot_index, slot_start, slot_end, slot_seconds, observation, observed_now, initial_backfill, age_ms):
    payload = observation["payload"]
    base_row = {
        "packet_id": packet_id,
        "slot_index": slot_index,
        "slot_start_unix": f"{slot_start:.6f}",
        "slot_end_unix": f"{slot_end:.6f}",
        "slot_elapsed_ms": int(round(slot_index * slot_seconds * 1000.0)),
        "slot_size_ms": int(round(slot_seconds * 1000.0)),
        "topic": observation["topic"],
        "device_id": observation["device_id"],
        "device_type": observation["device_type"],
        "message_type": observation["message_type"],
        "correlation_group": "agv" if observation["device_type"] == "agv" else "other",
        "source_timestamp_unix": f"{observation['timestamp']:.6f}",
        "source_age_ms": f"{age_ms:.3f}",
        "observed_in_slot": "1" if observed_now else "0",
        "initial_backfill": "1" if initial_backfill else "0",
        "payload_json": json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        "x_mm": "0.000",
        "y_mm": "0.000",
        "z_mm": "0.000",
        "yaw_deg": "0.000",
        "component_count": "0",
    }

    if observation["message_type"] == "pose":
        base_row["x_mm"] = f"{payload['x_mm']:.3f}"
        base_row["y_mm"] = f"{payload['y_mm']:.3f}"
        base_row["z_mm"] = f"{payload['z_mm']:.3f}"
        base_row["yaw_deg"] = f"{payload['yaw_deg']:.3f}"
    else:
        base_row["component_count"] = str(payload["component_count"])

    return base_row


def build_metadata(rows, device_ids, device_types, device_observations, slot_seconds, slot_count, backfill_initial, output_packet_count, raw_start_time, effective_start_time):
    end_time = rows[-1]["recorded_at_unix"]
    topics = sorted({row["topic"] for row in rows})
    device_stats = {}

    for device_id in device_ids:
        observations = device_observations[device_id]
        timestamps = [item["timestamp"] for item in observations]
        gaps = [timestamps[index + 1] - timestamps[index] for index in range(len(timestamps) - 1)]
        device_stats[device_id] = {
            "device_type": device_types[device_id],
            "observation_count": len(observations),
            "first_timestamp": timestamps[0],
            "last_timestamp": timestamps[-1],
            "max_gap_seconds": max(gaps) if gaps else 0.0,
        }

    return {
        "input_row_count": len(rows),
        "output_packet_count": output_packet_count,
        "slot_ms": int(round(slot_seconds * 1000.0)),
        "slot_count": slot_count,
        "raw_start_time_unix": raw_start_time,
        "effective_start_time_unix": effective_start_time,
        "end_time_unix": end_time,
        "duration_seconds": end_time - effective_start_time,
        "warmup_dropped_seconds": effective_start_time - raw_start_time,
        "backfill_initial": backfill_initial,
        "topics": topics,
        "device_ids": device_ids,
        "device_stats": device_stats,
    }


def write_csv(path, rows):
    fieldnames = [
        "packet_id",
        "slot_index",
        "slot_start_unix",
        "slot_end_unix",
        "slot_elapsed_ms",
        "slot_size_ms",
        "topic",
        "device_id",
        "device_type",
        "message_type",
        "correlation_group",
        "source_timestamp_unix",
        "source_age_ms",
        "observed_in_slot",
        "initial_backfill",
        "payload_json",
        "x_mm",
        "y_mm",
        "z_mm",
        "yaw_deg",
        "component_count",
    ]
    with Path(path).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    with Path(path).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def main():
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    slot_seconds = args.slot_ms / 1000.0
    backfill_initial = not args.no_backfill_initial

    rows = load_rows(input_path)
    slot_rows, metadata = build_slot_rows(rows, slot_seconds=slot_seconds, backfill_initial=backfill_initial)

    packets_path = output_dir / f"slot_packets_{args.slot_ms}ms.csv"
    metadata_path = output_dir / f"slot_packets_{args.slot_ms}ms_metadata.json"

    write_csv(packets_path, slot_rows)
    write_json(metadata_path, metadata)

    print(f"Wrote packets: {packets_path}")
    print(f"Wrote metadata: {metadata_path}")
    print(f"Input rows: {metadata['input_row_count']}")
    print(f"Output packets: {metadata['output_packet_count']}")
    print(f"Slot count: {metadata['slot_count']}")
    print(f"Devices: {len(metadata['device_ids'])}")


if __name__ == "__main__":
    main()
