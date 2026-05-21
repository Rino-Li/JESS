import math
from typing import Iterable, List, Tuple

from .models import CollisionConfig, Pose2D

Point = Tuple[float, float]


def center_distance_mm(first_pose: Pose2D, second_pose: Pose2D) -> float:
    return math.hypot(first_pose.x_mm - second_pose.x_mm, first_pose.y_mm - second_pose.y_mm)


def rectangle_corners(pose: Pose2D, config: CollisionConfig) -> List[Point]:
    yaw_rad = math.radians(pose.yaw_deg)
    forward_x, forward_y = math.cos(yaw_rad), math.sin(yaw_rad)
    side_x, side_y = -forward_y, forward_x
    half_length = config.agv_length_mm / 2.0 + config.safety_margin_mm
    half_width = config.agv_width_mm / 2.0 + config.safety_margin_mm

    return [
        (
            pose.x_mm + forward_sign * half_length * forward_x + side_sign * half_width * side_x,
            pose.y_mm + forward_sign * half_length * forward_y + side_sign * half_width * side_y,
        )
        for forward_sign, side_sign in ((1, 1), (1, -1), (-1, -1), (-1, 1))
    ]


def projection_range(points: Iterable[Point], axis: Point) -> Tuple[float, float]:
    projections = [point[0] * axis[0] + point[1] * axis[1] for point in points]
    return min(projections), max(projections)


def rectangles_overlap(first_corners: List[Point], second_corners: List[Point]) -> bool:
    axes = []
    for corners in (first_corners, second_corners):
        for index in (0, 1):
            start = corners[index]
            end = corners[(index + 1) % len(corners)]
            edge_x = end[0] - start[0]
            edge_y = end[1] - start[1]
            length = math.hypot(edge_x, edge_y)
            if length > 0.0:
                axes.append((-edge_y / length, edge_x / length))

    for axis in axes:
        first_min, first_max = projection_range(first_corners, axis)
        second_min, second_max = projection_range(second_corners, axis)
        if first_max < second_min or second_max < first_min:
            return False
    return True


def has_body_overlap(first_pose: Pose2D, second_pose: Pose2D, config: CollisionConfig) -> bool:
    return rectangles_overlap(
        rectangle_corners(first_pose, config),
        rectangle_corners(second_pose, config),
    )


def is_within_warning_distance(first_pose: Pose2D, second_pose: Pose2D, config: CollisionConfig) -> bool:
    return center_distance_mm(first_pose, second_pose) <= config.warning_distance_mm
