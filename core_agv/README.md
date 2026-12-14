# AGV 数字孪生核心代码

本目录从原项目提取了“采集 → 时隙化 → 数字孪生同步 → 分布式调度 → 碰撞检测评估”的完整核心流程。自己的主算法为 `ours_dist`：节点使用状态误差、组状态 belief 和救援收益计算上传优先级，再根据全局价格参与退避竞争。

只保留完整主算法。未包含 Max-AoI、随机、轮询、TV-PoD-like、DELTA-like、AoV、group-greedy 等对比算法，以及消融方法、oracle 上界、批量比较和论文绘图脚本。输出中的 `max_aoi_ms` 是“最大信息年龄”指标，不是对比算法。

原项目文件保持原样；本目录内的代码不依赖父目录的 Python 模块。完整数据集和 Visual Components 场景没有重复复制。附带的短轨迹可直接运行，移动整个目录后也可使用。

## 目录说明

```text
core_agv/
├── README.md
├── requirements.txt
├── pyproject.toml
├── vc/
│   ├── receive.py              MQTT 采集、消息解析与 CSV 保存
│   ├── visualize_agv.py        MQTT 实时车辆显示
│   └── replay_raw_trace.py     原始车辆轨迹回放
├── experiment/
│   ├── build_slot_packets.py   原始记录转换为固定时隙数据包
│   ├── models.py               数据包、时隙与孪生状态结构
│   ├── data_loader.py          数据集读取
│   ├── twin.py                 孪生状态更新、AoI 与状态误差
│   ├── thresholds.py           任务和组状态阈值
│   ├── paths.py                本目录内的默认数据路径
│   ├── dist_sim.py             主算法、价格反馈、退避竞争、ACK 监听
│   └── collision/
│       ├── models.py           风险事件与检测参数
│       ├── geometry.py         车体矩形重叠与距离判断
│       ├── detector.py         完整轨迹的参考风险事件
│       ├── evaluate.py         孪生风险、检测延迟及组状态评估
│       └── run_detection.py    参考风险检测命令入口
├── data/example/               6 台 AGV + 6 个 feeder/sink 的短轨迹
└── docs/plans/                 本次提取的实施和验证计划
```

## 1. 安装和工作目录

以下 PowerShell 命令均在 `core_agv` 目录执行，请先进入该目录。需要 Python 3.9+；实时显示和回放需要 Python 自带的 Tkinter。

```powershell
cd D:\Code\python\VC_AGV\core_agv
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

也可以使用 `uv sync`，再用 `uv run python` 替换下文的 `.\.venv\Scripts\python.exe`。在当前项目中也可直接使用已有解释器 `..\.venv\Scripts\python.exe`。

## 2. 直接运行短轨迹示例

```powershell
.\.venv\Scripts\python.exe -m experiment.dist_sim
```

默认运行 `ours_dist`，先检查本目录的 `data/processed/slot_packets_100ms.csv` 和配套 metadata；两者都存在时使用它们，否则使用 `data/example/`。默认每个时隙最多上传 1 个数据包，结果输出到 `experiment_results/dist_sim/`。

示例来自原数据集 `agv_6/trace_1` 的时隙 0–300；时隙长度 100 ms，时隙 0 用于初始化，随后评估 300 个时隙（30 秒）。示例只用于验证程序流程，不用于完整实验结论。

查看可调参数：

```powershell
.\.venv\Scripts\python.exe -m experiment.dist_sim --help
```

## 3. 使用原项目的完整轨迹

显式指定 CSV 和对应 metadata。下面复用父目录中的原始数据集：

```powershell
.\.venv\Scripts\python.exe -m experiment.dist_sim `
  --trace ../data/datasets/agv_6/trace_1/processed/slot_packets_100ms.csv `
  --metadata ../data/datasets/agv_6/trace_1/processed/slot_packets_100ms_metadata.json `
  --seed 1 `
  --output-dir experiment_results/agv6_trace1
```

换成 `agv_12`、`agv_18` 或其他 `trace_*` 即可切换已有数据集。目录移动到别处后，使用新的绝对路径，或将 CSV 与 metadata 一起放入本目录的 `data/processed/`。

常用参数：

| 参数 | 默认值 | 用途 |
|---|---:|---|
| `--end-slot` | 全部 | 限制运行的最后时隙，包含该时隙 |
| `--packets-per-slot` | 1 | 每个时隙可成功上传的数据包容量 |
| `--seed` | 1 | 退避和链路随机数种子 |
| `--active-risk-distance-mm` | 2000 | 车辆对构成活跃风险组的中心距离阈值 |
| `--node-error-threshold` | 500 | 位置与朝向加权状态误差阈值 |
| `--group-aoii-threshold-slots` | 4 | 组误差滞后代理量的阈值 |
| `--target-contention` | 4 | 价格反馈所控制的平均竞争节点数 |
| `--price-eta` | 0.05 | 价格更新步长 |
| `--link-success-prob` | 1 | 链路成功概率 |
| `--ack-erasure-prob` | 0 | ACK 对监听节点的丢失概率 |
| `--aoi-guard-weight` | 0 | 可选全局新鲜度保护权重 |

## 4. 采集新数据并运行算法

先启动 Visual Components 场景及 MQTT Broker，并让场景发布 AGV 位姿。默认 Broker 地址为 `127.0.0.1:1883`。采集 6 台车的示例：

```powershell
.\.venv\Scripts\python.exe -m vc.receive `
  --broker-host 127.0.0.1 --broker-port 1883 `
  --agv-count 6 --agv-start-index 3 --duration-seconds 900
