from dataclasses import dataclass
from typing import Optional

from experiment.collision.models import CollisionConfig


@dataclass(frozen=True)
class ThresholdConfig:
    node_error_threshold: float
    group_error_threshold: float
    group_aoii_threshold_slots: float
    active_risk_distance_mm: float


def resolve_thresholds(
    collision_config: CollisionConfig,
    freshness_k_slots: int,
    node_error_threshold: float,
    group_error_threshold: Optional[float] = None,
    group_aoii_threshold_slots: Optional[float] = None,
    active_risk_distance_mm: Optional[float] = None,
) -> ThresholdConfig:
    """Resolve task thresholds shared by schedulers and evaluators.

    The default proxy group threshold intentionally stays equal to
    `2 * freshness_k_slots`: for the current pair-risk experiment, this is the
    discrete two-node instance of the paper's shared group threshold g_k.
    """
    resolved_group_error_threshold = (
        group_error_threshold
        if group_error_threshold is not None
        else float(node_error_threshold * 2.0)
    )
    resolved_group_aoii_threshold_slots = (
        group_aoii_threshold_slots
        if group_aoii_threshold_slots is not None
        else float(freshness_k_slots * 2.0)
    )
    resolved_active_risk_distance_mm = (
        active_risk_distance_mm
        if active_risk_distance_mm is not None
        else float(collision_config.warning_distance_mm * 2.0)
    )
    return ThresholdConfig(
        node_error_threshold=float(node_error_threshold),
        group_error_threshold=float(resolved_group_error_threshold),
        group_aoii_threshold_slots=float(resolved_group_aoii_threshold_slots),
        active_risk_distance_mm=float(resolved_active_risk_distance_mm),
    )
