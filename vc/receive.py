import csv
import json
import logging
import math
import re
import threading
import time
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import paho.mqtt.client as mqtt


MQTT_BROKER_HOST = "127.0.0.1"
MQTT_BROKER_PORT = 1883

# 三台 AGV 如果分别发布到 AGV-01/AGV-02/AGV-03，就订阅这三个主题。
# 如果你的 VC 发布主题不同，改这里即可；也可以写成 ["AGV-+"]。
AGV_TOPICS = ["AGV-03", "AGV-04", "AGV-05", "AGV-06", "AGV-07", "AGV-08"]
COMPONENT_COUNT_TOPICS = ["feeder_3", "feeder_4", "sink_3", "sink_4", "sink_5", "sink_6"]
MQTT_TOPICS = AGV_TOPICS + COMPONENT_COUNT_TOPICS

# Visual Components 的 vcMatrix 常见序列是 12 或 16 个值：
# 12值: [Nx, Ny, Nz, Ox, Oy, Oz, Ax, Ay, Az, Px, Py, Pz]
# 16值: [Nx, Ny, Nz, Nw, Ox, Oy, Oz, Ow, Ax, Ay, Az, Aw, Px, Py, Pz, Pw]
# 其中 P 是位置，N/O/A 是姿态矩阵的三个方向向量。
TRANSFORMATION_FORMAT = "auto"

# 如果 VC 发送的是 6 个值，通常是 [X, Y, Z, Rx, Ry, Rz]。
# AGV 在地面上转向一般对应绕 Z 轴的 Rz，所以这里默认取第 6 个值。
ANGLE_UNIT = "deg"

# 矩阵格式下，用哪个本地轴作为 AGV 车头方向。
# 大多数模型车头沿本地 X 轴；如果你的车头沿本地 Y 轴，把它改成 "Y"。
AGV_FORWARD_AXIS = "X"
YAW_OFFSET_DEG = 0.0

AGV_LENGTH_MM = 1200.0
AGV_WIDTH_MM = 700.0
SAFETY_MARGIN_MM = 100.0
COLLISION_DISTANCE_MM = 1000.0
STALE_SECONDS = 2.0
CAPTURE_DURATION_SECONDS = 15 * 60
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
DATA_LOG_PATH = RAW_DATA_DIR / "agv_pose_log.csv"
COUNT_LOG_PATH = RAW_DATA_DIR / "component_count_log.csv"
RAW_TRACE_PATH = RAW_DATA_DIR / "raw_trace.csv"


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@dataclass
class AgvPose:
    agv_id: str
    x_mm: float
    y_mm: float
    z_mm: float
    yaw_deg: float
    timestamp: float


@dataclass
class ComponentCountReading:
    topic: str
    component_count: int
    timestamp: float


agv_states = {}
component_count_states = {}
NUMBER_PATTERN = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")
recording_enabled = True
shutdown_requested = False


class PoseRecorder:
    def __init__(self, csv_path):
        self.csv_path = Path(csv_path)
        self.fieldnames = [
            "recorded_at_unix",
            "recorded_at_iso",
            "topic",
            "agv_id",
            "x_mm",
            "y_mm",
            "z_mm",
            "yaw_deg",
        ]
        self._ensure_header()

    def _ensure_header(self):
        if self.csv_path.exists():
            return

        with self.csv_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            writer.writeheader()

    def record_pose(self, pose, topic):
        row = {
            "recorded_at_unix": f"{pose.timestamp:.6f}",
            "recorded_at_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(pose.timestamp)),
            "topic": topic,
            "agv_id": pose.agv_id,
            "x_mm": f"{pose.x_mm:.3f}",
            "y_mm": f"{pose.y_mm:.3f}",
            "z_mm": f"{pose.z_mm:.3f}",
            "yaw_deg": f"{pose.yaw_deg:.3f}",
        }
        with self.csv_path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            writer.writerow(row)


pose_recorder = PoseRecorder(DATA_LOG_PATH)


class CountRecorder:
    def __init__(self, csv_path):
        self.csv_path = Path(csv_path)
        self.fieldnames = [
            "recorded_at_unix",
            "recorded_at_iso",
            "topic",
            "component_count",
        ]
        self._ensure_header()

    def _ensure_header(self):
        if self.csv_path.exists():
            return

        with self.csv_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            writer.writeheader()

    def record_count(self, reading):
        row = {
            "recorded_at_unix": f"{reading.timestamp:.6f}",
            "recorded_at_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(reading.timestamp)),
            "topic": reading.topic,
            "component_count": str(reading.component_count),
        }
        with self.csv_path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            writer.writerow(row)


count_recorder = CountRecorder(COUNT_LOG_PATH)


