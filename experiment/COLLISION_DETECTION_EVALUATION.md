# 碰撞检测及时性评估方案（Collision Detection Timeliness Evaluation）

本文档用于整理 AGV 数字孪生（Digital Twin, DT）场景中的碰撞检测及时性（Collision Detection Timeliness）实验设计、指标定义（Metric Definition）、对比方法（Baseline Methods）、当前实验结果（Experimental Results）和结果分析（Result Analysis）。后续写论文时，可以直接把其中的内容改写为实验设置、baseline 描述和结果讨论。

核心目标不是单纯最小化平均信息年龄（Average Age of Information, Average AoI），而是验证：当物理场景中的多个 AGV 进入碰撞风险状态（Collision-risk State）时，调度方法（Scheduling Policy）是否能让数字孪生端更早、更可靠地获得相关 AGV 的状态，从而及时发现碰撞风险。

## 实验目标（Experimental Objective）

实验回答的问题是：

```text
当两个 AGV 在物理场景中进入碰撞风险状态后，
哪种调度方法能让数字孪生端更早、更可靠地检测到该风险？
```

物理轨迹固定不变。不同方法只改变每个时隙（Time Slot）中哪些数据包（Packet）被传输到数字孪生端。这样可以保证对比公平：

- 源端 AGV 轨迹相同。
- 真实碰撞风险 episode 相同。
- AGV 几何尺寸和碰撞检测阈值相同。
- 信道容量相同，即每个 slot 最多传输一个数据 packet。
- 不同方法只在调度策略上不同。

因此，实验关注的是数据包调度（Packet Scheduling）对数字孪生状态一致性和碰撞风险发现能力的影响。

## 数据流程（Data Pipeline）

使用当前已经处理好的固定时隙 packet 轨迹（Fixed-slot Packet Trace）作为实验输入：

```text
data/raw/raw_trace.csv
  -> experiment.build_slot_packets
  -> data/processed/slot_packets_100ms.csv
  -> scheduler simulation
  -> DT-side device states
  -> DT-side collision detection
  -> collision timeliness and freshness metrics
```

除非固定时隙 packet 的构造方式需要修改，否则不建议直接从 `raw_trace.csv` 重新写实验逻辑。`slot_packets_100ms.csv` 应作为 AoI、AoII、碰撞检测实验的统一输入。这样后续所有方法都在同一份离线数据上比较，实验结果更容易解释。

当前仿真软件的数据发送频率为 `100 ms`，因此实验中一个 slot 对应 `100 ms`。本文中的 episode 指连续风险片段（Risk Episode），即同一对 AGV 在连续或近似连续时隙内保持碰撞风险的时间段。

## 物理真实状态（Physical Ground Truth）

对于每个时隙 `t`，处理后的 trace 中每个设备都有一个逻辑 packet。对于 AGV，packet 中包含物理位姿：

```text
AGV_i(t) = (x_i(t), y_i(t), yaw_i(t))
```

真实侧碰撞检测模块（Truth-side Collision Detector）基于这些物理位姿判断 AGV 对之间是否存在风险。当前使用的 AGV 几何参数为：

- AGV 长度：`1200 mm`
- AGV 宽度：`700 mm`
- 安全边界：`100 mm`
- 预警距离：`1000 mm`

真实侧使用两类风险：

- `body_overlap`（Body Overlap）：扩展后的 AGV 矩形发生重叠。
- `warning_distance`（Warning Distance）：两个 AGV 中心点距离低于预警阈值。

对于同一对 AGV，连续出现风险的时隙会被合并为一个风险片段（Risk Episode）。为了避免因为时隙级抖动把同一个物理事件切碎，可以允许最多 `merge_gap_slots` 个短暂间隔仍然合并到同一个 episode 中。

## 数字孪生状态（Digital Twin State）

每个调度器都运行在同一份 packet trace 上。在每个时隙中：

1. 每个设备都会生成当前时隙的候选 packet。
2. 调度器根据自身策略选择要传输的 packet。
3. 信道把被选中的 packet 传输到数字孪生端。
4. 数字孪生只更新成功收到 packet 的设备。
5. 未被传输的 AGV 保持上一次收到的孪生状态。

因此，在时隙 `t`，数字孪生端保存的 AGV 状态为：

