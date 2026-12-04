import csv
import json
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List

from experiment.data_loader import load_trace
from experiment.models import Packet, SlotFrame

from .geometry import center_distance_mm, has_body_overlap, is_within_warning_distance
from .models import CollisionConfig, CollisionEpisode, CollisionEvent, Pose2D


def packet_to_pose(packet: Packet) -> Pose2D:
    if packet.x_mm is None or packet.y_mm is None or packet.yaw_deg is None:
        raise ValueError(f"AGV packet has incomplete pose fields: packet_id={packet.packet_id}")
    return Pose2D(
        agv_id=packet.device_id,
        x_mm=packet.x_mm,
        y_mm=packet.y_mm,
        yaw_deg=packet.yaw_deg,
    )


def agv_poses_from_slot(slot: SlotFrame) -> List[Pose2D]:
    poses = [
        packet_to_pose(packet)
        for packet in slot.packets.values()
        if packet.device_type == "agv" and packet.message_type == "pose"
    ]
    return sorted(poses, key=lambda pose: pose.agv_id)


def detect_slot_collisions(slot: SlotFrame, config: CollisionConfig) -> List[CollisionEvent]:
    events = []
    for first_pose, second_pose in combinations(agv_poses_from_slot(slot), 2):
        distance = center_distance_mm(first_pose, second_pose)
        body_overlap = has_body_overlap(first_pose, second_pose, config)
        warning_distance = is_within_warning_distance(first_pose, second_pose, config)
        if body_overlap or warning_distance:
            events.append(
                CollisionEvent(
                    slot_index=slot.slot_index,
                    slot_elapsed_ms=slot.slot_elapsed_ms,
                    agv_a=first_pose.agv_id,
                    agv_b=second_pose.agv_id,
                    center_distance_mm=distance,
                    body_overlap=body_overlap,
                    warning_distance=warning_distance,
                )
            )
    return events


def build_episodes(events: Iterable[CollisionEvent], risk_type: str, merge_gap_slots: int) -> List[CollisionEpisode]:
    grouped: Dict[str, List[CollisionEvent]] = {}
    for event in events:
        is_active = event.body_overlap if risk_type == "body_overlap" else event.warning_distance
        if is_active:
            grouped.setdefault(event.pair_key, []).append(event)

    episodes = []
    next_episode_id = 1
    for pair_key in sorted(grouped):
        pair_events = sorted(grouped[pair_key], key=lambda event: event.slot_index)
        current = [pair_events[0]]

        for event in pair_events[1:]:
            if event.slot_index - current[-1].slot_index <= merge_gap_slots + 1:
                current.append(event)
            else:
                episodes.append(make_episode(next_episode_id, risk_type, current))
                next_episode_id += 1
                current = [event]

        episodes.append(make_episode(next_episode_id, risk_type, current))
        next_episode_id += 1

    return episodes


def make_episode(episode_id: int, risk_type: str, events: List[CollisionEvent]) -> CollisionEpisode:
    first_event = events[0]
    last_event = events[-1]
    return CollisionEpisode(
        episode_id=episode_id,
        risk_type=risk_type,
        agv_a=first_event.agv_a,
        agv_b=first_event.agv_b,
        start_slot=first_event.slot_index,
        end_slot=last_event.slot_index,
        start_elapsed_ms=first_event.slot_elapsed_ms,
        end_elapsed_ms=last_event.slot_elapsed_ms,
        duration_slots=last_event.slot_index - first_event.slot_index + 1,
        min_center_distance_mm=min(event.center_distance_mm for event in events),
        event_slot_count=len(events),
    )


def run_collision_detection(
    trace_path: str,
    metadata_path: str,
    output_dir: str,
    config: CollisionConfig,
) -> dict:
    frames, metadata = load_trace(trace_path, metadata_path)
    events = []
    for frame in frames:
        events.extend(detect_slot_collisions(frame, config))

    body_episodes = build_episodes(events, "body_overlap", config.merge_gap_slots)
    warning_episodes = build_episodes(events, "warning_distance", config.merge_gap_slots)
    episodes = reindex_episodes(body_episodes + warning_episodes)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    write_collision_events(output_path / "slot_collision_events.csv", events)
    write_collision_episodes(output_path / "collision_episodes.csv", episodes)

    summary = {
        "trace_path": trace_path,
        "metadata_path": metadata_path,
        "slot_count": len(frames),
        "device_count": len(metadata["device_ids"]),
        "event_count": len(events),
        "body_overlap_episode_count": len(body_episodes),
        "warning_distance_episode_count": len(warning_episodes),
        "episode_count": len(episodes),
        "output_dir": str(output_path),
    }
    write_json(output_path / "collision_summary.json", summary)
    return summary


def reindex_episodes(episodes: List[CollisionEpisode]) -> List[CollisionEpisode]:
    sorted_episodes = sorted(
        episodes,
        key=lambda episode: (episode.start_slot, episode.risk_type, episode.agv_a, episode.agv_b),
    )
    return [
        CollisionEpisode(
            episode_id=index,
            risk_type=episode.risk_type,
            agv_a=episode.agv_a,
            agv_b=episode.agv_b,
            start_slot=episode.start_slot,
            end_slot=episode.end_slot,
            start_elapsed_ms=episode.start_elapsed_ms,
            end_elapsed_ms=episode.end_elapsed_ms,
            duration_slots=episode.duration_slots,
            min_center_distance_mm=episode.min_center_distance_mm,
            event_slot_count=episode.event_slot_count,
        )
        for index, episode in enumerate(sorted_episodes, start=1)
    ]


def write_collision_events(path: Path, events: List[CollisionEvent]) -> None:
    fieldnames = [
        "slot_index",
        "slot_elapsed_ms",
        "agv_a",
        "agv_b",
        "center_distance_mm",
        "body_overlap",
        "warning_distance",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for event in events:
            writer.writerow(
                {
                    "slot_index": event.slot_index,
                    "slot_elapsed_ms": event.slot_elapsed_ms,
                    "agv_a": event.agv_a,
                    "agv_b": event.agv_b,
                    "center_distance_mm": f"{event.center_distance_mm:.3f}",
                    "body_overlap": "1" if event.body_overlap else "0",
                    "warning_distance": "1" if event.warning_distance else "0",
                }
            )


def write_collision_episodes(path: Path, episodes: List[CollisionEpisode]) -> None:
    fieldnames = [
        "episode_id",
        "risk_type",
        "agv_a",
        "agv_b",
        "start_slot",
        "end_slot",
        "start_elapsed_ms",
        "end_elapsed_ms",
        "duration_slots",
        "min_center_distance_mm",
        "event_slot_count",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for episode in episodes:
            writer.writerow(
                {
                    "episode_id": episode.episode_id,
                    "risk_type": episode.risk_type,
                    "agv_a": episode.agv_a,
                    "agv_b": episode.agv_b,
                    "start_slot": episode.start_slot,
                    "end_slot": episode.end_slot,
                    "start_elapsed_ms": episode.start_elapsed_ms,
                    "end_elapsed_ms": episode.end_elapsed_ms,
                    "duration_slots": episode.duration_slots,
                    "min_center_distance_mm": f"{episode.min_center_distance_mm:.3f}",
                    "event_slot_count": episode.event_slot_count,
                }
            )


def write_json(path: Path, data: dict) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