```

该命令订阅 `AGV-03` 至 `AGV-08`，以及代码中默认的 feeder/sink 主题，将 `raw_trace.csv`、位姿和计数记录写到本目录 `data/raw/`。真实主题不同可使用 `--agv-topics "AGV-03,AGV-04"`、`--component-topics "feeder_3,sink_3"`；只采集车时使用 `--component-topics ""`。已有日志会追加；采集新一轮建议指定新的 `--output-dir`。

转换为 100 ms 时隙，再运行主算法：

```powershell
.\.venv\Scripts\python.exe -m experiment.build_slot_packets --slot-ms 100
.\.venv\Scripts\python.exe -m experiment.dist_sim
```

若采集时指定了自定义目录，则通过 `build_slot_packets --input <raw_trace.csv>` 指定输入。若使用其他时隙长度，运行算法时需显式指定生成的 CSV 和 metadata。

预处理将最近已观测状态延续到后续时隙，并保留源时间与是否本时隙观测的标记。实验中的孪生 AoI 使用时隙生成时间，因此它表示调度更新的年龄，不包含全部原始采集延迟。

## 5. 查看车辆和参考风险

实时显示（在代码 `vc/receive.py` 顶部设置 Broker 与默认主题；该显示入口不使用采集命令的参数）：

```powershell
.\.venv\Scripts\python.exe -m vc.visualize_agv
```

回放新采集的原始轨迹或父目录现有轨迹：

```powershell
.\.venv\Scripts\python.exe -m vc.replay_raw_trace --input data/raw/raw_trace.csv --speed 5
.\.venv\Scripts\python.exe -m vc.replay_raw_trace --input ../data/datasets/agv_6/trace_1/raw/raw_trace.csv --speed 5
```

界面中的站点坐标和显示范围沿用原场景，可在 `vc/visualize_agv.py` 调整。短轨迹示例只含预处理后的数据，不含原始日志；回放需要采集日志或显式指定已有 raw_trace。

单独从完整观测轨迹提取参考碰撞事件：

```powershell
.\.venv\Scripts\python.exe -m experiment.collision.run_detection
```

它使用与主算法相同的默认数据选择规则，输出到 `experiment_results/collision_truth/`；也支持 `--trace`、`--metadata` 和 `--output-dir`。

## 6. 输出和阅读顺序

主算法会同时完成碰撞效果评估，无须另行运行集中式调度器。

| 文件 | 内容 |
|---|---|
| `collision_detection_summary.json` | 检测率、检测延迟、误报、新鲜度、组指标与通信统计 |
| `episode_detection_metrics.csv` | 每段参考风险是否被检测、检测延迟和检测时车辆状态年龄 |
| `truth_collision_events.csv` / `dt_collision_events.csv` | 完整观测侧与孪生侧的风险事件 |
| `group_aoii_metrics.csv` | 状态误差、组滞后、组不可用时间、车辆对时间差 |
| `freshness_device_aoi.csv` | 各设备每时隙的信息年龄和更新记录 |
| `competition_timeseries.csv` | 节点收益、belief 误差、参与竞争与退避情况 |
| `price_timeseries.csv` | 价格、竞争节点数与成功上传数 |

建议从 `dist_sim.py` 的 `run_distributed_simulation` 阅读整体循环，然后看 `build_dist_decisions`、`error_belief`、`rescue_probability_two_node`、`contention_window` 和 `broadcast_ack`。数字孪生更新在 `twin.py`，应用层指标在 `collision/evaluate.py`。

## 7. 仿真口径

这是离线算法验证版本，保留了原项目主算法的行为和评估口径：活跃车辆对按当前完整轨迹的位置构建，误差用完整轨迹与孪生状态比较，belief 的运动统计从整段输入轨迹预先标定。退避模拟按退避值排序选择上传者，`total_csma_losers` 表示未获选竞争者数量。ACK 监听更新节点对其他节点最后上传时隙的缓存。

这些设定用于离线仿真验证，尚不是部署到真实车辆上的完全因果无线协议。`--target-contention` 控制价格更新，`--target-load` 保留为负载统计参数。默认新鲜度保护权重为 0；如需讨论更新公平性，应同时查看全局 AGV AoI 和设备更新间隔。