```text
DT_AGV_i(t) = AGV_i(g_i(t))
```

其中，`g_i(t)` 表示数字孪生端当前保存的 AGV `i` 最新 packet 的生成时隙。

也就是说，DT 端看到的不是物理世界的当前状态，而是由调度与传输过程决定的“滞后状态”（Stale State）。如果两个即将碰撞的 AGV 没有被及时同步到 DT 端，DT 端就可能延迟发现风险，甚至漏检。

## 碰撞发现定义（Collision Discovery Definition）

对于一个真实碰撞风险 episode：

```text
episode e = (agv_a, agv_b, start_slot, end_slot, risk_type)
```

如果某个调度方法在第一个满足以下条件的时隙 `t` 检测到该 episode，则认为该方法发现了该风险：

- `start_slot <= t <= end_slot`
- DT 侧碰撞检测器报告同一对 AGV 存在兼容类型的风险。
- 两个相关 AGV 在 DT 端的状态都足够新。

其中，新鲜度条件（Freshness Condition）定义为：

```text
max_pair_age_slots(t) <= K
```

相关变量为：

```text
age_a(t) = t - g_a(t)
age_b(t) = t - g_b(t)
max_pair_age_slots(t) = max(age_a(t), age_b(t))
pair_skew_slots(t) = abs(g_a(t) - g_b(t))
```

建议默认值：

```text
K = 2
```

这个条件很重要。否则，DT 端可能用“一个新 AGV 状态 + 一个很旧 AGV 状态”判断出风险。这样的检测结果不能说明调度方法真的及时更新了相关 AGV 对，也不能支撑“组级快照一致性”（Group-level Snapshot Consistency）的论点。

## 核心指标（Core Metrics）

### 检测率（Detection Rate）

检测率表示真实风险 episode 中，有多少比例能在风险结束前被 DT 端发现：

```text
detection_rate = detected_episode_count / truth_episode_count
```

该指标衡量一个调度方法是否有能力发现碰撞风险事件。

### 检测延迟（Detection Delay）

对于一个已经被检测到的 episode：

```text
detection_delay_slots = first_detect_slot - truth_start_slot
detection_delay_ms = detection_delay_slots * slot_ms
```

检测延迟越低越好。这是支撑论文主张的核心指标：组感知方法应该比独立 AoI 调度更早发现碰撞风险。

### 早期检测率（Early Detection Rate）

早期检测率表示真实风险开始后，在固定 deadline 内被发现的 episode 比例：

```text
early_detection_rate(D) =
    count(detection_delay_slots <= D) / truth_episode_count
```

建议使用的 deadline：

```text
D = 3, 5, 10 slots
```

由于当前 slot 长度为 `100 ms`，对应时间分别为：

- `3 slots = 300 ms`
- `5 slots = 500 ms`
- `10 slots = 1000 ms`

这个指标比平均检测延迟更直观，适合展示“是否能在危险刚出现时及时发现”。

### 漏检率（Miss Rate）

漏检率表示真实风险 episode 在整个活跃区间内都没有被 DT 检测到的比例：

```text
miss_rate = missed_episode_count / truth_episode_count
```

漏检率越低越好。

### 成对快照偏斜（Pair Snapshot Skew）

在首次检测到风险的时隙：

```text
pair_skew_slots = abs(g_a(t) - g_b(t))
```

该指标衡量 DT 端用于判断碰撞的两个 AGV 状态是否来自接近的生成时刻。如果 `pair_skew_slots` 很大，说明 DT 端虽然检测到了风险，但它使用的是不一致的组内快照。

### 成对最大年龄（Pair Max Age）

在首次检测到风险的时隙：

```text
pair_max_age_slots = max(t - g_a(t), t - g_b(t))
pair_max_age_ms = pair_max_age_slots * slot_ms
```

该指标衡量碰撞对中“较旧的那个 AGV 状态”有多旧。越低越好。

### 误报 episode（False Alarm Episode）

DT 侧检测到的风险 episode，如果没有和真实侧同一对 AGV 的 episode 发生重叠，则记为误报：

```text
false_alarm_episode_count
false_alarm_slot_count
```

这个指标用于防止某个方法通过过度激进地报告风险来获得虚假的高检测率。

