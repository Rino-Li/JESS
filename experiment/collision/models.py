from dataclasses import dataclass


@dataclass(frozen=True)
class Pose2D:
    agv_id: str
    x_mm: float
    y_mm: float
    yaw_deg: float


@dataclass(frozen=True)
class CollisionConfig:
    agv_length_mm: float = 1200.0
    agv_width_mm: float = 700.0
    safety_margin_mm: float = 100.0
    warning_distance_mm: float = 1000.0
    merge_gap_slots: int = 2


@dataclass(frozen=True)
class CollisionEvent:
    slot_index: int
    slot_elapsed_ms: int
    agv_a: str
    agv_b: str
    center_distance_mm: float
    body_overlap: bool
    warning_distance: bool

    @property
    def pair_key(self) -> str:
        return f"{self.agv_a}|{self.agv_b}"


@dataclass(frozen=True)
class CollisionEpisode:
    episode_id: int
    risk_type: str
    agv_a: str
    agv_b: str
    start_slot: int
    end_slot: int
    start_elapsed_ms: int
    end_elapsed_ms: int
    duration_slots: int
    min_center_distance_mm: float
    event_slot_count: int
