import logging
import math
import re
import threading
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import paho.mqtt.client as mqtt
from PIL import Image, ImageTk

try:
    from .receive import (
        AGV_LENGTH_MM,
        AGV_TOPICS,
        AGV_WIDTH_MM,
        MQTT_BROKER_HOST,
        MQTT_BROKER_PORT,
        parse_payload,
    )
except ImportError:
    from receive import (
        AGV_LENGTH_MM,
        AGV_TOPICS,
        AGV_WIDTH_MM,
        MQTT_BROKER_HOST,
        MQTT_BROKER_PORT,
        parse_payload,
    )


WINDOW_TITLE = "VC AGV Realtime Viewer"
CANVAS_WIDTH = 1100
CANVAS_HEIGHT = 760
PANEL_WIDTH = 240
MARGIN = 60
REFRESH_MS = 50
PROJECT_ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = PROJECT_ROOT / "assets" / "agv_icons"

MANUAL_VIEW_BOUNDS = {
    "min_x": -9500.0,
    "max_x": 5000.0,
    "min_y": -10000.0,
    "max_y": 1300.0,
}

ICON_FILES = [
    ICON_DIR / "AGV_03.png",
    ICON_DIR / "AGV_04.png",
    ICON_DIR / "AGV_05.png",
    ICON_DIR / "AGV_06.png",
    ICON_DIR / "AGV_07.png",
    ICON_DIR / "AGV_08.png",
]
ICON_FORWARD_DEG = 0.0
ICON_EXTRA_ROTATION_DEG = 0.0

MAP_COLOR = "#B4B4B4"
MAP_OUTLINE = "#8A8A8A"
GRID_COLOR = "#E8E8E8"
STATION_FILL = "#FFFFFF"
STATION_OUTLINE = "#333333"
TEXT_COLOR = "#111111"
FEEDER_COLOR = "#D32F2F"
SINK_COLOR = "#1976D2"

MAP_REGIONS = [
    {"name": "zone_1", "min_x": -7333.0, "max_x": -2970.0, "min_y": -4080.0, "max_y": 1070.0},
    {"name": "zone_2", "min_x": -730.0, "max_x": 4250.0, "min_y": -4080.0, "max_y": 900.0},
    {"name": "zone_3", "min_x": -920.0, "max_x": 4100.0, "min_y": -10200.0, "max_y": -5100.0},
    {"name": "zone_4", "min_x": -7360.0, "max_x": -2770.0, "min_y": -10200.0, "max_y": -5000.0},
    {"name": "road_1", "min_x": -4266.0, "max_x": -3438.0, "min_y": -5032.0, "max_y": -4067.0},
    {"name": "road_2", "min_x": -2887.0, "max_x": -741.0, "min_y": -3993.0, "max_y": -3170.0},
    {"name": "road_3", "min_x": 130.0, "max_x": 959.0, "min_y": -5087.0, "max_y": -4117.0},
    {"name": "road_4", "min_x": -2838.0, "max_x": -919.0, "min_y": -7926.0, "max_y": -7132.0},
]

STATIONS = [
    {"name": "feeder_3", "x": -3240.0, "y": -1630.0},
    {"name": "feeder_4", "x": -934.0, "y": -9591.0},
    {"name": "sink_3", "x": 3442.0, "y": 321.0},
    {"name": "sink_4", "x": 3553.0, "y": -3642.0},
    {"name": "sink_5", "x": -3815.0, "y": -9602.0},
    {"name": "sink_6", "x": 3158.0, "y": -10071.0},
]


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def agv_sort_key(agv_id):
    match = re.search(r"(\d+)$", str(agv_id))
    if match:
        return int(match.group(1))
    return str(agv_id)


def agv_number(agv_id):
    match = re.search(r"(\d+)$", str(agv_id))
    return int(match.group(1)) if match else None


class IconManager:
    def __init__(self, icon_files):
        self.sources = []
        self.source_names = []
        self.source_by_number = {}
        self.assigned = {}
        self.load_icons(icon_files)

    def load_icons(self, icon_files):
        for file_name in icon_files:
            path = Path(file_name)
            if not path.exists():
                logger.warning("AGV icon missing: %s", path)
                continue

            image = Image.open(path).convert("RGBA")
            index = len(self.sources)
            self.sources.append(image)
            self.source_names.append(file_name)

            number = agv_number(path.stem)
            if number is not None:
                self.source_by_number[number] = index

        logger.info("Loaded %d AGV icons", len(self.sources))

    def icon_for(self, agv_id):
        if not self.sources:
            return None

        if agv_id in self.assigned:
            return self.sources[self.assigned[agv_id]]

        number = agv_number(agv_id)
        if number is not None and number in self.source_by_number:
            index = self.source_by_number[number]
        else:
            index = len(self.assigned) % len(self.sources)

        self.assigned[agv_id] = index
        logger.info("%s uses icon %s", agv_id, self.source_names[index])
        return self.sources[index]