class RawTraceRecorder:
    def __init__(self, csv_path):
        self.csv_path = Path(csv_path)
        self.fieldnames = [
            "recorded_at_unix",
            "recorded_at_iso",
            "topic",
            "device_id",
            "device_type",
            "message_type",
            "raw_payload",
            "x_mm",
            "y_mm",
            "z_mm",
            "yaw_deg",
            "component_count",
        ]
        self._ensure_header()

    def _ensure_header(self):
        if self.csv_path.exists():
            return

        with self.csv_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            writer.writeheader()

    def _base_row(self, timestamp, topic, device_id, device_type, message_type, raw_payload):
        return {
            "recorded_at_unix": f"{timestamp:.6f}",
            "recorded_at_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(timestamp)),
            "topic": topic,
            "device_id": device_id,
            "device_type": device_type,
            "message_type": message_type,
            "raw_payload": raw_payload,
            "x_mm": "",
            "y_mm": "",
            "z_mm": "",
            "yaw_deg": "",
            "component_count": "",
        }

    def record_pose(self, pose, topic, raw_payload):
        row = self._base_row(
            timestamp=pose.timestamp,
            topic=topic,
            device_id=pose.agv_id,
            device_type="agv",
            message_type="pose",
            raw_payload=raw_payload,
        )
        row.update(
            {
                "x_mm": f"{pose.x_mm:.3f}",
                "y_mm": f"{pose.y_mm:.3f}",
                "z_mm": f"{pose.z_mm:.3f}",
                "yaw_deg": f"{pose.yaw_deg:.3f}",
            }
        )
        self._write_row(row)

    def record_count(self, reading, raw_payload):
        device_type = "feeder" if reading.topic.startswith("feeder") else "sink"
        row = self._base_row(
            timestamp=reading.timestamp,
            topic=reading.topic,
            device_id=reading.topic,
            device_type=device_type,
            message_type="component_count",
            raw_payload=raw_payload,
        )
        row["component_count"] = str(reading.component_count)
        self._write_row(row)

    def _write_row(self, row):
        with self.csv_path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            writer.writerow(row)


raw_trace_recorder = RawTraceRecorder(RAW_TRACE_PATH)


def format_duration(seconds):
    minutes, remaining_seconds = divmod(max(int(seconds), 0), 60)
    return f"{minutes:02d}:{remaining_seconds:02d}"


def countdown_worker(client, duration_seconds):
    global recording_enabled
    global shutdown_requested

    start_time = time.time()
    end_time = start_time + duration_seconds
    reported_marks = set()
    report_points = {duration_seconds, 10 * 60, 5 * 60, 60, 30, 10, 5, 4, 3, 2, 1}

    while True:
        remaining = math.ceil(end_time - time.time())
        if remaining <= 0:
            break

        if remaining in report_points and remaining not in reported_marks:
            reported_marks.add(remaining)
            logger.info("采集倒计时剩余 %s", format_duration(remaining))

        time.sleep(0.2)

    recording_enabled = False
    shutdown_requested = True
    logger.info("15 分钟采集窗口已结束，已有数据已保存在本地，停止 MQTT 接收")
    client.disconnect()


def normalize_angle_deg(angle_deg):
    return (angle_deg + 180.0) % 360.0 - 180.0


def flatten_numbers(value):
    if isinstance(value, (list, tuple)):
        values = []
        for item in value:
            values.extend(flatten_numbers(item))
        return values
    return [float(value)]


def number_list(value):
    if isinstance(value, str):
        text = value.strip()
        try:
            value = json.loads(text)
        except json.JSONDecodeError:
            numbers = NUMBER_PATTERN.findall(text)
            if not numbers:
                raise ValueError(f"字符串中没有可解析的数字: {value}")
            return [float(item) for item in numbers]

    if not isinstance(value, (list, tuple)):
        raise ValueError(f"TransformationInWorld 必须是数组，实际为 {type(value).__name__}")

    values = flatten_numbers(value)
    if len(values) < 6:
        raise ValueError(f"TransformationInWorld 长度不足 6，实际长度 {len(values)}")
    return values


def yaw_from_matrix(normal_vector, orientation_vector):
    if AGV_FORWARD_AXIS.upper() == "X":
        forward_x, forward_y = normal_vector[0], normal_vector[1]
    elif AGV_FORWARD_AXIS.upper() == "Y":
        forward_x, forward_y = orientation_vector[0], orientation_vector[1]
    else:
        raise ValueError(f"未知 AGV_FORWARD_AXIS: {AGV_FORWARD_AXIS}")

    yaw_deg = math.degrees(math.atan2(forward_y, forward_x))
    return normalize_angle_deg(yaw_deg + YAW_OFFSET_DEG)


