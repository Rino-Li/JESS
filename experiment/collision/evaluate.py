import csv
import json
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiment.data_loader import load_trace
from experiment.models import Packet, SlotFrame
from experiment.schedulers import create_scheduler
from experiment.twin import DigitalTwin

from .detector import build_episodes, detect_slot_collisions, reindex_episodes
from .geometry import center_distance_mm, has_body_overlap, is_within_warning_distance
from .models import CollisionConfig, CollisionEpisode, CollisionEvent, Pose2D


PairKey = Tuple[str, str]


def run_collision_evaluation(
    trace_path: str,
    metadata_path: str,
    output_dir: str,
    scheduler_name: str,
    seed: int,
    start_slot: int,
    end_slot: Optional[int],
    collision_config: CollisionConfig,
    freshness_k_slots: int = 2,
    early_deadline_slots: Sequence[int] = (3, 5, 10),
    aoi_threshold_ms: float = 1000.0,
) -> dict:
    frames, metadata = load_trace(trace_path, metadata_path)
    device_order = metadata["device_ids"]
    frames_by_slot = {frame.slot_index: frame for frame in frames}
    validate_frames(frames, device_order)

    if 0 not in frames_by_slot:
        raise ValueError("Warm start requires slot 0 in trace")

    eval_start_slot = max(start_slot, 1)
    last_available_slot = max(frames_by_slot)
    eval_end_slot = min(end_slot if end_slot is not None else last_available_slot, last_available_slot)
    if eval_start_slot > eval_end_slot:
        raise ValueError(
            f"Invalid slot range: start_slot={eval_start_slot}, end_slot={eval_end_slot}"
        )

    eval_frames = [frames_by_slot[index] for index in range(eval_start_slot, eval_end_slot + 1)]
    truth_events = []
    for frame in eval_frames:
        truth_events.extend(detect_slot_collisions(frame, collision_config))
    truth_episodes = build_collision_episodes(truth_events, collision_config.merge_gap_slots)

    twin = DigitalTwin(device_order)
    twin.warm_start(frames_by_slot[0].packets.values())
    scheduler = create_scheduler(scheduler_name, device_order, seed=seed)

    dt_events: List[dict] = []
    pair_state_rows: List[dict] = []
    slot_rows: List[dict] = []
    freshness_slot_rows: List[dict] = []
    freshness_device_rows: List[dict] = []
    total_reporting_overhead = 0
    total_data_transmissions = 0

    for slot_index in range(eval_start_slot, eval_end_slot + 1):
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

        total_reporting_overhead += reporting_overhead_count
        total_data_transmissions += data_transmission_count

        slot_dt_events = detect_dt_slot_collisions(slot, twin, collision_config)
        dt_events.extend(slot_dt_events)
        pair_state_rows.extend(build_pair_state_rows(slot, twin, collision_config, truth_events, slot_dt_events))
        device_aoi_rows, slot_freshness_summary = build_freshness_rows(
            slot=slot,
            twin=twin,
            device_order=device_order,
            selected_packet=selected_packet,
            selected_peak_aoi_ms=selected_peak_aoi_ms,
            selected_peak_aoi_slots=selected_peak_aoi_slots,
            aoi_threshold_ms=aoi_threshold_ms,
        )
        freshness_device_rows.extend(device_aoi_rows)
        freshness_slot_rows.append(slot_freshness_summary)
        slot_rows.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "selected_device_id": selected_packet.device_id,
                "selected_packet_id": selected_packet.packet_id,
                "dt_collision_event_count": len(slot_dt_events),
                "mean_aoi_ms": slot_freshness_summary["mean_aoi_ms"],
                "max_aoi_ms": slot_freshness_summary["max_aoi_ms"],
                "agv_mean_aoi_ms": slot_freshness_summary["agv_mean_aoi_ms"],
                "agv_max_aoi_ms": slot_freshness_summary["agv_max_aoi_ms"],
                "aoi_violation_ratio": slot_freshness_summary["aoi_violation_ratio"],
                "reporting_overhead_count": reporting_overhead_count,
                "data_transmission_count": data_transmission_count,
                "total_communication_count": reporting_overhead_count + data_transmission_count,
            }
        )

    dt_collision_events = [dict_to_collision_event(row) for row in dt_events]
    dt_episodes = build_collision_episodes(dt_collision_events, collision_config.merge_gap_slots)
    episode_metric_rows = build_episode_detection_metrics(
        truth_episodes=truth_episodes,
        dt_events=dt_events,
        freshness_k_slots=freshness_k_slots,
        slot_ms=metadata["slot_ms"],
    )
    false_alarm_rows = build_false_alarm_rows(
        dt_episodes=dt_episodes,
        truth_episodes=truth_episodes,
    )
    summary = build_summary(
        trace_path=trace_path,
        metadata_path=metadata_path,
        scheduler_name=scheduler_name,
        seed=seed,
        metadata=metadata,
        start_slot=eval_start_slot,
        end_slot=eval_end_slot,
        truth_episodes=truth_episodes,
        dt_episodes=dt_episodes,
        episode_metric_rows=episode_metric_rows,
        false_alarm_rows=false_alarm_rows,
        early_deadline_slots=early_deadline_slots,
        freshness_k_slots=freshness_k_slots,
        aoi_threshold_ms=aoi_threshold_ms,
        freshness_slot_rows=freshness_slot_rows,
        freshness_device_rows=freshness_device_rows,
        total_reporting_overhead=total_reporting_overhead,
        total_data_transmissions=total_data_transmissions,
    )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    write_collision_events(output_path / "truth_collision_events.csv", truth_events)
    write_collision_episodes(output_path / "truth_collision_episodes.csv", truth_episodes)
    write_dt_events(output_path / "dt_collision_events.csv", dt_events)
    write_collision_episodes(output_path / "dt_collision_episodes.csv", dt_episodes)
    write_csv(output_path / "episode_detection_metrics.csv", episode_metric_rows)
    write_csv(output_path / "false_alarm_episodes.csv", false_alarm_rows)
    write_csv(output_path / "pair_state_timeseries.csv", pair_state_rows)
    write_csv(output_path / "freshness_slot_metrics.csv", freshness_slot_rows)
    write_csv(output_path / "freshness_device_aoi.csv", freshness_device_rows)
    write_csv(output_path / "slot_collision_eval.csv", slot_rows)
    write_json(output_path / "collision_detection_summary.json", summary)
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
    selected_packet: Packet,
    selected_peak_aoi_ms: float,
    selected_peak_aoi_slots: int,
    aoi_threshold_ms: float,
) -> Tuple[List[dict], dict]:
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
        is_selected = device_id == selected_packet.device_id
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
                "peak_aoi_ms": f"{selected_peak_aoi_ms:.3f}" if is_selected else "",
                "peak_aoi_slots": selected_peak_aoi_slots if is_selected else "",
                "dt_packet_id": twin.packet_id_for(device_id),
                "candidate_packet_id": packet.packet_id,
                "candidate_generation_slot": packet.slot_index,
            }
        )

    slot_summary = {
        "slot_index": slot.slot_index,
        "slot_elapsed_ms": slot.slot_elapsed_ms,
        "selected_device_id": selected_packet.device_id,
        "selected_packet_id": selected_packet.packet_id,
        "selected_peak_aoi_ms": f"{selected_peak_aoi_ms:.3f}",
        "selected_peak_aoi_slots": selected_peak_aoi_slots,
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


def build_summary(
    trace_path: str,
    metadata_path: str,
    scheduler_name: str,
    seed: int,
    metadata: dict,
    start_slot: int,
    end_slot: int,
    truth_episodes: List[CollisionEpisode],
    dt_episodes: List[CollisionEpisode],
    episode_metric_rows: List[dict],
    false_alarm_rows: List[dict],
    early_deadline_slots: Sequence[int],
    freshness_k_slots: int,
    aoi_threshold_ms: float,
    freshness_slot_rows: List[dict],
    freshness_device_rows: List[dict],
    total_reporting_overhead: int,
    total_data_transmissions: int,
) -> dict:
    detected_rows = [row for row in episode_metric_rows if int(row["detected"]) == 1]
    delay_slots = [int(row["detection_delay_slots"]) for row in detected_rows]
    pair_skews = [int(row["pair_skew_slots_at_detection"]) for row in detected_rows]
    pair_max_ages = [int(row["pair_max_age_slots_at_detection"]) for row in detected_rows]
    truth_count = len(truth_episodes)
    detected_count = len(detected_rows)
    missed_count = truth_count - detected_count
    evaluated_slot_count = end_slot - start_slot + 1
    freshness_summary = build_freshness_summary(
        freshness_slot_rows=freshness_slot_rows,
        freshness_device_rows=freshness_device_rows,
    )

    summary = {
        "scheduler": scheduler_name,
        "seed": seed,
        "trace_path": trace_path,
        "metadata_path": metadata_path,
        "start_slot": start_slot,
        "end_slot": end_slot,
        "evaluated_slot_count": evaluated_slot_count,
        "device_count": len(metadata["device_ids"]),
        "slot_ms": metadata["slot_ms"],
        "freshness_k_slots": freshness_k_slots,
        "aoi_threshold_ms": aoi_threshold_ms,
        "truth_episode_count": truth_count,
        "dt_episode_count": len(dt_episodes),
        "detected_episode_count": detected_count,
        "missed_episode_count": missed_count,
        "detection_rate": safe_ratio(detected_count, truth_count),
        "miss_rate": safe_ratio(missed_count, truth_count),
        "mean_detection_delay_slots": mean(delay_slots) if delay_slots else None,
        "max_detection_delay_slots": max(delay_slots) if delay_slots else None,
        "mean_detection_delay_ms": mean(delay_slots) * metadata["slot_ms"] if delay_slots else None,
        "max_detection_delay_ms": max(delay_slots) * metadata["slot_ms"] if delay_slots else None,
        "mean_pair_skew_slots_at_detection": mean(pair_skews) if pair_skews else None,
        "max_pair_skew_slots_at_detection": max(pair_skews) if pair_skews else None,
        "mean_pair_max_age_slots_at_detection": mean(pair_max_ages) if pair_max_ages else None,
        "max_pair_max_age_slots_at_detection": max(pair_max_ages) if pair_max_ages else None,
        "false_alarm_episode_count": len(false_alarm_rows),
        "false_alarm_slot_count": sum(int(row["false_alarm_slot_count"]) for row in false_alarm_rows),
        "total_reporting_overhead": total_reporting_overhead,
        "total_data_transmissions": total_data_transmissions,
        "total_communication_count": total_reporting_overhead + total_data_transmissions,
        "mean_total_communication_per_slot": safe_ratio(
            total_reporting_overhead + total_data_transmissions,
            evaluated_slot_count,
        ),
        **freshness_summary,
    }

    for deadline in early_deadline_slots:
        early_count = sum(1 for delay in delay_slots if delay <= deadline)
        summary[f"early_detection_rate_{deadline}_slots"] = safe_ratio(early_count, truth_count)
        summary[f"early_detected_count_{deadline}_slots"] = early_count
    return summary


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
