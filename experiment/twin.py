import math
from typing import Dict, Iterable, List

from .models import Packet, TwinRecord


class DigitalTwin:
    def __init__(self, device_order: List[str]):
        self.device_order = list(device_order)
        self.records: Dict[str, TwinRecord] = {}

    def warm_start(self, packets: Iterable[Packet]) -> None:
        for packet in packets:
            self.update(packet)

    def update(self, packet: Packet) -> None:
        self.records[packet.device_id] = TwinRecord(
            device_id=packet.device_id,
            packet_id=packet.packet_id,
            generation_slot=packet.slot_index,
            generation_time_unix=packet.slot_start_unix,
            device_type=packet.device_type,
            message_type=packet.message_type,
            x_mm=packet.x_mm,
            y_mm=packet.y_mm,
            yaw_deg=packet.yaw_deg,
            component_count=packet.component_count,
        )

    def aoi_ms_at(self, device_id: str, current_time_unix: float) -> float:
        record = self.records[device_id]
        return max((current_time_unix - record.generation_time_unix) * 1000.0, 0.0)

    def aoi_slots_at(self, device_id: str, current_slot: int) -> int:
        record = self.records[device_id]
        return max(current_slot - record.generation_slot, 0)

    def packet_id_for(self, device_id: str) -> int:
        return self.records[device_id].packet_id

    def record_for(self, device_id: str) -> TwinRecord:
        return self.records[device_id]

    def semantic_error_for(self, packet: Packet, yaw_weight_mm_per_deg: float = 5.0) -> float:
        record = self.records[packet.device_id]
        if packet.device_type == "agv" and packet.x_mm is not None and packet.y_mm is not None:
            if record.x_mm is None or record.y_mm is None:
                return 0.0
            position_error = math.hypot(packet.x_mm - record.x_mm, packet.y_mm - record.y_mm)
            if packet.yaw_deg is None or record.yaw_deg is None:
                return position_error
            return position_error + yaw_weight_mm_per_deg * heading_error_deg(
                packet.yaw_deg,
                record.yaw_deg,
            )

        if packet.component_count is not None and record.component_count is not None:
            return float(abs(packet.component_count - record.component_count))

        return 0.0

    def pre_slot_aoi_by_device(self, current_time_unix: float) -> Dict[str, float]:
        return {
            device_id: self.aoi_ms_at(device_id, current_time_unix)
            for device_id in self.device_order
        }


def heading_error_deg(a: float, b: float) -> float:
    delta = (a - b + 180.0) % 360.0 - 180.0
    return abs(delta)