def parse_matrix12(values):
    normal_vector = values[0:3]
    orientation_vector = values[3:6]
    x_mm, y_mm, z_mm = values[9], values[10], values[11]
    return x_mm, y_mm, z_mm, yaw_from_matrix(normal_vector, orientation_vector)


def parse_matrix16(values):
    normal_vector = values[0:3]
    orientation_vector = values[4:7]
    x_mm, y_mm, z_mm = values[12], values[13], values[14]
    return x_mm, y_mm, z_mm, yaw_from_matrix(normal_vector, orientation_vector)


def parse_xyz_rxryrz(values):
    x_mm, y_mm, z_mm = values[0], values[1], values[2]
    yaw_raw = values[5]
    yaw_deg = math.degrees(yaw_raw) if ANGLE_UNIT == "rad" else yaw_raw
    return x_mm, y_mm, z_mm, normalize_angle_deg(yaw_deg + YAW_OFFSET_DEG)


def parse_transformation(transformation):
    values = number_list(transformation)

    if TRANSFORMATION_FORMAT == "matrix16" or (TRANSFORMATION_FORMAT == "auto" and len(values) >= 16):
        return parse_matrix16(values)
    if TRANSFORMATION_FORMAT == "matrix12" or (TRANSFORMATION_FORMAT == "auto" and len(values) >= 12):
        return parse_matrix12(values)
    if TRANSFORMATION_FORMAT == "xyz_rxryrz" or TRANSFORMATION_FORMAT == "auto":
        return parse_xyz_rxryrz(values)

    raise ValueError(f"未知 TRANSFORMATION_FORMAT: {TRANSFORMATION_FORMAT}")


def find_transformation(data):
    if not isinstance(data, dict):
        return None

    for key in ("TransformationInWorld", "Value", "value", "transform", "pose"):
        if key in data:
            return data[key]
    return None


def find_agv_id(data, fallback_agv_id):
    if not isinstance(data, dict):
        return fallback_agv_id

    return str(
        data.get("agv_id")
        or data.get("AGV")
        or data.get("agv")
        or data.get("name")
        or data.get("Name")
        or fallback_agv_id
    )


def is_transformation_candidate(data):
    try:
        number_list(data)
        return True
    except Exception:
        return False


def create_pose(agv_id, transformation):
    x_mm, y_mm, z_mm, yaw_deg = parse_transformation(transformation)
    return AgvPose(
        agv_id=str(agv_id),
        x_mm=x_mm,
        y_mm=y_mm,
        z_mm=z_mm,
        yaw_deg=yaw_deg,
        timestamp=time.time(),
    )


def parse_pose_entries(data, fallback_agv_id):
    if is_transformation_candidate(data):
        return [create_pose(fallback_agv_id, data)]

    if isinstance(data, dict):
        transformation = find_transformation(data)
        if transformation is not None:
            return [create_pose(find_agv_id(data, fallback_agv_id), transformation)]

        for collection_key in ("AGVs", "agvs", "vehicles", "items", "data"):
            if collection_key in data:
                try:
                    return parse_pose_entries(data[collection_key], fallback_agv_id)
                except ValueError:
                    pass

        poses = []
        for key, value in data.items():
            try:
                poses.extend(parse_pose_entries(value, str(key)))
            except ValueError:
                logger.debug("跳过无法解析的字段: %s=%r", key, value)

        if poses:
            return poses

    if isinstance(data, list):
        poses = []
        for index, item in enumerate(data, start=1):
            try:
                poses.extend(parse_pose_entries(item, f"{fallback_agv_id}-{index}"))
            except ValueError:
                logger.debug("跳过无法解析的列表项: %r", item)

        if poses:
            return poses

    raise ValueError(f"消息中没有找到可解析的 TransformationInWorld，原始消息: {data}")


def parse_payload(payload_bytes, topic):
    payload_text = payload_bytes.decode("utf-8").strip()
    payload_json = json.loads(payload_text)
    return parse_pose_entries(payload_json, topic.split("/")[-1])


def parse_component_count_payload(payload_bytes, topic):
    payload_text = payload_bytes.decode("utf-8").strip()
    timestamp = time.time()

    try:
        payload = json.loads(payload_text)
    except json.JSONDecodeError:
        payload = payload_text

    if isinstance(payload, bool):
        raise ValueError(f"ComponentCount 不能是布尔值: {payload}")

    if isinstance(payload, int):
        return ComponentCountReading(topic=topic, component_count=payload, timestamp=timestamp)

    if isinstance(payload, float):
        return ComponentCountReading(topic=topic, component_count=int(payload), timestamp=timestamp)

    if isinstance(payload, str):
        return ComponentCountReading(topic=topic, component_count=int(payload.strip()), timestamp=timestamp)

    if isinstance(payload, dict):
        for key in ("ComponentCount", "component_count", "count", "Value", "value"):
            if key in payload:
                return ComponentCountReading(
                    topic=topic,
                    component_count=int(payload[key]),
                    timestamp=timestamp,
                )

    raise ValueError(f"无法从消息中解析 ComponentCount，topic={topic}，payload={payload}")