## 新鲜度辅助指标（Freshness Supporting Metrics）

除了碰撞及时性指标，还必须报告 packet 新鲜度（Packet Freshness）指标。原因是：本文方法不能只提高碰撞检测率，同时导致整体 packet 新鲜度严重恶化。否则方法只是把资源过度倾斜给少数 AGV，而牺牲其他设备状态同步。

建议报告以下指标：

- `mean_aoi_ms`：所有设备平均信息年龄（Mean AoI）。
- `max_aoi_ms`：所有设备最大信息年龄（Maximum AoI）。
- `aoi_violation_probability`：所有设备 AoI 违反概率（AoI Violation Probability），即 AoI 超过阈值的比例。
- `agv_mean_aoi_ms`：仅 AGV 的平均信息年龄（AGV-only Mean AoI）。
- `agv_max_aoi_ms`：仅 AGV 的最大信息年龄（AGV-only Maximum AoI）。
- `agv_aoi_violation_probability`：仅 AGV 的 AoI 违反概率（AGV-only AoI Violation Probability）。
- `mean_total_communication_per_slot`：每 slot 平均通信开销（Mean Communication Overhead per Slot）。

其中，全设备 AoI 和 AGV-only AoI 都需要保留：

- 全设备 AoI 用于证明系统整体同步质量没有严重退化。
- AGV-only AoI 用于证明碰撞相关设备的新鲜度没有明显恶化。

如果某个方法额外使用控制信息（Control Information）、状态上报（Status Reporting）或采样查询（Sampling Query），这部分开销也应该计入通信开销（Communication Overhead）。

## 对比方法（Baseline Methods）

当前已经实现并比较了五种 baseline：

```text
random
round_robin
max_aoi
tv_pod_like
delta_like
```

### Random（随机调度）

每个时隙随机选择一个设备发送。

作用：

- 作为弱 baseline。
- 用于验证实验流程是否能区分较差调度策略。

预期表现：

- 检测延迟较高。
- 成对快照偏斜较大。
- 漏检率较高。
- 平均 AoI 也通常较差。

### Round Robin（轮询调度）

按照固定设备顺序循环发送。

作用：

- 代表简单、公平、低复杂度的调度策略。
- 所有设备长期获得近似均匀的传输机会。

预期表现：

- 平均 AoI 较稳定。
- 但当两个 AGV 即将碰撞时，可能需要等待一整个轮询周期才能把两个 AGV 都更新到 DT 端。
- 因此在快速碰撞事件附近，仍可能漏检或延迟检测。

### Max AoI（最大信息年龄优先）

每个时隙选择当前 AoI 最大的设备。

作用：

- 代表传统“新鲜度优先”的调度策略。
- 这类方法把每个源节点看作独立对象。

预期表现：

- 平均 AoI 和峰值 AoI 通常较好。
- 但不一定能及时发现成对碰撞风险。
- 它可能更新了风险 AGV 对中的一个 AGV，却继续推迟另一个 AGV 的更新。

当前实现中，`max_aoi` 在本数据集上的结果与 `round_robin` 完全一致。这说明在当前设置下，每个 slot 所有设备都有逻辑 packet，且 AoI 演化较规则，因此 Max AoI 会退化为近似轮询行为。

### TV-PoD-like（类 TV-PoD 调度）

原论文思想（Original Paper Idea）：

- TV-PoD 来自大规模异构数字孪生同步（Large-scale Heterogeneous DT Synchronization）场景。
- 原方法使用版本信息年龄（Version Age of Information, VAoI）衡量物理实体与孪生实体之间未同步的版本差异。
- 调度器随机采样（Random Sampling）`d` 个实体。
- 只让 VAoI 超过阈值（Threshold）`gamma` 的实体参与上报。
- 在候选实体中选择 VAoI 最大者进行同步。
- 目标是在同步质量和通信开销之间取得平衡。

本文实现的 `tv_pod_like` 与原论文的差别（Differences from the Original TV-PoD）：

