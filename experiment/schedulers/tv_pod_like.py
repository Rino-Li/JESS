import os
import random
from typing import Dict, List

from experiment.models import Packet, SlotFrame
from experiment.schedulers.base import Scheduler
from experiment.twin import DigitalTwin


class TVPoDLikeScheduler(Scheduler):
    """Threshold-based VAoI-aware Power-of-d baseline.

    This is an experiment-platform adaptation of TV-PoD. It samples d devices,
    prefers sampled devices whose unsynchronized version count exceeds gamma,
    and selects the largest VAoI with device-order tie breaking.
    """

    def __init__(self, device_order, seed: int = 1):
        super().__init__(device_order, seed=seed)
        self.random = random.Random(seed)
        self.sample_size = int(os.getenv("TV_POD_D", "3"))
        self.threshold = int(os.getenv("TV_POD_GAMMA", "1"))
        self.physical_versions: Dict[str, int] = {device_id: 0 for device_id in self.device_order}
        self.twin_versions: Dict[str, int] = {device_id: 0 for device_id in self.device_order}
        self._last_slot_index = None
        self._last_reporting_count = 0

    def select(self, slot: SlotFrame, twin: DigitalTwin) -> Packet:
        candidates = self.ordered_candidates(slot)
        if not candidates:
            raise ValueError(f"No packets available in slot {slot.slot_index}")

        self._advance_versions(slot, candidates)
        sample_count = min(max(self.sample_size, 1), len(candidates))
        sampled = self.random.sample(candidates, sample_count)
        sampled = self._sort_by_device_order(sampled)
        vaoi = self._vaoi_by_device(sampled)
        eligible = [
            packet for packet in sampled if vaoi[packet.device_id] >= self.threshold
        ]
        self._last_reporting_count = len(eligible)

        selection_pool = eligible if eligible else sampled
        selected = max(selection_pool, key=lambda packet: vaoi[packet.device_id])
        self.twin_versions[selected.device_id] = self.physical_versions[selected.device_id]
        return selected

    def reporting_overhead_count(
        self,
        slot: SlotFrame,
        twin: DigitalTwin,
        selected_packet: Packet,
    ) -> int:
        return self._last_reporting_count

    def _advance_versions(self, slot: SlotFrame, candidates: List[Packet]) -> None:
        if self._last_slot_index == slot.slot_index:
            return

        for packet in candidates:
            if packet.observed_in_slot:
                self.physical_versions[packet.device_id] += 1
        self._last_slot_index = slot.slot_index

    def _vaoi_by_device(self, packets: List[Packet]) -> Dict[str, int]:
        return {
            packet.device_id: max(
                self.physical_versions[packet.device_id]
                - self.twin_versions[packet.device_id],
                0,
            )
            for packet in packets
        }

    def _sort_by_device_order(self, packets: List[Packet]) -> List[Packet]:
        order = {device_id: index for index, device_id in enumerate(self.device_order)}
        return sorted(packets, key=lambda packet: order[packet.device_id])