class AgvVisualizer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{CANVAS_WIDTH + PANEL_WIDTH}x{CANVAS_HEIGHT}")

        self.canvas = tk.Canvas(self.root, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg="white")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.panel = tk.Frame(self.root, width=PANEL_WIDTH, bg="#F7F7F7")
        self.panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.panel.pack_propagate(False)

        self.status_label = tk.Label(
            self.panel,
            text="Waiting for MQTT data...",
            justify=tk.LEFT,
            anchor="nw",
            bg="#F7F7F7",
            font=("Consolas", 10),
        )
        self.status_label.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        self.poses = {}
        self.lock = threading.Lock()
        self.connected = False
        self.icon_manager = IconManager(ICON_FILES)
        self.fixed_view_bounds = self.normalize_view_bounds(MANUAL_VIEW_BOUNDS)
        self.tk_images = []

        self.client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def start(self):
        self.client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
        self.client.loop_start()
        self.root.after(REFRESH_MS, self.draw_loop)
        self.root.mainloop()

    def close(self):
        self.client.loop_stop()
        self.client.disconnect()
        self.root.destroy()

    def on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code != 0:
            logger.error("MQTT connect failed, reason code: %s", reason_code)
            return

        self.connected = True
        logger.info("Connected to MQTT broker")
        for topic in AGV_TOPICS:
            client.subscribe(topic)
            logger.info("Subscribed topic: %s", topic)

    def on_disconnect(self, client, userdata, flags, reason_code, properties):
        self.connected = False

    def on_message(self, client, userdata, msg):
        try:
            poses = parse_payload(msg.payload, msg.topic)
            with self.lock:
                for pose in poses:
                    normalized_id = self.normalize_agv_id(pose.agv_id, msg.topic)
                    self.poses[normalized_id] = replace(pose, agv_id=normalized_id)
        except Exception as error:
            logger.error("Visualizer parse failed: %s, topic=%s, payload=%s", error, msg.topic, msg.payload)

    def normalize_agv_id(self, agv_id, topic):
        for candidate in (str(agv_id), topic.split("/")[-1]):
            number = agv_number(candidate)
            if number is not None:
                return f"AGV-{number:02d}"
        return str(agv_id)

    def pose_snapshot(self):
        with self.lock:
            return dict(self.poses)

    def draw_loop(self):
        self.draw()
        self.root.after(REFRESH_MS, self.draw_loop)

    def draw(self):
        poses = self.pose_snapshot()
        self.tk_images.clear()
        self.canvas.delete("all")

        if not poses:
            self.draw_waiting_text()
            self.update_status_panel()
            return

        transform = self.make_world_to_screen()
        self.draw_map(transform)
        self.draw_grid(transform)
        self.draw_stations(transform)

        for pose in sorted(poses.values(), key=lambda item: agv_sort_key(item.agv_id)):
            self.draw_agv(pose, transform)

        self.update_status_panel()

    def draw_waiting_text(self):
        self.canvas.create_text(
            CANVAS_WIDTH / 2,
            CANVAS_HEIGHT / 2,
            text="Waiting for AGV data...\nCheck Mosquitto and VC MQTT publishing.",
            fill="#555555",
            font=("Microsoft YaHei", 16),
            justify=tk.CENTER,
        )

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
        normalized = {
            "min_x": float(bounds["min_x"]),
            "max_x": float(bounds["max_x"]),
            "min_y": float(bounds["min_y"]),
            "max_y": float(bounds["max_y"]),
        }
        if normalized["min_x"] >= normalized["max_x"] or normalized["min_y"] >= normalized["max_y"]:
            raise ValueError(f"Invalid MANUAL_VIEW_BOUNDS: {bounds}")
        return normalized

    def draw_map(self, transform):
        for region in MAP_REGIONS:
            x1, y1 = transform["world_to_screen"](region["min_x"], region["max_y"])
            x2, y2 = transform["world_to_screen"](region["max_x"], region["min_y"])
            self.canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                fill=MAP_COLOR,
                outline=MAP_OUTLINE,
                width=1,
            )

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
            text="AGV realtime map (mm)",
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
                outline=STATION_OUTLINE,
                width=2,
            )
            self.canvas.create_text(
                center_x,
                center_y - 16,
                text=station["name"],
                fill=TEXT_COLOR,
                font=("Consolas", 10, "bold"),
            )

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

        self.canvas.create_text(
            center_x,
            center_y - 24,
            text=pose.agv_id,
            fill=TEXT_COLOR,
            font=("Consolas", 11, "bold"),
        )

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
        return -(yaw_deg - ICON_FORWARD_DEG) + ICON_EXTRA_ROTATION_DEG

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
        bounds = self.fixed_view_bounds
        lines = [
            "MQTT status",
            f"  Broker: {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}",
            f"  Connected: {self.connected}",
            "",
            "View bounds",
            f"  X: {bounds['min_x']:.0f} .. {bounds['max_x']:.0f}",
            f"  Y: {bounds['min_y']:.0f} .. {bounds['max_y']:.0f}",
        ]
        self.status_label.config(text="\n".join(lines))


def main():
    visualizer = AgvVisualizer()
    visualizer.start()


if __name__ == "__main__":
    main()