- 本文不是完整复现原论文 TV-PoD，而是实现一个适配当前 AGV packet 调度平台的 TV-PoD-like baseline。
- 原论文主要面向大规模 DT 系统和 VAoI 均值场分析；本文实验是离线 AGV trace 回放。
- 原论文中的“版本变化”来自实体自身状态版本；本文中使用 `observed_in_slot` 近似表示物理侧版本发生更新。
- 本文仍然保持每个 slot 最多传输一个数据 packet，但把被采样和超过阈值的实体上报计入 `reporting_overhead_count`。
- 本文没有复现原论文的均值场理论分析（Mean-field Analysis），只保留其核心调度机制：随机采样、阈值过滤、选择最大 VAoI。
- 因此论文中应写作 `TV-PoD-like`，不能声称完整复现 TV-PoD。

作用：

- 作为低开销 DT 同步类方法的代表。
- 检验“版本差异感知”调度对碰撞检测覆盖率的帮助。

预期表现：

- 可能提高变化频繁实体的同步质量。
- 如果 AGV 更新频繁，则可能提升碰撞检测率。
- 但如果 feeder/sink 更新较少，TV-PoD-like 可能长期忽略这些设备，导致全设备平均 AoI 上升。
- 由于需要采样/上报候选实体，也可能增加通信开销。

### DELTA-like（类 DELTA 调度）

原论文思想（Original Paper Idea）：

- DELTA 来自分布式错误信息年龄（Age of Incorrect Information, AoII）优化和异常上报（Anomaly Reporting）场景。
- 原方法中，每个节点知道自己的 AoII，但不知道其他节点的真实 AoII。
- 节点通过公共反馈信息（Public Feedback）推断其他节点的 AoI 或 AoII 排名。
- 节点根据信念状态（Belief）判断自己是否可能是当前最需要上报的节点。
- 原方法关注的是分布式随机接入（Distributed Random Access）、反馈推断（Feedback-based Inference）和异常信息及时上报。

本文实现的 `delta_like` 与原论文的差别（Differences from the Original DELTA）：

- 本文没有完整复现 DELTA 的分布式介质访问（Distributed Medium Access）、公共反馈推理（Public-feedback Reasoning）、碰撞解析（Collision Resolution）和动态认知逻辑（Dynamic Epistemic Logic）。
- 当前实验平台是集中式离线调度仿真（Centralized Offline Scheduling Simulation），不存在多个节点竞争同一随机接入信道的过程。
- 本文实现的是 DELTA-like 的集中式近似版本：用语义误差（Semantic Error）近似 AoII，并优先传输 AoII 超过阈值的设备。
- 对 AGV，语义误差定义为位置误差加航向角误差加权项：

```text
AoII_i(t) = position_error_i(t) + lambda_yaw * heading_error_i(t)
```

- 对 feeder/sink，语义误差可以由 `ComponentCount` 的差异表示。
- 当所有设备 AoII 都未超过阈值时，方法回退到 Max AoI。
- 因此论文中应写作 `DELTA-like` 或 `AoII-threshold baseline inspired by DELTA`，不能声称完整复现 DELTA。

作用：

- 作为语义误差感知 baseline。
- 检验“单设备 AoII 优先”是否足以解决碰撞检测问题。

预期表现：

- 相比纯 AoI 方法，可能提高碰撞风险 episode 的检测覆盖率。
- 但它本质上仍然是单设备优先级调度，没有直接优化 AGV 对的联合快照一致性。
- 因此它可能检测得更多，但不一定检测得更早。

## 本文方法思路（Proposed Method Idea）

组感知方法（Group-aware Scheduling）不应该只根据单个设备的新鲜度（Freshness）或误差（Error）调度，而应该优先传输能降低碰撞相关 AGV 对不确定性（Pair Uncertainty）的 packet。

调度打分可以设计为：

```text
score_i(t) =
    self_freshness_or_error_benefit
    + group_pair_benefit
    - communication_price
```

其中，`group_pair_benefit` 可以在以下情况下增大：

- AGV `i` 在物理空间或 DT 估计空间中接近其他 AGV。
- AGV `i` 所属 AGV 对中的另一个 AGV 最近发生明显变化。
- AGV `i` 所属 AGV 对中的另一个 AGV 状态已经较旧。
- 该 AGV 对的 `pair_skew_slots` 较高。
- 更新 AGV `i` 后，可以让风险 AGV 对中的两个 AGV 都满足新鲜度条件。

