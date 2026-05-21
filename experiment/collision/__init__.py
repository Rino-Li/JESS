"""Collision detection utilities for AGV digital-twin experiments."""

from .detector import detect_slot_collisions, run_collision_detection
from .evaluate import run_collision_evaluation
from .geometry import has_body_overlap, is_within_warning_distance
from .models import CollisionConfig, CollisionEpisode, CollisionEvent, Pose2D

__all__ = [
    "CollisionConfig",
    "CollisionEpisode",
    "CollisionEvent",
    "Pose2D",
    "detect_slot_collisions",
    "has_body_overlap",
    "is_within_warning_distance",
    "run_collision_detection",
    "run_collision_evaluation",
]
