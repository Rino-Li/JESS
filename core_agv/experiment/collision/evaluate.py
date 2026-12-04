import csv
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiment.models import Packet, SlotFrame
from experiment.twin import DigitalTwin

from .detector import build_episodes, reindex_episodes
from .geometry import center_distance_mm, has_body_overlap, is_within_warning_distance
from .models import CollisionConfig, CollisionEpisode, CollisionEvent, Pose2D


PairKey = Tuple[str, str]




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


def build_collision_episodes(events: Iterable[CollisionEvent], merge_gap_slots: int) -> List[CollisionEpisode]:
    body_episodes = build_episodes(events, "body_overlap", merge_gap_slots)
    warning_episodes = build_episodes(events, "warning_distance", merge_gap_slots)
    return reindex_episodes(body_episodes + warning_episodes)


def detect_dt_slot_collisions(
    slot: SlotFrame,
    twin: DigitalTwin,
    config: CollisionConfig,
) -> List[dict]:
    events = []
    poses = twin_agv_poses(twin)
    for first_pose, second_pose in combinations(poses, 2):
        distance = center_distance_mm(first_pose, second_pose)
        body_overlap = has_body_overlap(first_pose, second_pose, config)
        warning_distance = is_within_warning_distance(first_pose, second_pose, config)
        if not body_overlap and not warning_distance:
            continue

        first_record = twin.record_for(first_pose.agv_id)
        second_record = twin.record_for(second_pose.agv_id)
        age_a_slots = slot.slot_index - first_record.generation_slot
        age_b_slots = slot.slot_index - second_record.generation_slot
        events.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "agv_a": first_pose.agv_id,
                "agv_b": second_pose.agv_id,
                "center_distance_mm": distance,
                "body_overlap": body_overlap,
                "warning_distance": warning_distance,
                "generation_slot_a": first_record.generation_slot,
                "generation_slot_b": second_record.generation_slot,
                "age_a_slots": age_a_slots,
                "age_b_slots": age_b_slots,
                "pair_skew_slots": abs(first_record.generation_slot - second_record.generation_slot),
                "pair_max_age_slots": max(age_a_slots, age_b_slots),
            }
        )
    return events


def twin_agv_poses(twin: DigitalTwin) -> List[Pose2D]:
    poses = []
    for device_id in twin.device_order:
        record = twin.record_for(device_id)
        if record.device_type != "agv" or record.x_mm is None or record.y_mm is None:
            continue
        poses.append(
            Pose2D(
                agv_id=device_id,
                x_mm=record.x_mm,
                y_mm=record.y_mm,
                yaw_deg=record.yaw_deg or 0.0,
            )
        )
    return sorted(poses, key=lambda pose: pose.agv_id)


def build_pair_state_rows(
    slot: SlotFrame,
    twin: DigitalTwin,
    config: CollisionConfig,
    truth_events: List[CollisionEvent],
    dt_events: List[dict],
) -> List[dict]:
    truth_active = active_pairs_for_slot(truth_events, slot.slot_index)
    dt_active = active_pairs_for_slot([dict_to_collision_event(event) for event in dt_events], slot.slot_index)
    rows = []
    poses = twin_agv_poses(twin)
    for first_pose, second_pose in combinations(poses, 2):
        first_record = twin.record_for(first_pose.agv_id)
        second_record = twin.record_for(second_pose.agv_id)
        pair = normalized_pair(first_pose.agv_id, second_pose.agv_id)
        age_a_slots = slot.slot_index - first_record.generation_slot
        age_b_slots = slot.slot_index - second_record.generation_slot
        rows.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "agv_a": pair[0],
                "agv_b": pair[1],
                "generation_slot_a": first_record.generation_slot,
                "generation_slot_b": second_record.generation_slot,
                "age_a_slots": age_a_slots,
                "age_b_slots": age_b_slots,
                "pair_skew_slots": abs(first_record.generation_slot - second_record.generation_slot),
                "pair_max_age_slots": max(age_a_slots, age_b_slots),
                "dt_center_distance_mm": f"{center_distance_mm(first_pose, second_pose):.3f}",
                "truth_body_overlap": int((pair, "body_overlap") in truth_active),
                "truth_warning_distance": int((pair, "warning_distance") in truth_active),
                "dt_body_overlap": int((pair, "body_overlap") in dt_active),
                "dt_warning_distance": int((pair, "warning_distance") in dt_active),
            }
        )
    return rows


