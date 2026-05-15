import argparse
import csv
import math
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageTk

try:
    from .visualize_agv import (
        AGV_LENGTH_MM,
        AGV_WIDTH_MM,
        CANVAS_HEIGHT,
        CANVAS_WIDTH,
        FEEDER_COLOR,
        GRID_COLOR,
        ICON_FILES,
        IconManager,
        MAP_COLOR,
        MAP_OUTLINE,
        MAP_REGIONS,
        MANUAL_VIEW_BOUNDS,
        MARGIN,
        PANEL_WIDTH,
        SINK_COLOR,
        STATIONS,
        STATION_OUTLINE,
        TEXT_COLOR,
        WINDOW_TITLE,
        agv_sort_key,
    )
except ImportError:
    from visualize_agv import (
        AGV_LENGTH_MM,
        AGV_WIDTH_MM,
        CANVAS_HEIGHT,
        CANVAS_WIDTH,
        FEEDER_COLOR,
        GRID_COLOR,
        ICON_FILES,
        IconManager,
        MAP_COLOR,
        MAP_OUTLINE,
        MAP_REGIONS,
        MANUAL_VIEW_BOUNDS,
        MARGIN,
        PANEL_WIDTH,
        SINK_COLOR,
        STATIONS,
        STATION_OUTLINE,
        TEXT_COLOR,
        WINDOW_TITLE,
        agv_sort_key,
    )


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRACE = str(PROJECT_ROOT / "data" / "raw" / "raw_trace.csv")
DEFAULT_SPEED = 10.0
DEFAULT_REFRESH_MS = 50


@dataclass
class ReplayPose:
    agv_id: str
    x_mm: float
    y_mm: float
    z_mm: float
    yaw_deg: float
    timestamp: float


def parse_args():
    parser = argparse.ArgumentParser(description="Replay AGV motion from raw_trace.csv")
    parser.add_argument("--input", default=DEFAULT_TRACE, help="Path to raw_trace.csv")
    parser.add_argument("--speed", type=float, default=DEFAULT_SPEED, help="Replay speed multiplier")
    parser.add_argument("--refresh-ms", type=int, default=DEFAULT_REFRESH_MS, help="UI refresh interval in milliseconds")
    return parser.parse_args()


def load_pose_rows(path):
    rows = []
    with Path(path).open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["message_type"] != "pose":
                continue
            rows.append(
                ReplayPose(
                    agv_id=row["device_id"],
                    x_mm=float(row["x_mm"]),
                    y_mm=float(row["y_mm"]),
                    z_mm=float(row["z_mm"]),
                    yaw_deg=float(row["yaw_deg"]),
                    timestamp=float(row["recorded_at_unix"]),
                )
            )
    rows.sort(key=lambda item: item.timestamp)
    return rows


