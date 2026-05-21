import importlib

from .base import Scheduler
from .delta_like import DeltaLikeScheduler
from .max_aoi import MaxAoIScheduler
from .random_scheduler import RandomScheduler
from .round_robin import RoundRobinScheduler
from .tv_pod_like import TVPoDLikeScheduler


BUILTIN_SCHEDULERS = {
    "round_robin": RoundRobinScheduler,
    "random": RandomScheduler,
    "max_aoi": MaxAoIScheduler,
    "tv_pod_like": TVPoDLikeScheduler,
    "delta_like": DeltaLikeScheduler,
}


def create_scheduler(name: str, device_order, seed: int = 1) -> Scheduler:
    normalized = name.lower().replace("-", "_")
    scheduler_class = BUILTIN_SCHEDULERS.get(normalized)
    if scheduler_class is None:
        scheduler_class = load_scheduler_class(name)
    return scheduler_class(device_order, seed=seed)


def load_scheduler_class(name: str):
    if ":" not in name:
        builtins = ", ".join(sorted(BUILTIN_SCHEDULERS))
        raise ValueError(
            f"Unknown scheduler: {name}. Use one of [{builtins}] or a custom 'module:Class'."
        )

    module_name, class_name = name.split(":", 1)
    module = importlib.import_module(module_name)
    scheduler_class = getattr(module, class_name)
    if not issubclass(scheduler_class, Scheduler):
        raise TypeError(f"Custom scheduler must inherit Scheduler: {name}")
    return scheduler_class


__all__ = [
    "Scheduler",
    "RoundRobinScheduler",
    "RandomScheduler",
    "MaxAoIScheduler",
    "TVPoDLikeScheduler",
    "DeltaLikeScheduler",
    "create_scheduler",
    "load_scheduler_class",
]