def build_freshness_rows(
    slot: SlotFrame,
    twin: DigitalTwin,
    device_order: List[str],
    selected_packets: Sequence[Packet],
    selected_peak_aoi: Dict[str, Tuple[float, int]],
    aoi_threshold_ms: float,
) -> Tuple[List[dict], dict]:
    selected_by_device = {packet.device_id: packet for packet in selected_packets}
    device_rows = []
    all_aoi_ms = []
    all_aoi_slots = []
    agv_aoi_ms = []
    agv_aoi_slots = []
    violation_count = 0
    agv_violation_count = 0
    agv_count = 0

    for device_id in device_order:
        packet = slot.packets[device_id]
        aoi_ms = twin.aoi_ms_at(device_id, slot.slot_end_unix)
        aoi_slots = twin.aoi_slots_at(device_id, slot.slot_index + 1)
        is_selected = device_id in selected_by_device
        peak_aoi_ms, peak_aoi_slots = selected_peak_aoi.get(device_id, (0.0, 0))
        is_violation = aoi_ms > aoi_threshold_ms

        all_aoi_ms.append(aoi_ms)
        all_aoi_slots.append(aoi_slots)
        if is_violation:
            violation_count += 1
        if packet.device_type == "agv":
            agv_count += 1
            agv_aoi_ms.append(aoi_ms)
            agv_aoi_slots.append(aoi_slots)
            if is_violation:
                agv_violation_count += 1

        device_rows.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "device_id": device_id,
                "device_type": packet.device_type,
                "selected": int(is_selected),
                "aoi_ms": f"{aoi_ms:.3f}",
                "aoi_slots": aoi_slots,
                "aoi_violation": int(is_violation),
                "peak_aoi_ms": f"{peak_aoi_ms:.3f}" if is_selected else "",
                "peak_aoi_slots": peak_aoi_slots if is_selected else "",
                "dt_packet_id": twin.packet_id_for(device_id),
                "candidate_packet_id": packet.packet_id,
                "candidate_generation_slot": packet.slot_index,
            }
        )

    slot_summary = {
        "slot_index": slot.slot_index,
        "slot_elapsed_ms": slot.slot_elapsed_ms,
        "selected_device_id": " ".join(packet.device_id for packet in selected_packets),
        "selected_packet_id": " ".join(str(packet.packet_id) for packet in selected_packets),
        "selected_peak_aoi_ms": " ".join(
            f"{selected_peak_aoi[packet.device_id][0]:.3f}" for packet in selected_packets
        ),
        "selected_peak_aoi_slots": " ".join(
            str(selected_peak_aoi[packet.device_id][1]) for packet in selected_packets
        ),
        "mean_aoi_ms": f"{mean(all_aoi_ms):.3f}",
        "max_aoi_ms": f"{max(all_aoi_ms):.3f}",
        "min_aoi_ms": f"{min(all_aoi_ms):.3f}",
        "mean_aoi_slots": f"{mean(all_aoi_slots):.3f}",
        "max_aoi_slots": max(all_aoi_slots),
        "min_aoi_slots": min(all_aoi_slots),
        "aoi_violation_count": violation_count,
        "aoi_violation_ratio": f"{safe_ratio(violation_count, len(device_order)):.6f}",
        "agv_mean_aoi_ms": f"{mean(agv_aoi_ms):.3f}" if agv_aoi_ms else "",
        "agv_max_aoi_ms": f"{max(agv_aoi_ms):.3f}" if agv_aoi_ms else "",
        "agv_min_aoi_ms": f"{min(agv_aoi_ms):.3f}" if agv_aoi_ms else "",
        "agv_mean_aoi_slots": f"{mean(agv_aoi_slots):.3f}" if agv_aoi_slots else "",
        "agv_max_aoi_slots": max(agv_aoi_slots) if agv_aoi_slots else "",
        "agv_min_aoi_slots": min(agv_aoi_slots) if agv_aoi_slots else "",
        "agv_aoi_violation_count": agv_violation_count,
        "agv_aoi_violation_ratio": f"{safe_ratio(agv_violation_count, agv_count):.6f}",
    }
    return device_rows, slot_summary


