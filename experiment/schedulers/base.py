from abc import ABC, abstractmethod
from typing import List

from experiment.models import Packet, SlotFrame
from experiment.twin import DigitalTwin


class Scheduler(ABC):
    def __init__(self, device_order: List[str], seed: int = 1):
        self.device_order = list(device_order)
        self.seed = seed

    @abstractmethod
    def select(self, slot: SlotFrame, twin: DigitalTwin) -> Packet:
        raise NotImplementedError

    def reporting_overhead_count(
        self,
        slot: SlotFrame,
        twin: DigitalTwin,
        selected_packet: Packet,
    ) -> int:
        return 0

    def data_transmission_count(self, selected_packet: Packet) -> int:
        return 1

    def ordered_candidates(self, slot: SlotFrame) -> List[Packet]:
        return [
            slot.packets[device_id]
            for device_id in self.device_order
            if device_id in slot.packets
        ]
