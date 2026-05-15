from experiment.models import Packet, SlotFrame
from experiment.schedulers.base import Scheduler
from experiment.twin import DigitalTwin


class RoundRobinScheduler(Scheduler):
    def select(self, slot: SlotFrame, twin: DigitalTwin) -> Packet:
        candidates = self.ordered_candidates(slot)
        if not candidates:
            raise ValueError(f"No packets available in slot {slot.slot_index}")
        index = (slot.slot_index - 1) % len(candidates)
        return candidates[index]