def build_group_aoii_rows(
    slot: SlotFrame,
    twin: DigitalTwin,
    group_theta_by_pair: Dict[PairKey, int],
    proxy_group_theta_by_pair: Dict[PairKey, int],
    group_aoii_threshold_slots: float,
    group_error_threshold: float,
    node_error_threshold: float,
    yaw_weight_mm_per_deg: float,
    active_risk_distance_mm: float,
) -> List[dict]:
    rows = []
    agv_packets = sorted(
        [
            packet
            for packet in slot.packets.values()
            if packet.device_type == "agv" and packet.message_type == "pose"
        ],
        key=lambda packet: packet.device_id,
    )
    semantic_errors = {
        packet.device_id: twin.semantic_error_for(
            packet,
            yaw_weight_mm_per_deg=yaw_weight_mm_per_deg,
        )
        for packet in agv_packets
    }
    aoi_slots = {
        packet.device_id: twin.aoi_slots_at(packet.device_id, slot.slot_index + 1)
        for packet in agv_packets
    }

    all_pairs = [
        (first_packet, second_packet)
        for first_packet, second_packet in combinations(agv_packets, 2)
    ]
    active_pairs = []
    for first_packet, second_packet in all_pairs:
        pair = normalized_pair(first_packet.device_id, second_packet.device_id)
        distance = packet_center_distance_mm(first_packet, second_packet)
        if distance > active_risk_distance_mm:
            group_theta_by_pair[pair] = 0
            proxy_group_theta_by_pair[pair] = 0
            continue
        active_pairs.append((first_packet, second_packet, distance))

    for first_packet, second_packet, distance in active_pairs:
        pair = normalized_pair(first_packet.device_id, second_packet.device_id)
        first_error_flag = semantic_errors[first_packet.device_id] > node_error_threshold
        second_error_flag = semantic_errors[second_packet.device_id] > node_error_threshold
        group_lag_slots = (
            (aoi_slots[first_packet.device_id] if first_error_flag else 0)
            + (aoi_slots[second_packet.device_id] if second_error_flag else 0)
        )
        group_semantic_error = (
            semantic_errors[first_packet.device_id]
            + semantic_errors[second_packet.device_id]
        )
        true_unavailable = group_semantic_error > group_error_threshold
        proxy_unavailable = group_lag_slots > group_aoii_threshold_slots
        group_theta_by_pair[pair] = group_theta_by_pair.get(pair, 0) + 1 if true_unavailable else 0
        proxy_group_theta_by_pair[pair] = (
            proxy_group_theta_by_pair.get(pair, 0) + 1 if proxy_unavailable else 0
        )
        first_record = twin.record_for(first_packet.device_id)
        second_record = twin.record_for(second_packet.device_id)
        pair_skew_slots = abs(first_record.generation_slot - second_record.generation_slot)
        pair_max_age_slots = max(
            aoi_slots[first_packet.device_id],
            aoi_slots[second_packet.device_id],
        )
        rows.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "agv_a": pair[0],
                "agv_b": pair[1],
                "semantic_error_a": f"{semantic_errors[pair[0]]:.3f}",
                "semantic_error_b": f"{semantic_errors[pair[1]]:.3f}",
                "group_semantic_error": f"{group_semantic_error:.3f}",
                "truth_center_distance_mm": f"{distance:.3f}",
                "active_risk_distance_mm": f"{active_risk_distance_mm:.3f}",
                "node_error_a": int(semantic_errors[pair[0]] > node_error_threshold),
                "node_error_b": int(semantic_errors[pair[1]] > node_error_threshold),
                "aoi_slots_a": aoi_slots[pair[0]],
                "aoi_slots_b": aoi_slots[pair[1]],
                "group_lag_slots": group_lag_slots,
                "group_aoii_threshold_slots": f"{group_aoii_threshold_slots:.3f}",
                "group_error_threshold": f"{group_error_threshold:.3f}",
                "true_unavailable": int(true_unavailable),
                "proxy_unavailable": int(proxy_unavailable),
                "group_theta_slots": group_theta_by_pair[pair],
                "proxy_group_theta_slots": proxy_group_theta_by_pair[pair],
                "proxy_gap": int(proxy_unavailable) - int(true_unavailable),
                "pair_skew_slots": pair_skew_slots,
                "pair_max_age_slots": pair_max_age_slots,
            }
        )
    return rows


