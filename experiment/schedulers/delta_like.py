import os

from experiment.models import Packet, SlotFrame
from experiment.schedulers.base import Scheduler
from experiment.twin import DigitalTwin


class DeltaLikeScheduler(Scheduler):
    """AoII-threshold baseline inspired by DELTA.

    The original DELTA protocol is distributed and uses public feedback to infer
    AoII ranks. This centralized offline adaptation uses the same principle at
    the scheduler level: prioritize nodes whose semantic error is above a
    threshold, otherwise fall back to Max-AoI.
    """

    def __init__(self, device_order, seed: int = 1):
        super().__init__(device_order, seed=seed)
        self.aoii_threshold = float(os.getenv("DELTA_AOII_THRESHOLD", "500.0"))
        self.yaw_weight_mm_per_deg = float(os.getenv("DELTA_YAW_WEIGHT_MM_PER_DEG", "5.0"))

    def select(self, slot: SlotFrame, twin: DigitalTwin) -> Packet:
        candidates = self.ordered_candidates(slot)
        if not candidates:
            raise ValueError(f"No packets available in slot {slot.slot_index}")

        aoii = {
            packet.device_id: twin.semantic_error_for(
                packet,
                yaw_weight_mm_per_deg=self.yaw_weight_mm_per_deg,
            )
            for packet in candidates
        }
        urgent = [
            packet for packet in candidates if aoii[packet.device_id] >= self.aoii_threshold
        ]
        if urgent:
            return max(urgent, key=lambda packet: aoii[packet.device_id])

        pre_slot_aoi = twin.pre_slot_aoi_by_device(slot.slot_start_unix)
        return max(candidates, key=lambda packet: pre_slot_aoi[packet.device_id])
