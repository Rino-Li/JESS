import argparse
import json
import math
import random
from collections import deque
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import Dict, List, Optional, Sequence, Tuple

from experiment.collision.detector import build_episodes, detect_slot_collisions
from experiment.collision.evaluate import (
    build_collision_episodes,
    build_episode_detection_metrics,
    build_false_alarm_rows,
    build_freshness_rows,
    build_group_aoii_rows,
    detect_dt_slot_collisions,
    dict_to_collision_event,
    packet_center_distance_mm,
    validate_frames,
    write_collision_episodes,
    write_collision_events,
    write_csv,
    write_dt_events,
    write_json,
)
from experiment.collision.models import CollisionConfig
from experiment.data_loader import load_trace
from experiment.models import Packet, SlotFrame
from experiment.thresholds import resolve_thresholds
from experiment.twin import DigitalTwin


PairKey = Tuple[str, str]

from experiment.paths import PROJECT_ROOT, default_trace_paths

DEFAULT_TRACE, DEFAULT_METADATA = default_trace_paths()
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "experiment_results" / "dist_sim"
SUPPORTED_DISTRIBUTED_METHODS = {"ours_dist"}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run price-guided distributed belief-rescue simulation."
    )
    parser.add_argument("--trace", default=DEFAULT_TRACE)
    parser.add_argument("--metadata", default=DEFAULT_METADATA)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument(
        "--method",
        choices=sorted(SUPPORTED_DISTRIBUTED_METHODS),
        default="ours_dist",
    )
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--start-slot", type=int, default=1)
    parser.add_argument("--end-slot", type=int, default=None)
    parser.add_argument("--freshness-k-slots", type=int, default=2)
    parser.add_argument("--early-deadline-slots", type=int, nargs="+", default=[3, 5, 10])
    parser.add_argument("--aoi-threshold-ms", type=float, default=1000.0)
    parser.add_argument("--group-aoii-threshold-slots", type=float, default=None)
    parser.add_argument("--group-error-threshold", type=float, default=None)
    parser.add_argument("--node-error-threshold", type=float, default=500.0)
    parser.add_argument("--group-yaw-weight-mm-per-deg", type=float, default=5.0)
    parser.add_argument("--active-risk-distance-mm", type=float, default=None)
    parser.add_argument("--target-load", type=float, default=0.95)
    parser.add_argument(
        "--target-contention",
        type=float,
        default=4.0,
        help="Target average number of contention entrants per slot for price updates.",
    )
    parser.add_argument("--price-eta", type=float, default=0.05)
    parser.add_argument("--price-window", type=int, default=50)
    parser.add_argument("--initial-price", type=float, default=0.0)
    parser.add_argument("--fixed-price", type=float, default=None)
    parser.add_argument("--packets-per-slot", type=int, default=1)
    parser.add_argument("--link-success-prob", type=float, default=1.0)
    parser.add_argument("--ack-erasure-prob", type=float, default=0.0)
    parser.add_argument("--rescue-value", type=float, default=1000.0)
    parser.add_argument("--preventive-kappa", type=float, default=1.0)
    parser.add_argument("--aoi-guard-weight", type=float, default=0.0)
    parser.add_argument("--aoi-guard-floor-slots", type=float, default=0.0)
    parser.add_argument("--aoi-guard-cap-slots", type=float, default=0.0)
    parser.add_argument("--starvation-bonus", type=float, default=0.0)
    parser.add_argument(
        "--disable-singleton-groups",
        action="store_true",
        help="Disable single-node AoII fallback groups for non-active-risk devices.",
    )
    parser.add_argument("--cw-min", type=float, default=1.0)
    parser.add_argument("--cw0", type=float, default=32.0)
    parser.add_argument("--cw-rho", type=float, default=1.0)
    parser.add_argument("--delta-mm", type=float, default=None)
    parser.add_argument("--agv-length-mm", type=float, default=1200.0)
    parser.add_argument("--agv-width-mm", type=float, default=700.0)
    parser.add_argument("--safety-margin-mm", type=float, default=100.0)
    parser.add_argument("--warning-distance-mm", type=float, default=1000.0)
    parser.add_argument("--merge-gap-slots", type=int, default=2)
    return parser.parse_args()