def packet_center_distance_mm(first_packet: Packet, second_packet: Packet) -> float:
    if (
        first_packet.x_mm is None
        or first_packet.y_mm is None
        or second_packet.x_mm is None
        or second_packet.y_mm is None
    ):
        return float("inf")
    return ((first_packet.x_mm - second_packet.x_mm) ** 2 + (first_packet.y_mm - second_packet.y_mm) ** 2) ** 0.5


def active_pairs_for_slot(events: Iterable[CollisionEvent], slot_index: int) -> set:
    active = set()
    for event in events:
        if event.slot_index != slot_index:
            continue
        pair = normalized_pair(event.agv_a, event.agv_b)
        if event.body_overlap:
            active.add((pair, "body_overlap"))
        if event.warning_distance:
            active.add((pair, "warning_distance"))
    return active


def build_episode_detection_metrics(
    truth_episodes: List[CollisionEpisode],
    dt_events: List[dict],
    freshness_k_slots: int,
    slot_ms: int,
) -> List[dict]:
    rows = []
    sorted_dt_events = sorted(dt_events, key=lambda event: event["slot_index"])
    for episode in truth_episodes:
        detection = first_detection_for_episode(
            episode=episode,
            dt_events=sorted_dt_events,
            freshness_k_slots=freshness_k_slots,
        )
        detected = detection is not None
        delay_slots = detection["slot_index"] - episode.start_slot if detected else ""
        rows.append(
            {
                "episode_id": episode.episode_id,
                "risk_type": episode.risk_type,
                "agv_a": episode.agv_a,
                "agv_b": episode.agv_b,
                "truth_start_slot": episode.start_slot,
                "truth_end_slot": episode.end_slot,
                "truth_duration_slots": episode.duration_slots,
                "detected": int(detected),
                "first_detect_slot": detection["slot_index"] if detected else "",
                "detection_delay_slots": delay_slots,
                "detection_delay_ms": delay_slots * slot_ms if detected else "",
                "generation_slot_a_at_detection": detection["generation_slot_a"] if detected else "",
                "generation_slot_b_at_detection": detection["generation_slot_b"] if detected else "",
                "pair_skew_slots_at_detection": detection["pair_skew_slots"] if detected else "",
                "pair_max_age_slots_at_detection": detection["pair_max_age_slots"] if detected else "",
                "pair_max_age_ms_at_detection": detection["pair_max_age_slots"] * slot_ms if detected else "",
                "freshness_k_slots": freshness_k_slots,
                "false_alarm_related": 0,
            }
        )
    return rows


