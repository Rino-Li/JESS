from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Packet:
    packet_id: int
    slot_index: int
    slot_start_unix: float
    slot_end_unix: float
    slot_elapsed_ms: int
    slot_size_ms: int
    topic: str
    device_id: str
    device_type: str
    message_type: str
    correlation_group: str
    source_timestamp_unix: float
    source_age_ms: float
    observed_in_slot: bool
    initial_backfill: bool
    payload_json: str
    x_mm: Optional[float] = None
    y_mm: Optional[float] = None
    z_mm: Optional[float] = None
    yaw_deg: Optional[float] = None
    component_count: Optional[int] = None


@dataclass(frozen=True)
class SlotFrame:
    slot_index: int
    slot_start_unix: float
    slot_end_unix: float
    slot_elapsed_ms: int
    slot_size_ms: int
    packets: Dict[str, Packet]

    @property
    def device_ids(self) -> List[str]:
        return list(self.packets.keys())


@dataclass(frozen=True)
class TwinRecord:
    device_id: str
    packet_id: int
    generation_slot: int
    generation_time_unix: float
    device_type: str
    message_type: str
    x_mm: Optional[float] = None
    y_mm: Optional[float] = None
    yaw_deg: Optional[float] = None
    component_count: Optional[int] = None


@dataclass(frozen=True)
class SimulationConfig:
    trace_path: str
    metadata_path: str
    scheduler_name: str
    output_dir: str
    seed: int = 1
    start_slot: int = 1
    end_slot: Optional[int] = None
    aoi_threshold_ms: float = 1000.0


@dataclass(frozen=True)
class SchedulerContext:
    device_order: List[str]
    seed: int