def distance_mm(first_pose, second_pose):
    dx = first_pose.x_mm - second_pose.x_mm
    dy = first_pose.y_mm - second_pose.y_mm
    return math.hypot(dx, dy)


def rectangle_corners(pose):
    yaw_rad = math.radians(pose.yaw_deg)
    forward_x, forward_y = math.cos(yaw_rad), math.sin(yaw_rad)
    side_x, side_y = -forward_y, forward_x
    half_length = AGV_LENGTH_MM / 2.0 + SAFETY_MARGIN_MM
    half_width = AGV_WIDTH_MM / 2.0 + SAFETY_MARGIN_MM

    return [
        (
            pose.x_mm + forward_sign * half_length * forward_x + side_sign * half_width * side_x,
            pose.y_mm + forward_sign * half_length * forward_y + side_sign * half_width * side_y,
        )
        for forward_sign, side_sign in ((1, 1), (1, -1), (-1, -1), (-1, 1))
    ]


def projection_range(points, axis):
    projections = [point[0] * axis[0] + point[1] * axis[1] for point in points]
    return min(projections), max(projections)


def rectangles_overlap(first_corners, second_corners):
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


def has_collision_risk(first_pose, second_pose):
    return rectangles_overlap(rectangle_corners(first_pose), rectangle_corners(second_pose))


def check_collision_risk():
    now = time.time()
    fresh_poses = [pose for pose in agv_states.values() if now - pose.timestamp <= STALE_SECONDS]

    for first_pose, second_pose in combinations(fresh_poses, 2):
        distance = distance_mm(first_pose, second_pose)
        if has_collision_risk(first_pose, second_pose):
            logger.warning(
                "碰撞风险: %s 与 %s 外形区域重叠，中心距离 %.1f mm",
                first_pose.agv_id,
                second_pose.agv_id,
                distance,
            )
        elif distance <= COLLISION_DISTANCE_MM:
            logger.warning(
                "接近预警: %s 与 %s 中心距离 %.1f mm，小于阈值 %.1f mm",
                first_pose.agv_id,
                second_pose.agv_id,
                distance,
                COLLISION_DISTANCE_MM,
            )


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code != 0:
        logger.error("MQTT connect failed, reason code: %s", reason_code)
        return

    logger.info("成功连接到 MQTT Broker")
    for topic in MQTT_TOPICS:
        client.subscribe(topic)
        logger.info("已订阅主题: %s", topic)


def on_message(client, userdata, msg):
    if not recording_enabled:
        return

    try:
        raw_payload = msg.payload.decode("utf-8", errors="replace").strip()

        if msg.topic in COMPONENT_COUNT_TOPICS:
            reading = parse_component_count_payload(msg.payload, msg.topic)
            component_count_states[msg.topic] = reading
            count_recorder.record_count(reading)
            raw_trace_recorder.record_count(reading, raw_payload)
            logger.info("%s -> ComponentCount: %d", reading.topic, reading.component_count)
            return

        poses = parse_payload(msg.payload, msg.topic)
        for pose in poses:
            agv_states[pose.agv_id] = pose
            pose_recorder.record_pose(pose, msg.topic)
            raw_trace_recorder.record_pose(pose, msg.topic, raw_payload)
            logger.info(
                "%s -> X: %.1f mm, Y: %.1f mm, Z: %.1f mm, 朝向: %.2f°",
                pose.agv_id,
                pose.x_mm,
                pose.y_mm,
                pose.z_mm,
                pose.yaw_deg,
            )
        check_collision_risk()
    except json.JSONDecodeError as error:
        logger.error("JSON 解析失败: %s，原始消息: %s", error, msg.payload)
    except Exception as error:
        logger.error("处理消息失败: %s，主题: %s，原始消息: %s", error, msg.topic, msg.payload)


def main():
    global shutdown_requested

    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        logger.info("开始采集，窗口时长 %s", format_duration(CAPTURE_DURATION_SECONDS))
        client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
        timer_thread = threading.Thread(
            target=countdown_worker,
            args=(client, CAPTURE_DURATION_SECONDS),
            daemon=True,
        )
        timer_thread.start()
        client.loop_forever()
    except KeyboardInterrupt:
        shutdown_requested = True
        logger.info("用户手动中断，当前已记录的数据已保存在本地")
        client.disconnect()
    except Exception as error:
        logger.error("连接或运行错误: %s", error)
    finally:
        if shutdown_requested:
            logger.info("采集流程结束")


if __name__ == "__main__":
    main()