def first_detection_for_episode(
    episode: CollisionEpisode,
    dt_events: List[dict],
    freshness_k_slots: int,
) -> Optional[dict]:
    episode_pair = normalized_pair(episode.agv_a, episode.agv_b)
    for event in dt_events:
        if event["slot_index"] < episode.start_slot or event["slot_index"] > episode.end_slot:
            continue
        if normalized_pair(event["agv_a"], event["agv_b"]) != episode_pair:
            continue
        if not event_has_risk(event, episode.risk_type):
            continue
        if event["pair_max_age_slots"] > freshness_k_slots:
            continue
        return event
    return None


def build_false_alarm_rows(
    dt_episodes: List[CollisionEpisode],
    truth_episodes: List[CollisionEpisode],
) -> List[dict]:
    rows = []
    for dt_episode in dt_episodes:
        overlaps_truth = any(episodes_overlap_with_same_pair_and_risk(dt_episode, truth_episode) for truth_episode in truth_episodes)
        if overlaps_truth:
            continue
        rows.append(
            {
                "dt_episode_id": dt_episode.episode_id,
                "risk_type": dt_episode.risk_type,
                "agv_a": dt_episode.agv_a,
                "agv_b": dt_episode.agv_b,
                "dt_start_slot": dt_episode.start_slot,
                "dt_end_slot": dt_episode.end_slot,
                "dt_duration_slots": dt_episode.duration_slots,
                "false_alarm_slot_count": dt_episode.event_slot_count,
            }
        )
    return rows




def build_group_aoii_summary(group_aoii_rows: List[dict]) -> dict:
    if not group_aoii_rows:
        return {
            "group_pair_count": 0,
            "active_group_observation_count": 0,
            "mean_group_theta_slots": None,
            "mean_proxy_group_theta_slots": None,
            "group_unavailable_probability": None,
            "proxy_group_unavailable_probability": None,
            "group_availability": None,
            "proxy_group_availability": None,
            "mean_group_lag_slots": None,
            "max_group_lag_slots": None,
            "proxy_gap_probability": None,
            "mean_group_pair_skew_slots": None,
            "mean_group_pair_max_age_slots": None,
        }

    pairs = {
        normalized_pair(row["agv_a"], row["agv_b"])
        for row in group_aoii_rows
    }
    true_unavailable = [int(row["true_unavailable"]) for row in group_aoii_rows]
    proxy_unavailable = [int(row["proxy_unavailable"]) for row in group_aoii_rows]
    group_lag = [int(row["group_lag_slots"]) for row in group_aoii_rows]
    proxy_gap = [int(row["proxy_gap"]) for row in group_aoii_rows]
    return {
        "group_pair_count": len(pairs),
        "active_group_observation_count": len(group_aoii_rows),
        "mean_group_theta_slots": mean(
            int(row["group_theta_slots"]) for row in group_aoii_rows
        ),
        "max_group_theta_slots": max(int(row["group_theta_slots"]) for row in group_aoii_rows),
        "mean_proxy_group_theta_slots": mean(
            int(row["proxy_group_theta_slots"]) for row in group_aoii_rows
        ),
        "max_proxy_group_theta_slots": max(
            int(row["proxy_group_theta_slots"]) for row in group_aoii_rows
        ),
        "group_unavailable_probability": mean(true_unavailable),
        "proxy_group_unavailable_probability": mean(proxy_unavailable),
        "group_availability": 1.0 - mean(true_unavailable),
        "proxy_group_availability": 1.0 - mean(proxy_unavailable),
        "mean_group_lag_slots": mean(group_lag),
        "max_group_lag_slots": max(group_lag),
        "proxy_gap_probability": mean(1 if value > 0 else 0 for value in proxy_gap),
        "mean_group_pair_skew_slots": mean(
            int(row["pair_skew_slots"]) for row in group_aoii_rows
        ),
        "mean_group_pair_max_age_slots": mean(
            int(row["pair_max_age_slots"]) for row in group_aoii_rows
        ),
    }