class RawTraceReplayApp:
    def __init__(self, poses, speed, refresh_ms):
        if not poses:
            raise ValueError("No AGV pose rows found in raw trace.")

        self.poses = poses
        self.speed = speed
        self.refresh_ms = refresh_ms
        self.start_timestamp = poses[0].timestamp
        self.end_timestamp = poses[-1].timestamp
        self.current_timestamp = self.start_timestamp
        self.pose_index = 0
        self.current_poses = {}
        self.playing = True

        self.root = tk.Tk()
        self.root.title(f"{WINDOW_TITLE} - Raw Trace Replay")
        self.root.geometry(f"{CANVAS_WIDTH + PANEL_WIDTH}x{CANVAS_HEIGHT}")

        self.canvas = tk.Canvas(self.root, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg="white")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.panel = tk.Frame(self.root, width=PANEL_WIDTH, bg="#F7F7F7")
        self.panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.panel.pack_propagate(False)

        self.status_label = tk.Label(
            self.panel,
            text="Loading trace...",
            justify=tk.LEFT,
            anchor="nw",
            bg="#F7F7F7",
            font=("Consolas", 10),
        )
        self.status_label.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        self.icon_manager = IconManager(ICON_FILES)
        self.fixed_view_bounds = self.normalize_view_bounds(MANUAL_VIEW_BOUNDS)
        self.tk_images = []

        self.root.bind("<space>", self.toggle_play)
        self.root.bind("<Left>", self.step_backward)
        self.root.bind("<Right>", self.step_forward)
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)

    def start(self):
        self.root.after(self.refresh_ms, self.tick)
        self.root.mainloop()

    def tick(self):
        if self.playing:
            self.current_timestamp += self.refresh_ms / 1000.0 * self.speed
            if self.current_timestamp > self.end_timestamp:
                self.current_timestamp = self.end_timestamp
                self.playing = False

        while self.pose_index < len(self.poses) and self.poses[self.pose_index].timestamp <= self.current_timestamp:
            pose = self.poses[self.pose_index]
            self.current_poses[pose.agv_id] = pose
            self.pose_index += 1

        self.draw()
        self.root.after(self.refresh_ms, self.tick)

    def toggle_play(self, event=None):
        self.playing = not self.playing

    def step_forward(self, event=None):
        self.playing = False
        self.current_timestamp = min(self.current_timestamp + 0.5, self.end_timestamp)
        while self.pose_index < len(self.poses) and self.poses[self.pose_index].timestamp <= self.current_timestamp:
            pose = self.poses[self.pose_index]
            self.current_poses[pose.agv_id] = pose
            self.pose_index += 1
        self.draw()

    def step_backward(self, event=None):
        self.playing = False
        self.current_timestamp = max(self.current_timestamp - 0.5, self.start_timestamp)
        self.pose_index = 0
        self.current_poses = {}
        while self.pose_index < len(self.poses) and self.poses[self.pose_index].timestamp <= self.current_timestamp:
            pose = self.poses[self.pose_index]
            self.current_poses[pose.agv_id] = pose
            self.pose_index += 1
        self.draw()

    def draw(self):
        self.tk_images.clear()
        self.canvas.delete("all")

        transform = self.make_world_to_screen()
        self.draw_map(transform)
        self.draw_grid(transform)
        self.draw_stations(transform)

        for pose in sorted(self.current_poses.values(), key=lambda item: agv_sort_key(item.agv_id)):
            self.draw_agv(pose, transform)

        self.update_status_panel()

    def make_world_to_screen(self):
        bounds = self.fixed_view_bounds
        min_x = bounds["min_x"]
        max_x = bounds["max_x"]
        min_y = bounds["min_y"]
        max_y = bounds["max_y"]

        world_width = max(max_x - min_x, 1.0)
        world_height = max(max_y - min_y, 1.0)
        scale = min(
            (CANVAS_WIDTH - 2 * MARGIN) / world_width,
            (CANVAS_HEIGHT - 2 * MARGIN) / world_height,
        )

        def world_to_screen(x_mm, y_mm):
            x_px = MARGIN + (x_mm - min_x) * scale
            y_px = CANVAS_HEIGHT - MARGIN - (y_mm - min_y) * scale
            return x_px, y_px

        return {
            "min_x": min_x,
            "max_x": max_x,
            "min_y": min_y,
            "max_y": max_y,
            "scale": scale,
            "world_to_screen": world_to_screen,
        }

    def normalize_view_bounds(self, bounds):
        return {
            "min_x": float(bounds["min_x"]),
            "max_x": float(bounds["max_x"]),
            "min_y": float(bounds["min_y"]),
            "max_y": float(bounds["max_y"]),
        }

    def draw_map(self, transform):
        for region in MAP_REGIONS:
            x1, y1 = transform["world_to_screen"](region["min_x"], region["max_y"])
            x2, y2 = transform["world_to_screen"](region["max_x"], region["min_y"])
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=MAP_COLOR, outline=MAP_OUTLINE, width=1)

    def draw_grid(self, transform):
        world_to_screen = transform["world_to_screen"]
        grid_step = self.choose_grid_step(transform)

        start_x = math.floor(transform["min_x"] / grid_step) * grid_step
        end_x = math.ceil(transform["max_x"] / grid_step) * grid_step
        x = start_x
        while x <= end_x:
            x_px, _ = world_to_screen(x, 0.0)
            self.canvas.create_line(x_px, MARGIN / 2, x_px, CANVAS_HEIGHT - MARGIN / 2, fill=GRID_COLOR)
            self.canvas.create_text(x_px + 3, CANVAS_HEIGHT - 22, text=f"{x:.0f}", fill="#888888", anchor="w")
            x += grid_step

        start_y = math.floor(transform["min_y"] / grid_step) * grid_step
        end_y = math.ceil(transform["max_y"] / grid_step) * grid_step
        y = start_y
        while y <= end_y:
            _, y_px = world_to_screen(0.0, y)
            self.canvas.create_line(MARGIN / 2, y_px, CANVAS_WIDTH - MARGIN / 2, y_px, fill=GRID_COLOR)
            self.canvas.create_text(12, y_px - 3, text=f"{y:.0f}", fill="#888888", anchor="w")
            y += grid_step

        self.canvas.create_text(
            CANVAS_WIDTH / 2,
            24,
            text="AGV raw trace replay (mm)",
            fill="#333333",
            font=("Microsoft YaHei", 13, "bold"),
        )

    def draw_stations(self, transform):
        for station in STATIONS:
            center_x, center_y = transform["world_to_screen"](station["x"], station["y"])
            radius = 8
            fill_color = FEEDER_COLOR if station["name"].startswith("feeder") else SINK_COLOR
            self.canvas.create_oval(
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius,
                fill=fill_color,
                outline="#333333",
                width=2,
            )
            self.canvas.create_text(center_x, center_y - 16, text=station["name"], fill=TEXT_COLOR, font=("Consolas", 10, "bold"))

    def choose_grid_step(self, transform):
        target_lines = 8
        raw_step = max(transform["max_x"] - transform["min_x"], transform["max_y"] - transform["min_y"]) / target_lines
        if raw_step <= 0:
            return 1000.0

        magnitude = 10 ** math.floor(math.log10(raw_step))
        for multiplier in (1, 2, 5, 10):
            step = multiplier * magnitude
            if step >= raw_step:
                return step
        return 10 * magnitude

    def draw_agv(self, pose, transform):
        center_x, center_y = transform["world_to_screen"](pose.x_mm, pose.y_mm)
        icon = self.icon_manager.icon_for(pose.agv_id)

        if icon is None:
            self.draw_fallback_agv(pose, transform, center_x, center_y)
        else:
            self.draw_icon_agv(icon, pose, transform, center_x, center_y)

        self.canvas.create_text(center_x, center_y - 24, text=pose.agv_id, fill=TEXT_COLOR, font=("Consolas", 11, "bold"))

    def draw_icon_agv(self, icon, pose, transform, center_x, center_y):
        target_width = max(int(AGV_WIDTH_MM * transform["scale"]), 28)
        target_height = max(int(AGV_LENGTH_MM * transform["scale"]), 36)
        image = icon.resize((target_width, target_height), Image.Resampling.LANCZOS)
        image = image.rotate(self.screen_rotation_deg(pose.yaw_deg), expand=True, resample=Image.Resampling.BICUBIC)

        tk_image = ImageTk.PhotoImage(image)
        self.tk_images.append(tk_image)
        self.canvas.create_image(center_x, center_y, image=tk_image)
        self.draw_heading_debug_line(pose, transform, center_x, center_y)

    def screen_rotation_deg(self, yaw_deg):
        return -yaw_deg

    def draw_heading_debug_line(self, pose, transform, center_x, center_y):
        yaw_rad = math.radians(pose.yaw_deg)
        line_length = max(AGV_LENGTH_MM * 0.45, 300.0)
        front_x = pose.x_mm + math.cos(yaw_rad) * line_length
        front_y = pose.y_mm + math.sin(yaw_rad) * line_length
        front_px, front_py = transform["world_to_screen"](front_x, front_y)
        self.canvas.create_line(center_x, center_y, front_px, front_py, fill="#111111", width=2, arrow=tk.LAST, arrowshape=(12, 14, 5))

    def draw_fallback_agv(self, pose, transform, center_x, center_y):
        polygon_points = []
        for x_mm, y_mm in self.agv_corners(pose):
            polygon_points.extend(transform["world_to_screen"](x_mm, y_mm))
        self.canvas.create_polygon(polygon_points, fill="", outline="#222222", width=2)
        self.draw_heading_debug_line(pose, transform, center_x, center_y)

    def agv_corners(self, pose):
        yaw_rad = math.radians(pose.yaw_deg)
        forward_x, forward_y = math.cos(yaw_rad), math.sin(yaw_rad)
        side_x, side_y = -forward_y, forward_x
        half_length = AGV_LENGTH_MM / 2.0
        half_width = AGV_WIDTH_MM / 2.0
        return [
            (
                pose.x_mm + forward_sign * half_length * forward_x + side_sign * half_width * side_x,
                pose.y_mm + forward_sign * half_length * forward_y + side_sign * half_width * side_y,
            )
            for forward_sign, side_sign in ((1, 1), (1, -1), (-1, -1), (-1, 1))
        ]

    def update_status_panel(self):
        elapsed = self.current_timestamp - self.start_timestamp
        duration = self.end_timestamp - self.start_timestamp
        lines = [
            "Replay status",
            f"  Playing: {self.playing}",
            f"  Speed: {self.speed:.1f}x",
            f"  Time: {elapsed:.1f}s / {duration:.1f}s",
            "",
            "Controls",
            "  Space: play/pause",
            "  Left: -0.5s",
            "  Right: +0.5s",
            "",
            "AGV count",
            f"  Visible: {len(self.current_poses)}",
        ]
        self.status_label.config(text="\n".join(lines))


def main():
    args = parse_args()
    poses = load_pose_rows(args.input)
    app = RawTraceReplayApp(poses, speed=args.speed, refresh_ms=args.refresh_ms)
    app.start()


if __name__ == "__main__":
    main()
