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
        )

    def aoi_ms_at(self, device_id: str, current_time_unix: float) -> float:
        record = self.records[device_id]
        return max((current_time_unix - record.generation_time_unix) * 1000.0, 0.0)

    def aoi_slots_at(self, device_id: str, current_slot: int) -> int:
        record = self.records[device_id]
        return max(current_slot - record.generation_slot, 0)

    def packet_id_for(self, device_id: str) -> int:
        return self.records[device_id].packet_id

    def pre_slot_aoi_by_device(self, current_time_unix: float) -> Dict[str, float]:
        return {
            device_id: self.aoi_ms_at(device_id, current_time_unix)
            for device_id in self.device_order
        }