def build_freshness_summary(
    freshness_slot_rows: List[dict],
    freshness_device_rows: List[dict],
) -> dict:
    all_aoi = [float(row["aoi_ms"]) for row in freshness_device_rows]
    all_aoi_slots = [int(row["aoi_slots"]) for row in freshness_device_rows]
    all_violations = [int(row["aoi_violation"]) for row in freshness_device_rows]
    peak_aoi = [float(row["peak_aoi_ms"]) for row in freshness_device_rows if row["peak_aoi_ms"]]
    peak_aoi_slots = [
        int(row["peak_aoi_slots"])
        for row in freshness_device_rows
        if row["peak_aoi_slots"] != ""
    ]
    agv_rows = [row for row in freshness_device_rows if row["device_type"] == "agv"]
    agv_aoi = [float(row["aoi_ms"]) for row in agv_rows]
    agv_aoi_slots = [int(row["aoi_slots"]) for row in agv_rows]
    agv_violations = [int(row["aoi_violation"]) for row in agv_rows]
    slot_max_aoi = [float(row["max_aoi_ms"]) for row in freshness_slot_rows]
    agv_slot_max_aoi = [
        float(row["agv_max_aoi_ms"])
        for row in freshness_slot_rows
        if row["agv_max_aoi_ms"] != ""
    ]

    per_device_aoi: Dict[str, List[float]] = {}
    per_device_violation: Dict[str, List[int]] = {}
    for row in freshness_device_rows:
        per_device_aoi.setdefault(row["device_id"], []).append(float(row["aoi_ms"]))
        per_device_violation.setdefault(row["device_id"], []).append(int(row["aoi_violation"]))

    return {
        "mean_aoi_ms": mean(all_aoi) if all_aoi else None,
        "max_aoi_ms": max(all_aoi) if all_aoi else None,
        "mean_aoi_slots": mean(all_aoi_slots) if all_aoi_slots else None,
        "max_aoi_slots": max(all_aoi_slots) if all_aoi_slots else None,
        "mean_slot_max_aoi_ms": mean(slot_max_aoi) if slot_max_aoi else None,
        "mean_peak_aoi_ms": mean(peak_aoi) if peak_aoi else None,
        "max_peak_aoi_ms": max(peak_aoi) if peak_aoi else None,
        "mean_peak_aoi_slots": mean(peak_aoi_slots) if peak_aoi_slots else None,
        "max_peak_aoi_slots": max(peak_aoi_slots) if peak_aoi_slots else None,
        "aoi_violation_probability": mean(all_violations) if all_violations else None,
        "agv_mean_aoi_ms": mean(agv_aoi) if agv_aoi else None,
        "agv_max_aoi_ms": max(agv_aoi) if agv_aoi else None,
        "agv_mean_aoi_slots": mean(agv_aoi_slots) if agv_aoi_slots else None,
        "agv_max_aoi_slots": max(agv_aoi_slots) if agv_aoi_slots else None,
        "agv_mean_slot_max_aoi_ms": mean(agv_slot_max_aoi) if agv_slot_max_aoi else None,
        "agv_aoi_violation_probability": mean(agv_violations) if agv_violations else None,
        "per_device_mean_aoi_ms": {
            device_id: mean(values)
            for device_id, values in per_device_aoi.items()
        },
        "per_device_aoi_violation_probability": {
            device_id: mean(values)
            for device_id, values in per_device_violation.items()
        },
    }