预期优势应体现在：

- 更高的检测率（Detection Rate）。
- 更低的漏检率（Miss Rate）。
- 更低的检测延迟（Detection Delay）。
- 更高的早期检测率（Early Detection Rate）。
- 更低的成对快照偏斜（Pair Snapshot Skew）。
- 更低的成对最大年龄（Pair Max Age）。
- AGV AoI 不明显高于 AoI baseline。
- 通信开销（Communication Overhead）保持在可接受范围。

因此，本文方法不应只追求“检测得更多”，还必须证明“检测得更早”，并且不能显著牺牲 packet freshness。

## 当前实验结果（Current Experimental Results）

以下结果来自当前完整 trace 上的五种 baseline 对比。核心结果如下：

| 方法（Method） | 检测率（Detection Rate） | 平均检测延迟（Mean Detection Delay, ms） | 漏检率（Miss Rate） | AGV 平均 AoI（AGV Mean AoI, ms） | 全设备平均 AoI（All-device Mean AoI, ms） | 通信开销（Comm./slot） |
|---|---:|---:|---:|---:|---:|---:|
| Random | 0.3238 | 1144.12 | 0.6762 | 1187.23 | 1191.57 | 1.00 |
| Round Robin | 0.6000 | 607.94 | 0.4000 | 649.81 | 649.79 | 1.00 |
| Max AoI | 0.6000 | 607.94 | 0.4000 | 649.81 | 649.79 | 1.00 |
| TV-PoD-like | 0.7905 | 718.07 | 0.2095 | 694.73 | 4598.51 | 2.10 |
| DELTA-like | 0.7714 | 965.43 | 0.2286 | 713.44 | 840.38 | 1.00 |

## 当前结果分析（Current Result Analysis）

### Random 结果（Random Results）

`random` 的检测率只有 `32.38%`，漏检率达到 `67.62%`，平均检测延迟为 `1144.12 ms`。同时，它的 AGV 平均 AoI 为 `1187.23 ms`，全设备平均 AoI 为 `1191.57 ms`。

这说明随机调度无法稳定维护 DT 端状态新鲜度，也无法可靠发现碰撞风险。该结果符合预期，可以作为弱 baseline，证明实验平台能够区分较差调度策略。

### Round Robin 与 Max AoI 结果（Round Robin and Max AoI Results）

`round_robin` 和 `max_aoi` 的结果完全一致：

- 检测率（Detection Rate）：`60.00%`
- 漏检率（Miss Rate）：`40.00%`
- 平均检测延迟（Mean Detection Delay）：`607.94 ms`
- AGV 平均 AoI：`649.81 ms`
- 全设备平均 AoI：`649.79 ms`
- 通信开销（Communication Overhead）：`1.00 / slot`

这说明在当前数据和信道设置下，`max_aoi` 实际退化为近似轮询。原因是所有设备在每个 slot 都有一个逻辑 packet，且 AoI 演化较规则，Max AoI 会倾向于选择长时间未更新的设备，最终与 Round Robin 形成相同或高度相似的更新顺序。

这两个方法的新鲜度表现最好，但碰撞检测率只有 `60%`，漏检率仍有 `40%`。这说明传统 AoI freshness 优化虽然能维持较低平均 AoI，但不能保证 DT 端及时获得碰撞相关 AGV 对的联合状态。

该结果可以支持论文中的一个重要动机：

```text
低平均 AoI 不等价于高质量的协同碰撞风险感知。
```

### TV-PoD-like 结果（TV-PoD-like Results）

`tv_pod_like` 的检测率最高，为 `79.05%`，漏检率降到 `20.95%`。相比 `round_robin/max_aoi`，检测率提高了约 `19.05` 个百分点，说明版本差异感知和采样式调度确实能提升碰撞风险 episode 的覆盖率。

但是，它的平均检测延迟为 `718.07 ms`，比 `round_robin/max_aoi` 的 `607.94 ms` 更高。也就是说，TV-PoD-like 检测到了更多 episode，但并没有更早检测到这些 episode。

同时，TV-PoD-like 的全设备平均 AoI 达到 `4598.51 ms`，远高于其他方法。这说明它明显偏向变化频繁或 VAoI 较高的实体，导致部分 feeder/sink 等低变化设备长期没有被更新。虽然它的 AGV 平均 AoI 为 `694.73 ms`，只比 Max AoI 高约 `6.91%`，但全系统 freshness 代价很大。

