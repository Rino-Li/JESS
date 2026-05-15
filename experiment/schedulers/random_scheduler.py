import random

from experiment.models import Packet, SlotFrame
from experiment.schedulers.base import Scheduler
from experiment.twin import DigitalTwin


class RandomScheduler(Scheduler):
    def __init__(self, device_order, seed: int = 1):
        super().__init__(device_order, seed=seed)
        self.random = random.Random(seed)

    def select(self, slot: SlotFrame, twin: DigitalTwin) -> Packet:
        candidates = self.ordered_candidates(slot)
        if not candidates:
            raise ValueError(f"No packets available in slot {slot.slot_index}")
        return self.random.choice(candidates)