def build_unrelated_freshness_summary(
    freshness_device_rows: List[dict],
    group_aoii_rows: List[dict],
    starvation_threshold_slots: int = 50,
) -> dict:
    if not freshness_device_rows:
        return {}

    active_agv_by_slot = defaultdict(set)
    for row in group_aoii_rows:
        slot_index = int(row["slot_index"])
        active_agv_by_slot[slot_index].add(row["agv_a"])
        active_agv_by_slot[slot_index].add(row["agv_b"])

    class_rows = {
        "active_agv": [],
        "inactive_agv": [],
        "non_agv": [],
    }
    update_counts = defaultdict(int)
    aoi_by_device = defaultdict(list)
    slots_by_device = defaultdict(list)
    selected_slots_by_device = defaultdict(list)

    for row in freshness_device_rows:
        slot_index = int(row["slot_index"])
        device_id = row["device_id"]
        device_type = row["device_type"]
        if device_type != "agv":
            group = "non_agv"
        elif device_id in active_agv_by_slot.get(slot_index, set()):
            group = "active_agv"
        else:
            group = "inactive_agv"
        class_rows[group].append(row)
        aoi_by_device[device_id].append(float(row["aoi_ms"]))
        slots_by_device[device_id].append(slot_index)
        if int(row["selected"]) == 1:
            update_counts[device_id] += 1
            selected_slots_by_device[device_id].append(slot_index)

    total_updates = sum(update_counts.values())
    summary = {
        "starvation_threshold_slots": starvation_threshold_slots,
        "jain_update_fairness": jain_index(list(update_counts.values())),
        "jain_inverse_mean_aoi_fairness": jain_index(
            [
                1.0 / max(mean(values), 1e-9)
                for values in aoi_by_device.values()
                if values
            ]
        ),
        "worst_device_mean_aoi_ms": max(
            (mean(values) for values in aoi_by_device.values() if values),
            default=None,
        ),
        "worst_device_update_count": min(update_counts.values()) if update_counts else 0,
    }

    for group, rows in class_rows.items():
        summary.update(group_freshness_metrics(group, rows, total_updates))

    gap_summary = build_inter_update_gap_summary(
        slots_by_device=slots_by_device,
        selected_slots_by_device=selected_slots_by_device,
        starvation_threshold_slots=starvation_threshold_slots,
    )
    summary.update(gap_summary)
    return summary


def group_freshness_metrics(prefix: str, rows: List[dict], total_updates: int) -> dict:
    if not rows:
        return {
            f"{prefix}_observation_count": 0,
            f"{prefix}_mean_aoi_ms": None,
            f"{prefix}_p95_aoi_ms": None,
            f"{prefix}_mean_aoi_slots": None,
            f"{prefix}_p95_aoi_slots": None,
            f"{prefix}_aoi_violation_probability": None,
            f"{prefix}_update_count": 0,
            f"{prefix}_update_share": 0.0,
        }
    aoi_ms = [float(row["aoi_ms"]) for row in rows]
    aoi_slots = [int(row["aoi_slots"]) for row in rows]
    violations = [int(row["aoi_violation"]) for row in rows]
    update_count = sum(int(row["selected"]) for row in rows)
    return {
        f"{prefix}_observation_count": len(rows),
        f"{prefix}_mean_aoi_ms": mean(aoi_ms),
        f"{prefix}_p95_aoi_ms": percentile(aoi_ms, 0.95),
        f"{prefix}_mean_aoi_slots": mean(aoi_slots),
        f"{prefix}_p95_aoi_slots": percentile(aoi_slots, 0.95),
        f"{prefix}_aoi_violation_probability": mean(violations),
        f"{prefix}_update_count": update_count,
        f"{prefix}_update_share": safe_ratio(update_count, total_updates),
    }


def build_inter_update_gap_summary(
    slots_by_device: Dict[str, List[int]],
    selected_slots_by_device: Dict[str, List[int]],
    starvation_threshold_slots: int,
) -> dict:
    all_gaps = []
    max_gap_by_device = {}
    for device_id, slots in slots_by_device.items():
        if not slots:
            continue
        first_slot = min(slots)
        last_slot = max(slots)
        selected = sorted(selected_slots_by_device.get(device_id, []))
        boundaries = [first_slot - 1, *selected, last_slot]
        gaps = [
            max(boundaries[index + 1] - boundaries[index], 0)
            for index in range(len(boundaries) - 1)
        ]
        if gaps:
            all_gaps.extend(gaps)
            max_gap_by_device[device_id] = max(gaps)
    return {
        "mean_inter_update_gap_slots": mean(all_gaps) if all_gaps else None,
        "max_inter_update_gap_slots": max(all_gaps) if all_gaps else None,
        "starvation_probability_50_slots": (
            mean(1 if gap > starvation_threshold_slots else 0 for gap in all_gaps)
            if all_gaps
            else None
        ),
        "worst_device_max_inter_update_gap_slots": (
            max(max_gap_by_device.values()) if max_gap_by_device else None
        ),
    }