此外，TV-PoD-like 的平均通信开销为 `2.10 / slot`，高于其他方法的 `1.00 / slot`。这是因为采样和阈值上报也被计入通信开销。

因此，TV-PoD-like 的实验结论是：

- 优点：检测覆盖率最高，漏检率明显下降。
- 缺点：检测延迟没有降低，全设备 AoI 严重上升，通信开销增加。
- 适合作为 coverage-oriented baseline，但不适合作为低开销、高新鲜度的最终目标。

### DELTA-like 结果（DELTA-like Results）

`delta_like` 的检测率为 `77.14%`，漏检率为 `22.86%`。相比 Max AoI，它显著提升了碰撞风险 episode 的检测覆盖率。

但是，它的平均检测延迟为 `965.43 ms`，明显高于 `round_robin/max_aoi` 的 `607.94 ms`，也高于 TV-PoD-like 的 `718.07 ms`。这说明单设备 AoII-threshold 策略虽然能够发现更多语义变化较大的状态，但并不能保证两个相关 AGV 被及时联合更新。

从 freshness 角度看，DELTA-like 的 AGV 平均 AoI 为 `713.44 ms`，相比 Max AoI 的 `649.81 ms` 增加约 `9.79%`，属于可以接受的范围。全设备平均 AoI 为 `840.38 ms`，高于 Max AoI，但没有像 TV-PoD-like 那样失控。通信开销仍为 `1.00 / slot`，这一点较好。

因此，DELTA-like 的实验结论是：

- 优点：在不增加通信开销的情况下提高检测率，且 freshness 退化相对有限。
- 缺点：平均检测延迟较高，不能证明更早发现碰撞。
- 说明单设备 AoII 感知不足以解决组级碰撞检测及时性问题。

### 当前结果支持和不支持的论点（Supported and Unsupported Claims）

当前 baseline 结果支持以下论点：

```text
传统独立 AoI 调度虽然能维持较低平均 AoI，但无法充分保证协同 AGV 碰撞风险 episode 的检测覆盖率。
```

当前 baseline 结果也支持以下论点：

```text
语义/版本感知调度可以提高碰撞风险 episode 的检测率，并降低漏检率。
```

但是，当前 baseline 结果暂时不支持以下论点：

```text
已有语义/版本感知 baseline 能够更早发现碰撞风险。
```

原因是 TV-PoD-like 和 DELTA-like 虽然检测率更高，但平均检测延迟分别为 `718.07 ms` 和 `965.43 ms`，均高于 Max AoI/Round Robin 的 `607.94 ms`。

因此，当前结果为本文方法留下了明确空间：

```text
需要一种组感知调度方法，在保持 AoI 不明显恶化的同时，
既提高检测率，又降低检测延迟。
```

### 对后续本文方法的目标要求（Targets for the Proposed Method）

根据当前 baseline，后续本文方法至少应争取达到以下目标：

- 检测率接近或超过 TV-PoD-like：目标 `> 0.79`。
- 漏检率低于 TV-PoD-like/DELTA-like：目标 `< 0.21`。
- 平均检测延迟低于 Round Robin/Max AoI：目标 `< 608 ms`。
- AGV 平均 AoI 不明显高于 Max AoI：目标最好 `< 700 ms`。
- 全设备平均 AoI 不应像 TV-PoD-like 那样大幅上升。
- 通信开销最好保持 `1.00 / slot`；如果高于 1，需要解释额外开销换来了多少检测收益。

从论文叙事角度，可以把现有 baseline 结果解释为：

- AoI baseline：新鲜度好，但碰撞检测覆盖率不足。
- TV-PoD-like：检测覆盖率高，但全局 freshness 和通信开销代价大。
- DELTA-like：检测率高且开销低，但检测不够早。
- 本文方法：目标是在组级相关性指导下，同时改善检测覆盖率和检测及时性，并控制 freshness 退化。

## 推荐输出文件（Recommended Output Files）

每个调度方法对应一个输出目录：

```text
experiment_results/collision_eval/<scheduler>/
```

