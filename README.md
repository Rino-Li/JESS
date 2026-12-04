# JESS — 面向协同数字孪生的组级快照一致性调度

本仓库实现核心算法 `ours_dist`：在共享无线信道受限的条件下，维护协作组的联合快照一致性，避免数字孪生因"时间撕裂"的状态组合做出错误推理。

方法要点：云端只广播一个全局信道价格 `λ`；节点依据自身 AoII、被动监听（overhearing）维护的组内状态信念，以及组级边际收益计算本地优先级，高于 `λ` 才参与 CSMA 竞争。控制开销恒定，不随协作组数量线性增长。

## 环境要求

| 项目 | 要求 | 说明 |
|---|---|---|
| Python | **≥ 3.9** | 已在 3.9 / 3.14 上验证 |
| 核心算法运行依赖 | **仅 Python 标准库** | `dist_sim.py` 与 `collision/` 只用标准库，无需安装第三方包 |
| MQTT 数据采集（可选） | `paho-mqtt ≥ 2.1.0` | 仅 `vc/receive.py` 需要；不采集数据可不装 |

> 算法本身没有 numpy / matplotlib / pandas 等依赖。如果你的环境只有干净的 Python 3.9+，直接就能跑仿真。

## 安装

仅运行核心算法——无需安装任何依赖，克隆后直接进入 `core_agv/` 即可。

如需使用 MQTT 采集模块：

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r core_agv/requirements.txt
```

也可以用 `uv`（仓库根目录有 `pyproject.toml` 和 `uv.lock`）：

```bash
uv sync
uv run python -m experiment.dist_sim --help
```

## 数据准备

**本仓库不包含数据集、样例轨迹与实验结果**，需要自行准备两个配套文件：

1. `slot_packets_100ms.csv` — 定长时隙数据包轨迹
2. `slot_packets_100ms_metadata.json` — 元数据，必须包含 `device_ids` 字段

CSV 必需列：

```
packet_id, slot_index, slot_start_unix, slot_end_unix, slot_elapsed_ms,
slot_size_ms, topic, device_id, device_type, message_type,
correlation_group, source_timestamp_unix, source_age_ms,
observed_in_slot, initial_backfill, payload_json,
x_mm, y_mm, z_mm, yaw_deg, component_count
```

其中 `observed_in_slot` / `initial_backfill` 取值为 `0` 或 `1`；位姿与计数列允许为空。

默认查找顺序为 `core_agv/data/processed/` → `core_agv/data/example/`；若两者都不存在，请用 `--trace` 和 `--metadata` 显式指定路径。

## 运行

```bash
cd core_agv

python -m experiment.dist_sim \
  --trace /path/to/slot_packets_100ms.csv \
  --metadata /path/to/slot_packets_100ms_metadata.json
```

先用 `--help` 查看全部可调参数：

```bash
python -m experiment.dist_sim --help
```

常用参数：

| 参数 | 默认值 | 用途 |
|---|---:|---|
| `--seed` | 1 | 退避与链路随机数种子 |
| `--start-slot` / `--end-slot` | 1 / 全部 | 评估时隙范围 |
| `--packets-per-slot` | 1 | 每时隙可成功上传的包数 |
| `--target-contention` | 4 | 价格反馈目标竞争节点数 |
| `--price-eta` | 0.05 | 价格更新步长 |
| `--active-risk-distance-mm` | 动态 | 活跃风险组的车距阈值 |
| `--node-error-threshold` | 500 | 单车状态误差阈值 |
| `--link-success-prob` | 1.0 | 链路成功概率 |
| `--ack-erasure-prob` | 0.0 | ACK 对监听节点的丢失概率 |

## 输出

默认写入 `core_agv/experiment_results/dist_sim/`：

| 文件 | 内容 |
|---|---|
| `collision_detection_summary.json` | 检测率、检测延迟、误报、新鲜度、组指标与通信统计 |
| `episode_detection_metrics.csv` | 每段参考风险是否被检测及检测延迟 |
| `truth_collision_events.csv` / `dt_collision_events.csv` | 完整观测侧与孪生侧的风险事件 |
| `group_aoii_metrics.csv` | 状态误差、组滞后、组不可用时间与车辆对时间差 |
| `freshness_device_aoi.csv` | 各设备每时隙的信息年龄与更新记录 |
| `competition_timeseries.csv` | 节点收益、信念误差、竞争与退避情况 |
| `price_timeseries.csv` | 价格、竞争节点数与成功上传数 |

## 代码结构

```
core_agv/
├── experiment/
│   ├── dist_sim.py              # ours_dist 主算法：价格反馈、退避竞争、ACK 监听
│   ├── twin.py                  # 数字孪生状态更新与 AoI / 状态误差
│   ├── models.py                # 数据包、时隙与孪生状态结构
│   ├── data_loader.py           # 数据集读取
│   ├── thresholds.py            # 任务与组状态阈值
│   ├── paths.py                 # 默认数据路径
│   └── collision/               # 碰撞几何、参考风险检测与效果评估
├── requirements.txt
├── pyproject.toml
└── README.md
```

阅读顺序建议：从 `dist_sim.py` 的 `run_distributed_simulation` 看整体循环，再看 `build_dist_decisions`、`error_belief`、`rescue_probability_two_node`、`contention_window` 和 `broadcast_ack`；孪生更新在 `twin.py`，应用层指标在 `collision/evaluate.py`。

## 仿真口径

这是离线算法验证版本：活跃车辆对按完整轨迹的当前位置构建，误差用完整轨迹与孪生状态比较，信念的运动统计从整段输入轨迹预先标定。退避按退避值排序选择上传者。这些设定用于复现实验，尚不是部署到真实车辆上的完全因果无线协议。