def percentile(values: List[float], q: float) -> Optional[float]:
    if not values:
        return None
    ordered = sorted(values)
    index = min(max(int(round((len(ordered) - 1) * q)), 0), len(ordered) - 1)
    return ordered[index]


def jain_index(values: List[float]) -> Optional[float]:
    values = [float(value) for value in values]
    if not values:
        return None
    denominator = len(values) * sum(value * value for value in values)
    if denominator == 0.0:
        return 0.0
    return (sum(values) ** 2) / denominator


def episodes_overlap_with_same_pair_and_risk(
    first: CollisionEpisode,
    second: CollisionEpisode,
) -> bool:
    return is_same_pair_and_risk(first, second) and first.start_slot <= second.end_slot and second.start_slot <= first.end_slot


def is_same_pair_and_risk(first: CollisionEpisode, second: CollisionEpisode) -> bool:
    return (
        first.risk_type == second.risk_type
        and normalized_pair(first.agv_a, first.agv_b) == normalized_pair(second.agv_a, second.agv_b)
    )


def normalized_pair(agv_a: str, agv_b: str) -> PairKey:
    return tuple(sorted((agv_a, agv_b)))


def event_has_risk(event: dict, risk_type: str) -> bool:
    return bool(event[risk_type])


def dict_to_collision_event(event: dict) -> CollisionEvent:
    return CollisionEvent(
        slot_index=int(event["slot_index"]),
        slot_elapsed_ms=int(event["slot_elapsed_ms"]),
        agv_a=event["agv_a"],
        agv_b=event["agv_b"],
        center_distance_mm=float(event["center_distance_mm"]),
        body_overlap=bool(event["body_overlap"]),
        warning_distance=bool(event["warning_distance"]),
    )


def write_dt_events(path: Path, events: List[dict]) -> None:
    fieldnames = [
        "slot_index",
        "slot_elapsed_ms",
        "agv_a",
        "agv_b",
        "center_distance_mm",
        "body_overlap",
        "warning_distance",
        "generation_slot_a",
        "generation_slot_b",
        "age_a_slots",
        "age_b_slots",
        "pair_skew_slots",
        "pair_max_age_slots",
    ]
    rows = []
    for event in events:
        row = dict(event)
        row["center_distance_mm"] = f"{float(row['center_distance_mm']):.3f}"
        row["body_overlap"] = int(row["body_overlap"])
        row["warning_distance"] = int(row["warning_distance"])
        rows.append(row)
    write_csv(path, rows, fieldnames=fieldnames)


def write_collision_events(path: Path, events: List[CollisionEvent]) -> None:
    rows = [
        {
            "slot_index": event.slot_index,
            "slot_elapsed_ms": event.slot_elapsed_ms,
            "agv_a": event.agv_a,
            "agv_b": event.agv_b,
            "center_distance_mm": f"{event.center_distance_mm:.3f}",
            "body_overlap": int(event.body_overlap),
            "warning_distance": int(event.warning_distance),
        }
        for event in events
    ]
    write_csv(path, rows)


def write_collision_episodes(path: Path, episodes: List[CollisionEpisode]) -> None:
    rows = [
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
        for episode in episodes
    ]
    write_csv(path, rows)


def write_csv(path: Path, rows: List[dict], fieldnames: Optional[List[str]] = None) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames or list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, data: dict) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def safe_ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0