建议输出文件：

- `truth_collision_events.csv`
- `truth_collision_episodes.csv`
- `dt_collision_events.csv`
- `dt_collision_episodes.csv`
- `episode_detection_metrics.csv`
- `false_alarm_episodes.csv`
- `pair_state_timeseries.csv`
- `freshness_slot_metrics.csv`
- `freshness_device_aoi.csv`
- `collision_detection_summary.json`

其中，`episode_detection_metrics.csv` 建议包含：

- `episode_id`
- `risk_type`
- `agv_a`
- `agv_b`
- `truth_start_slot`
- `truth_end_slot`
- `detected`
- `first_detect_slot`
- `detection_delay_slots`
- `detection_delay_ms`
- `pair_skew_slots_at_detection`
- `pair_max_age_slots_at_detection`
- `pair_max_age_ms_at_detection`

`collision_detection_summary.json` 应同时包含碰撞检测指标和新鲜度指标。

## 推荐图表（Recommended Figures）

### 检测率与漏检率柱状图（Detection and Miss Rate Bar Chart）

比较以下指标：

- detection rate
- early detection rate at `300 ms`, `500 ms`, `1000 ms`
- miss rate

该图可以直观展示不同方法是否能在风险刚出现时检测出来。

### 检测延迟图（Detection Delay Figure）

比较每种方法的 `mean_detection_delay_ms`。如果数据量足够，也可以绘制 `detection_delay_ms` 的累积分布函数（Cumulative Distribution Function, CDF）。曲线越靠左，说明检测越及时。

### 成对快照偏斜分布（Pair Snapshot Skew Distribution）

比较 `pair_skew_slots_at_detection` 的平均值或分布。

该图直接支撑组级快照一致性论点：本文方法不仅要新鲜，还要让相关 AGV 的状态在 DT 端保持同步。

### Freshness tradeoff 图（Freshness Tradeoff Figure）

比较：

- 全设备 `mean_aoi_ms`
- AGV-only `agv_mean_aoi_ms`
- `aoi_violation_probability`
- `mean_total_communication_per_slot`

该图用于证明本文方法不会为了提高碰撞检测而严重牺牲 packet freshness。

### 案例时间线（Case Study Timeline）

选择一个代表性真实风险 episode，绘制：

- 真实风险活跃区间。
- 每种方法的首次检测时刻。
- 两个相关 AGV 在 DT 端的 generation slot。
- `pair_skew_slots` 随时间变化。

这个图适合解释为什么独立 AoI 方法即使平均新鲜度不错，仍可能较晚发现碰撞风险。

## 当前实现模块（Implementation Modules）

当前实现应尽量复用以下模块：

- `experiment.data_loader`：读取固定时隙 packet。
- `experiment.schedulers`：接入和对比不同调度策略。
- `experiment.twin`：维护 DT 端设备状态。
- `experiment.collision.geometry`：复用 AGV 几何与碰撞判断逻辑。
- `experiment.collision.detector`：复用真实侧风险检测逻辑。
- `experiment.collision.evaluate`：执行 DT 回放、DT 侧风险检测、episode 匹配和指标计算。
- `experiment.compare_collision_results`：汇总不同调度方法的结果并生成图表。
- `experiment.run_collision_suite`：一键运行多种调度方法并汇总可视化结果。

碰撞评估层不应该重复实现 packet 解析或几何计算。它只需要增加三部分逻辑：

- DT 状态回放（DT State Replay）。
- 真实 episode 与 DT episode 匹配（Truth-DT Episode Matching）。
- 检测及时性与 freshness 指标计算（Timeliness and Freshness Metric Calculation）。

## 运行命令（Commands）

单独运行某个调度方法：

```powershell
uv run python -m experiment.collision.run_evaluation --scheduler max_aoi --output-dir experiment_results/collision_eval/max_aoi
```

一键运行所有内置 baseline 并生成汇总结果：

```powershell
uv run python -m experiment.run_collision_suite --output-root experiment_results/collision_eval --comparison-output experiment_results/comparison --figure-format png
```

汇总已有结果并生成图表：

```powershell
uv run python -m experiment.compare_collision_results --input-root experiment_results/collision_eval --output-dir experiment_results/comparison --figure-format png
```