def main():
    args = parse_args()
    collision_config = CollisionConfig(
        agv_length_mm=args.agv_length_mm,
        agv_width_mm=args.agv_width_mm,
        safety_margin_mm=args.safety_margin_mm,
        warning_distance_mm=args.warning_distance_mm,
        merge_gap_slots=args.merge_gap_slots,
    )
    summary = run_distributed_simulation(
        trace_path=args.trace,
        metadata_path=args.metadata,
        output_dir=args.output_dir,
        method=args.method,
        seed=args.seed,
        start_slot=args.start_slot,
        end_slot=args.end_slot,
        collision_config=collision_config,
        freshness_k_slots=args.freshness_k_slots,
        early_deadline_slots=args.early_deadline_slots,
        aoi_threshold_ms=args.aoi_threshold_ms,
        group_aoii_threshold_slots=args.group_aoii_threshold_slots,
        group_error_threshold=args.group_error_threshold,
        node_error_threshold=args.node_error_threshold,
        group_yaw_weight_mm_per_deg=args.group_yaw_weight_mm_per_deg,
        active_risk_distance_mm=args.active_risk_distance_mm,
        target_load=args.target_load,
        target_contention=args.target_contention,
        price_eta=args.price_eta,
        price_window=args.price_window,
        initial_price=args.initial_price,
        fixed_price=args.fixed_price,
        packets_per_slot=args.packets_per_slot,
        link_success_prob=args.link_success_prob,
        ack_erasure_prob=args.ack_erasure_prob,
        rescue_value=args.rescue_value,
        preventive_kappa=args.preventive_kappa,
        aoi_guard_weight=args.aoi_guard_weight,
        aoi_guard_floor_slots=args.aoi_guard_floor_slots,
        aoi_guard_cap_slots=args.aoi_guard_cap_slots,
        starvation_bonus=args.starvation_bonus,
        include_singleton_groups=not args.disable_singleton_groups,
        cw_min=args.cw_min,
        cw0=args.cw0,
        cw_rho=args.cw_rho,
        delta_mm=args.delta_mm,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def run_distributed_simulation(
    trace_path: str,
    metadata_path: str,
    output_dir: str,
    method: str,
    seed: int,
    start_slot: int,
    end_slot: Optional[int],
    collision_config: CollisionConfig,
    freshness_k_slots: int = 2,
    early_deadline_slots: Sequence[int] = (3, 5, 10),
    aoi_threshold_ms: float = 1000.0,
    group_aoii_threshold_slots: Optional[float] = None,
    group_error_threshold: Optional[float] = None,
    node_error_threshold: float = 500.0,
    group_yaw_weight_mm_per_deg: float = 5.0,
    active_risk_distance_mm: Optional[float] = None,
    target_load: float = 0.95,
    target_contention: float = 4.0,
    price_eta: float = 0.05,
    price_window: int = 50,
    initial_price: float = 0.0,
    fixed_price: Optional[float] = None,
    packets_per_slot: int = 1,
    link_success_prob: float = 1.0,
    ack_erasure_prob: float = 0.0,
    rescue_value: float = 1000.0,
    preventive_kappa: float = 1.0,
    aoi_guard_weight: float = 0.0,
    aoi_guard_floor_slots: float = 0.0,
    aoi_guard_cap_slots: float = 0.0,
    starvation_bonus: float = 0.0,
    include_singleton_groups: bool = True,
    cw_min: float = 1.0,
    cw0: float = 32.0,
    cw_rho: float = 1.0,
    delta_mm: Optional[float] = None,
) -> dict:
    if method not in SUPPORTED_DISTRIBUTED_METHODS:
        raise ValueError(f"Unsupported distributed method: {method}")
    if packets_per_slot < 1:
        raise ValueError("packets_per_slot must be at least 1")
    rng = random.Random(seed)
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

    thresholds = resolve_thresholds(
        collision_config=collision_config,
        freshness_k_slots=freshness_k_slots,
        node_error_threshold=node_error_threshold,
        group_error_threshold=group_error_threshold,
        group_aoii_threshold_slots=group_aoii_threshold_slots,
        active_risk_distance_mm=active_risk_distance_mm,
    )
    delta_mm = thresholds.node_error_threshold if delta_mm is None else delta_mm
    source_stats = calibrate_source_dynamics(frames, device_order)

    eval_frames = [frames_by_slot[index] for index in range(eval_start_slot, eval_end_slot + 1)]
    truth_events = []
    for frame in eval_frames:
        truth_events.extend(detect_slot_collisions(frame, collision_config))
    truth_episodes = build_collision_episodes(truth_events, collision_config.merge_gap_slots)

    twin = DigitalTwin(device_order)
    twin.warm_start(frames_by_slot[0].packets.values())
    local_generation_slots = {
        observer: {
            device_id: twin.record_for(device_id).generation_slot
            for device_id in device_order
        }
        for observer in device_order
    }

    dt_events: List[dict] = []
    pair_state_rows: List[dict] = []
    slot_rows: List[dict] = []
    freshness_slot_rows: List[dict] = []
    freshness_device_rows: List[dict] = []
    group_aoii_rows: List[dict] = []
    competition_rows: List[dict] = []
    price_rows: List[dict] = []
    group_theta_by_pair: Dict[PairKey, int] = {}
    proxy_group_theta_by_pair: Dict[PairKey, int] = {}
    successes = deque(maxlen=max(price_window, 1))
    contention_loads = deque(maxlen=max(price_window, 1))
    price = fixed_price if fixed_price is not None else initial_price
    total_data_transmissions = 0
    total_attempts = 0
    total_collisions = 0
    total_ack_broadcasts = 0
    total_ack_erased = 0
    belief_errors: List[float] = []

    for slot_index in range(eval_start_slot, eval_end_slot + 1):
        slot = frames_by_slot[slot_index]
        channel_load_estimate = mean(successes) if successes else 0.0
        contention_load_estimate = mean(contention_loads) if contention_loads else 0.0
        if fixed_price is None:
            price = max(price + price_eta * (contention_load_estimate - target_contention), 0.0)
        decisions = build_dist_decisions(
            slot=slot,
            twin=twin,
            device_order=device_order,
            local_generation_slots=local_generation_slots,
            source_stats=source_stats,
            method=method,
            price=price,
            link_success_prob=link_success_prob,
            rescue_value=rescue_value,
            preventive_kappa=preventive_kappa,
            aoi_guard_weight=aoi_guard_weight,
            aoi_guard_floor_slots=aoi_guard_floor_slots,
            aoi_guard_cap_slots=aoi_guard_cap_slots,
            starvation_bonus=starvation_bonus,
            include_singleton_groups=include_singleton_groups,
            group_threshold_slots=thresholds.group_aoii_threshold_slots,
            node_error_threshold=thresholds.node_error_threshold,
            yaw_weight_mm_per_deg=group_yaw_weight_mm_per_deg,
            active_risk_distance_mm=thresholds.active_risk_distance_mm,
            delta_mm=delta_mm,
            cw_min=cw_min,
            cw0=cw0,
            cw_rho=cw_rho,
            rng=rng,
        )
        contenders = [decision for decision in decisions if decision["contends"]]
        contention_loads.append(len(contenders))
        selected_decisions = choose_csma_winners(contenders, packets_per_slot, rng)
        total_attempts += len(contenders)
        total_collisions += max(len(contenders) - packets_per_slot, 0)

        selected_packets = []
        selected_peak_aoi = {}
        for selected_decision in selected_decisions:
            if rng.random() > link_success_prob:
                continue
            selected_packet = slot.packets[selected_decision["device_id"]]
            selected_peak_aoi[selected_packet.device_id] = (
                twin.aoi_ms_at(selected_packet.device_id, slot.slot_end_unix),
                twin.aoi_slots_at(selected_packet.device_id, slot.slot_index + 1),
            )
            twin.update(selected_packet)
            selected_packets.append(selected_packet)
            total_data_transmissions += 1
            total_ack_broadcasts += 1
            total_ack_erased += broadcast_ack(
                selected_packet=selected_packet,
                local_generation_slots=local_generation_slots,
                device_order=device_order,
                ack_erasure_prob=ack_erasure_prob,
                rng=rng,
            )
        success_count = len(selected_packets)
        successes.append(success_count / packets_per_slot)

        slot_dt_events = detect_dt_slot_collisions(slot, twin, collision_config)
        dt_events.extend(slot_dt_events)
        pair_state_rows.extend(build_pair_state_rows_safe(slot, twin, collision_config, truth_events, slot_dt_events))
        device_rows, slot_freshness_summary = build_freshness_rows(
            slot=slot,
            twin=twin,
            device_order=device_order,
            selected_packets=selected_packets,
            selected_peak_aoi=selected_peak_aoi,
            aoi_threshold_ms=aoi_threshold_ms,
        )
        freshness_device_rows.extend(device_rows)
        freshness_slot_rows.append(slot_freshness_summary)
        group_rows = build_group_aoii_rows(
            slot=slot,
            twin=twin,
            group_theta_by_pair=group_theta_by_pair,
            proxy_group_theta_by_pair=proxy_group_theta_by_pair,
            group_aoii_threshold_slots=thresholds.group_aoii_threshold_slots,
            group_error_threshold=thresholds.group_error_threshold,
            node_error_threshold=thresholds.node_error_threshold,
            yaw_weight_mm_per_deg=group_yaw_weight_mm_per_deg,
            active_risk_distance_mm=thresholds.active_risk_distance_mm,
        )
        group_aoii_rows.extend(group_rows)
        belief_errors.extend(row["belief_abs_error"] for row in decisions if row["belief_abs_error"] != "")
        competition_rows.extend(
            flatten_decision(
                slot,
                decision,
                {packet.device_id for packet in selected_packets},
            )
            for decision in decisions
        )
        price_rows.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "lambda": f"{price:.6f}",
                "load_estimate": f"{contention_load_estimate:.6f}",
                "contention_load_estimate": f"{contention_load_estimate:.6f}",
                "target_contention": f"{target_contention:.6f}",
                "channel_load_estimate": f"{channel_load_estimate:.6f}",
                "target_load": f"{target_load:.6f}",
                "contender_count": len(contenders),
                "success": success_count,
                "selected_device_id": " ".join(packet.device_id for packet in selected_packets),
            }
        )
        slot_rows.append(
            {
                "slot_index": slot.slot_index,
                "slot_elapsed_ms": slot.slot_elapsed_ms,
                "selected_device_id": " ".join(packet.device_id for packet in selected_packets),
                "selected_packet_id": " ".join(str(packet.packet_id) for packet in selected_packets),
                "dt_collision_event_count": len(slot_dt_events),
                "mean_aoi_ms": slot_freshness_summary["mean_aoi_ms"],
                "max_aoi_ms": slot_freshness_summary["max_aoi_ms"],
                "agv_mean_aoi_ms": slot_freshness_summary["agv_mean_aoi_ms"],
                "agv_max_aoi_ms": slot_freshness_summary["agv_max_aoi_ms"],
                "aoi_violation_ratio": slot_freshness_summary["aoi_violation_ratio"],
                "lambda": f"{price:.6f}",
                "contender_count": len(contenders),
                "data_transmission_count": success_count,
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
    summary = build_dist_summary(
        trace_path=trace_path,
        metadata_path=metadata_path,
        method=method,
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
        group_aoii_rows=group_aoii_rows,
        total_attempts=total_attempts,
        total_collisions=total_collisions,
        total_data_transmissions=total_data_transmissions,
        total_ack_broadcasts=total_ack_broadcasts,
        total_ack_erased=total_ack_erased,
        final_price=price,
        belief_errors=belief_errors,
        target_load=target_load,
        target_contention=target_contention,
        ack_erasure_prob=ack_erasure_prob,
        link_success_prob=link_success_prob,
        include_singleton_groups=include_singleton_groups,
        fixed_price=fixed_price,
        packets_per_slot=packets_per_slot,
        thresholds=thresholds,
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
    write_csv(output_path / "group_aoii_metrics.csv", group_aoii_rows)
    write_csv(output_path / "slot_collision_eval.csv", slot_rows)
    write_csv(output_path / "price_timeseries.csv", price_rows)
    write_csv(output_path / "competition_timeseries.csv", competition_rows)
    write_json(output_path / "collision_detection_summary.json", summary)
    return summary


def build_dist_decisions(
    slot: SlotFrame,
    twin: DigitalTwin,
    device_order: List[str],
    local_generation_slots: Dict[str, Dict[str, int]],
    source_stats: Dict[str, dict],
    method: str,
    price: float,
    link_success_prob: float,
    rescue_value: float,
    preventive_kappa: float,
    aoi_guard_weight: float,
    aoi_guard_floor_slots: float,
    aoi_guard_cap_slots: float,
    starvation_bonus: float,
    include_singleton_groups: bool,
    group_threshold_slots: float,
    node_error_threshold: float,
    yaw_weight_mm_per_deg: float,
    active_risk_distance_mm: float,
    delta_mm: float,
    cw_min: float,
    cw0: float,
    cw_rho: float,
    rng: random.Random,
) -> List[dict]:

    agv_packets = [
        packet
        for packet in slot.packets.values()
        if packet.device_type == "agv" and packet.message_type == "pose"
    ]
    active_pairs = [
        (first.device_id, second.device_id)
        for first, second in combinations(sorted(agv_packets, key=lambda p: p.device_id), 2)
        if packet_center_distance_mm(first, second) <= active_risk_distance_mm
    ]
    active_members = {device_id for pair in active_pairs for device_id in pair}
    error_flags = {
        packet.device_id: (
            twin.semantic_error_for(packet, yaw_weight_mm_per_deg=yaw_weight_mm_per_deg)
            > node_error_threshold
        )
        for packet in slot.packets.values()
    }
    true_aoi = {
        packet.device_id: twin.aoi_slots_at(packet.device_id, slot.slot_index)
        for packet in slot.packets.values()
    }
    decisions = []
    for packet in sorted(slot.packets.values(), key=lambda p: p.device_id):
        if packet.device_id not in active_members and not include_singleton_groups:
            continue
        own_aoi = true_aoi[packet.device_id]
        own_error = error_flags.get(packet.device_id, False)
        score = preventive_kappa * own_aoi if own_error else 0.0
        aoi_guard_term = 0.0
        starvation_term = 0.0
        if aoi_guard_weight > 0.0 and packet.device_type == "agv":
            guard_floor = max(aoi_guard_floor_slots, 0.0)
            if aoi_guard_cap_slots > guard_floor:
                guarded_aoi = min(float(own_aoi), aoi_guard_cap_slots) - guard_floor
            else:
                guarded_aoi = float(own_aoi) - guard_floor
            aoi_guard_term = aoi_guard_weight * max(guarded_aoi, 0.0)
            score += aoi_guard_term
        if (
            starvation_bonus > 0.0
            and packet.device_type == "agv"
            and aoi_guard_cap_slots > 0.0
            and own_aoi >= aoi_guard_cap_slots
        ):
            starvation_term = starvation_bonus
            score += starvation_term
        belief_abs_errors = []
        best_expected_group = 0.0
        best_rescue_probability = 0.0
        for pair in active_pairs:
            if packet.device_id not in pair:
                continue
            other_id = pair[0] if pair[1] == packet.device_id else pair[1]
            other_age = local_aoi_slots(
                local_generation_slots=local_generation_slots,
                observer_id=packet.device_id,
                target_id=other_id,
                current_slot=slot.slot_index,
            )
            other_belief = error_belief(
                age_slots=other_age,
                stats=source_stats.get(other_id, {}),
                delta_mm=delta_mm,
            )
            own_term = own_aoi if own_error else 0
            expected_group = own_term + other_belief * other_age
            rescue_probability = rescue_probability_two_node(
                own_error=own_error,
                own_aoi=own_aoi,
                other_age=other_age,
                other_belief=other_belief,
                group_threshold_slots=group_threshold_slots,
            )
            score += rescue_probability * rescue_value
            best_expected_group = max(best_expected_group, expected_group)
            best_rescue_probability = max(best_rescue_probability, rescue_probability)
            belief_abs_errors.append(abs(other_belief - float(error_flags.get(other_id, False))))
        if include_singleton_groups and packet.device_id not in active_members:
            if own_error and own_aoi > 0:
                score += rescue_value
                best_expected_group = max(best_expected_group, float(own_aoi))
                best_rescue_probability = 1.0
        weight = link_success_prob * score
        contends = weight > price
        backoff = contention_window(
            weight=weight,
            price=price,
            cw_min=cw_min,
            cw0=cw0,
            cw_rho=cw_rho,
        )
        decisions.append(
            {
                "device_id": packet.device_id,
                "packet_id": packet.packet_id,
                "aoi_slots": own_aoi,
                "own_error": int(own_error),
                "benefit": score,
                "aoi_guard_term": aoi_guard_term,
                "starvation_term": starvation_term,
                "weight": weight,
                "price": price,
                "contends": contends,
                "backoff": rng.uniform(0.0, backoff) if contends else "",
                "expected_group_lag": best_expected_group,
                "rescue_probability": best_rescue_probability,
                "belief_abs_error": mean(belief_abs_errors) if belief_abs_errors else "",
            }
        )
    return decisions
















def rescue_probability_two_node(
    own_error: bool,
    own_aoi: int,
    other_age: int,
    other_belief: float,
    group_threshold_slots: float,
) -> float:
    if not own_error or own_aoi <= 0:
        return 0.0
    without_other = own_aoi
    with_other = own_aoi + other_age
    probability = 0.0
    if without_other > group_threshold_slots and without_other - own_aoi <= group_threshold_slots:
        probability += 1.0 - other_belief
    if with_other > group_threshold_slots and with_other - own_aoi <= group_threshold_slots:
        probability += other_belief
    return min(max(probability, 0.0), 1.0)


def error_belief(age_slots: int, stats: dict, delta_mm: float) -> float:
    if age_slots <= 0:
        return 0.0
    l_99 = max(float(stats.get("l_99_mm_per_slot", 0.0)), 1e-6)
    sigma = max(float(stats.get("sigma_mm_per_slot", l_99 / 2.0)), 1e-6)
    worst_case_age = delta_mm / l_99
    if age_slots >= worst_case_age:
        return 1.0
    z = (delta_mm - l_99 * math.sqrt(age_slots)) / (sigma * math.sqrt(age_slots))
    return min(max(1.0 - normal_cdf(z), 0.0), 1.0)


def normal_cdf(value: float) -> float:
    return 0.5 * (1.0 + math.erf(value / math.sqrt(2.0)))


def contention_window(weight: float, price: float, cw_min: float, cw0: float, cw_rho: float) -> float:
    margin = max(weight - price, 0.0)
    return max(cw_min, cw0 / (1.0 + cw_rho * margin))


def choose_csma_winner(contenders: List[dict], rng: random.Random) -> Optional[dict]:
    winners = choose_csma_winners(contenders, 1, rng)
    return winners[0] if winners else None


def choose_csma_winners(contenders: List[dict], capacity: int, rng: random.Random) -> List[dict]:
    if capacity < 1 or not contenders:
        return []
    ranked = sorted(contenders, key=lambda row: (float(row["backoff"]), rng.random()))
    return ranked[:capacity]


def broadcast_ack(
    selected_packet: Packet,
    local_generation_slots: Dict[str, Dict[str, int]],
    device_order: List[str],
    ack_erasure_prob: float,
    rng: random.Random,
) -> int:
    erased_count = 0
    for observer_id in device_order:
        if rng.random() < ack_erasure_prob:
            erased_count += 1
            continue
        local_generation_slots[observer_id][selected_packet.device_id] = selected_packet.slot_index
    return erased_count


def local_aoi_slots(
    local_generation_slots: Dict[str, Dict[str, int]],
    observer_id: str,
    target_id: str,
    current_slot: int,
) -> int:
    return max(current_slot - local_generation_slots[observer_id][target_id], 0)


def flatten_decision(slot: SlotFrame, decision: dict, selected_device_ids: set) -> dict:
    return {
        "slot_index": slot.slot_index,
        "slot_elapsed_ms": slot.slot_elapsed_ms,
        "device_id": decision["device_id"],
        "aoi_slots": decision["aoi_slots"],
        "own_error": decision["own_error"],
        "benefit": f"{decision['benefit']:.6f}",
        "aoi_guard_term": f"{decision['aoi_guard_term']:.6f}",
        "starvation_term": f"{decision['starvation_term']:.6f}",
        "weight": f"{decision['weight']:.6f}",
        "lambda": f"{decision['price']:.6f}",
        "contends": int(decision["contends"]),
        "backoff": f"{decision['backoff']:.6f}" if decision["backoff"] != "" else "",
        "selected": int(decision["device_id"] in selected_device_ids),
        "expected_group_lag": f"{decision['expected_group_lag']:.6f}",
        "rescue_probability": f"{decision['rescue_probability']:.6f}",
        "belief_abs_error": (
            f"{decision['belief_abs_error']:.6f}"
            if decision["belief_abs_error"] != ""
            else ""
        ),
    }


def calibrate_source_dynamics(frames: List[SlotFrame], device_order: List[str]) -> Dict[str, dict]:
    stats = {}
    for device_id in device_order:
        displacements = []
        previous = None
        for frame in frames:
            packet = frame.packets.get(device_id)
            if packet is None or packet.device_type != "agv" or packet.x_mm is None or packet.y_mm is None:
                continue
            current = (packet.x_mm, packet.y_mm)
            if previous is not None:
                displacements.append(math.hypot(current[0] - previous[0], current[1] - previous[1]))
            previous = current
        if not displacements:
            continue
        ordered = sorted(displacements)
        stats[device_id] = {
            "l_max_mm_per_slot": max(ordered),
            "l_99_mm_per_slot": percentile(ordered, 0.99),
            "sigma_mm_per_slot": sample_std(displacements),
            "mean_mm_per_slot": mean(displacements),
        }
    return stats


def percentile(values: List[float], q: float) -> float:
    if not values:
        return 0.0
    index = min(max(int(round((len(values) - 1) * q)), 0), len(values) - 1)
    return values[index]


def sample_std(values: List[float]) -> float:
    if len(values) < 2:
        return 0.0
    avg = mean(values)
    return math.sqrt(sum((value - avg) ** 2 for value in values) / (len(values) - 1))


def build_pair_state_rows_safe(
    slot: SlotFrame,
    twin: DigitalTwin,
    collision_config: CollisionConfig,
    truth_events,
    slot_dt_events,
) -> List[dict]:
    from experiment.collision.evaluate import build_pair_state_rows

    return build_pair_state_rows(slot, twin, collision_config, truth_events, slot_dt_events)


def build_dist_summary(
    trace_path: str,
    metadata_path: str,
    method: str,
    seed: int,
    metadata: dict,
    start_slot: int,
    end_slot: int,
    truth_episodes,
    dt_episodes,
    episode_metric_rows: List[dict],
    false_alarm_rows: List[dict],
    early_deadline_slots: Sequence[int],
    freshness_k_slots: int,
    aoi_threshold_ms: float,
    freshness_slot_rows: List[dict],
    freshness_device_rows: List[dict],
    group_aoii_rows: List[dict],
    total_attempts: int,
    total_collisions: int,
    total_data_transmissions: int,
    total_ack_broadcasts: int,
    total_ack_erased: int,
    final_price: float,
    belief_errors: List[float],
    target_load: float,
    target_contention: float,
    ack_erasure_prob: float,
    link_success_prob: float,
    include_singleton_groups: bool,
    fixed_price: Optional[float],
    packets_per_slot: int,
    thresholds,
) -> dict:
    from experiment.collision.evaluate import (
        build_freshness_summary,
        build_group_aoii_summary,
        build_unrelated_freshness_summary,
        safe_ratio,
    )

    detected_rows = [row for row in episode_metric_rows if int(row["detected"]) == 1]
    delay_slots = [int(row["detection_delay_slots"]) for row in detected_rows]
    pair_skews = [int(row["pair_skew_slots_at_detection"]) for row in detected_rows]
    pair_max_ages = [int(row["pair_max_age_slots_at_detection"]) for row in detected_rows]
    truth_count = len(truth_episodes)
    detected_count = len(detected_rows)
    missed_count = truth_count - detected_count
    evaluated_slot_count = end_slot - start_slot + 1
    summary = {
        "scheduler": method,
        "seed": seed,
        "trace_path": trace_path,
        "metadata_path": metadata_path,
        "start_slot": start_slot,
        "end_slot": end_slot,
        "evaluated_slot_count": evaluated_slot_count,
        "device_count": len(metadata["device_ids"]),
        "slot_ms": metadata["slot_ms"],
        "packets_per_slot": packets_per_slot,
        "freshness_k_slots": freshness_k_slots,
        "aoi_threshold_ms": aoi_threshold_ms,
        "group_aoii_threshold_slots": thresholds.group_aoii_threshold_slots,
        "group_error_threshold": thresholds.group_error_threshold,
        "node_error_threshold": thresholds.node_error_threshold,
        "active_risk_distance_mm": thresholds.active_risk_distance_mm,
        "target_load": target_load,
        "target_contention": target_contention,
        "fixed_price": fixed_price,
        "ack_erasure_prob": ack_erasure_prob,
        "link_success_prob": link_success_prob,
        "include_singleton_groups": include_singleton_groups,
        "final_lambda": final_price,
        "mean_belief_abs_error": mean(belief_errors) if belief_errors else None,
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
        "mean_pair_max_age_slots_at_detection": mean(pair_max_ages) if pair_max_ages else None,
        "false_alarm_episode_count": len(false_alarm_rows),
        "false_alarm_slot_count": sum(int(row["false_alarm_slot_count"]) for row in false_alarm_rows),
        "total_attempts": total_attempts,
        "mean_attempts_per_slot": safe_ratio(total_attempts, evaluated_slot_count),
        "total_csma_losers": total_collisions,
        "total_ack_broadcasts": total_ack_broadcasts,
        "total_ack_erased": total_ack_erased,
        "total_data_transmissions": total_data_transmissions,
        "total_communication_count": total_data_transmissions + total_ack_broadcasts,
        "mean_total_communication_per_slot": safe_ratio(
            total_data_transmissions + total_ack_broadcasts,
            evaluated_slot_count,
        ),
        **build_freshness_summary(freshness_slot_rows, freshness_device_rows),
        **build_group_aoii_summary(group_aoii_rows),
        **build_unrelated_freshness_summary(freshness_device_rows, group_aoii_rows),
    }
    for deadline in early_deadline_slots:
        early_count = sum(1 for delay in delay_slots if delay <= deadline)
        summary[f"early_detection_rate_{deadline}_slots"] = safe_ratio(early_count, truth_count)
        summary[f"early_detected_count_{deadline}_slots"] = early_count
    return summary


if __name__ == "__main__":
    main()
