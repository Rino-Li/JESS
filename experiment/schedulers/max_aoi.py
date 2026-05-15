from experiment.models import Packet, SlotFrame
from experiment.schedulers.base import Scheduler
from experiment.twin import DigitalTwin


class MaxAoIScheduler(Scheduler):
    def select(self, slot: SlotFrame, twin: DigitalTwin) -> Packet:
        candidates = self.ordered_candidates(slot)
        if not candidates:
            raise ValueError(f"No packets available in slot {slot.slot_index}")

        pre_slot_aoi = twin.pre_slot_aoi_by_device(slot.slot_start_unix)
        return max(candidates, key=lambda packet: pre_slot_aoi[packet.device_id])

