# 组内 AoII 感知 / 推断机制的相关文献整理

本文档整理以下问题：

> 有关联节点是否可以感知或推断组内其他节点的 AoII / freshness 状态？这一假设是否已有顶会、顶刊论文采用类似机制？

结论先行：

> **有类似先例，而且有顶会 / 顶刊级别论文支撑；但“节点利用组内 AoII belief 来优化协同 DT 的组级快照一致性”这一精确设定，目前没有被完全覆盖。**

因此，当前工作中“节点通过监听或公共反馈推断其他节点 freshness 状态”不能作为主创新点；它更适合作为实现机制。真正应强调的创新仍应是：

> 组级 snapshot incoherence 目标，以及基于组级边际收益的传输优先级设计。

---

## 1. 最接近工作：DELTA / Dynamic Epistemic Logic for AoII

### 1.1 基本信息

- **论文**：Distributed Optimization of Age of Incorrect Information with Dynamic Epistemic Logic
- **作者**：Federico Chiariotti, Andrea Munari, Leonardo Badia, Petar Popovski
- **会议**：IEEE INFOCOM 2025
- **DOI**：https://doi.org/10.1109/INFOCOM55648.2025.11044748
- **arXiv 扩展版本**：Goal-Oriented Medium Access with Distributed Belief Processing, https://arxiv.org/abs/2412.07503

### 1.2 核心思想

DELTA 研究的是分布式异常上报场景中的 AoII 优化。每个节点只知道自己的真实 AoII，不知道其他节点的真实 AoII。但所有节点可以通过公共反馈信息推断系统状态，例如：

- ACK / NACK；
- 发送者身份；
- 成功 / 碰撞 / 空闲历史；
- 公共反馈序列。

节点基于这些公共信息推断其他节点可能的 AoII 范围，并估计：

> 自己是否可能是当前 AoII 最高的节点。

随后节点使用阈值规则决定是否发送。

### 1.3 与当前工作的相似性

DELTA 与当前工作中“组内 AoII belief tracking”的相似点非常明显：

| 维度 | DELTA | 当前工作潜在机制 |
|---|---|---|
| 节点私有信息 | 自己的 AoII / anomaly 状态 | 自己的 AoII |
| 其他节点状态 | 不可直接观测 | 不可直接观测 |
| 信息来源 | ACK/NACK、发送者身份、公共反馈 | overhearing、包头、ACK/NACK、传输历史 |
| 推断内容 | 其他节点 AoII 的可能范围 | 组内其他节点 AoII belief |
| 决策方式 | 判断自己是否可能是 AoII 最高节点 | 判断自己是否对组级不一致有高边际收益 |

因此，如果当前工作声称：

> 我们首次让节点通过监听推断其他节点 AoII。

这个说法是不安全的。DELTA 已经在 INFOCOM 2025 中较深入地研究了类似机制。

### 1.4 与当前工作的关键差异

DELTA 的目标是单节点 anomaly reporting，它优化的是 AoII violation probability。它并没有建模协作组，也没有考虑组内多个状态被 DT 联合消费时产生的快照不一致。

当前工作应强调的区别是：

| 维度 | DELTA | 当前工作应强调 |
|---|---|---|
| 目标 | 单节点 AoII violation | 协作组 snapshot incoherence |
| 关键问题 | 谁最需要报告异常 | 谁传输能最大程度降低组级不一致 |
| 状态关系 | 节点异常状态基本独立 | 同组节点通过 span penalty 耦合 |
| 决策依据 | 是否为 AoII 最大节点 | 组级边际收益 |
| 应用场景 | anomaly reporting / IoT | 协同数字孪生 / 联合状态消费 |

### 1.5 对当前工作的影响

DELTA 对当前工作构成较强相似性压力。当前工作不能将 belief inference 作为主贡献，而应写成：

> 借鉴公共反馈 / 监听式 AoII 推断思想，本文将其用于协同组状态 belief tracking；不同于已有工作只优化单节点 AoII，本文关注节点传输对组级快照不一致成本的边际降低。

---

## 2. AoI / CSMA 顶刊相关工作

### 2.1 基本信息

- **论文**：On the Age of Information in a CSMA Environment
- **作者**：Ali Maatouk, Mohamad Assaad, Anthony Ephremides
- **期刊**：IEEE/ACM Transactions on Networking, 2020
- **DOI**：https://doi.org/10.1109/TNET.2020.2971350
- **DBLP**：https://dblp.org/rec/journals/ton/MaatoukAE20
- **arXiv**：https://arxiv.org/abs/1901.00481

### 2.2 核心思想

该论文研究 CSMA 环境下的 AoI 最小化，通过随机混合系统等工具分析和优化 backoff / CSMA 参数，以降低平均 AoI。

### 2.3 与当前工作的关系

它与当前工作有关，但不是直接竞争关系：

- 它支持“CSMA / backoff 可以作为 freshness-aware MAC 的实现基础”；
- 但它不研究 AoII belief；
- 不研究节点推断其他节点 freshness；
- 不研究协作组或组级 span；
- 不研究 DT 快照一致性。

因此，这篇更适合作为 MAC / CSMA freshness 调度背景，而不是组内 AoII 感知的直接先例。

---

## 3. Correlated Sources / 相关源监测方向

### 3.1 基本信息

- **论文**：Monitoring Correlated Sources: AoI-Based Scheduling is Nearly Optimal
- **作者**：Rudrapatna Vallabh Ramakanth, Vishrant Tripathi, Eytan H. Modiano
- **会议版本**：IEEE INFOCOM 2024
- **期刊版本**：IEEE Transactions on Mobile Computing, 2025
- **arXiv**：https://arxiv.org/abs/2312.16813
- **TMC DOI**：https://doi.org/10.1109/TMC.2024.3471391
- **INFOCOM DOI**：https://doi.org/10.1109/INFOCOM52122.2024.10621253

### 3.2 核心思想

该工作研究多个相关源的监测问题。当源之间存在统计相关性时，调度某一个源可能间接改善对其他源的估计。论文表明，在一定模型下，AoI-based scheduling 即使忽略相关性，也可以获得近似最优性能。

### 3.3 与当前工作的关系

该方向与当前工作的“关联节点 / 协作组”概念相关，但机制不同：

| 维度 | Correlated Sources | 当前工作 |
|---|---|---|
| 相关性来源 | 源的统计相关性 | DT 联合消费同组状态，产生快照一致性需求 |
| 优化目标 | 监测误差 / AoI-based 近似 | group snapshot incoherence |
| 决策主体 | 通常是 scheduler | 分布式节点 + 云端价格 |
| 是否节点推断 peer AoII | 否 | 是，作为实现机制 |
| 是否考虑组内 span | 否 | 是 |

### 3.4 对当前工作的影响

这类工作说明“源之间有关联”已经是重要研究方向，但它没有覆盖当前工作中的：

- 组内 AoII span；
- 协同 DT 快照错位；
- 节点侧组状态 belief；
- 价格引导的分布式组级边际收益调度。

因此，它是重要相关工作，但不是最直接威胁。

---

## 4. Age of Synchronization 相关工作

### 4.1 代表论文

- **Scheduling to Minimize Age of Synchronization in Wireless Broadcast Networks with Random Updates**
  - arXiv: https://arxiv.org/abs/1907.07380

- **Age of Synchronization Minimization Algorithms in Wireless Networks with Random Updates under Throughput Constraints**
  - Entropy, 2023
  - DOI: https://doi.org/10.3390/e25091331
  - PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC10529603/

### 4.2 与当前工作的关系

Age of Synchronization (AoS) 关注 receiver 与 source 之间是否同步，和 DT 同步问题有概念联系。

但这些工作通常关注：

- 单个 receiver 与多个 source 的同步；
- broadcast network 的调度；
- MDP / index-like / max-weight 等策略；
- throughput constraint 下的同步性能。

它们一般不处理：

- 协作组内多个实体状态之间的相互一致性；
- 组内 max-min span；
- 节点通过 overhearing 推断同组其他节点 AoII；
- 组级边际收益优先级。

因此，它们可作为 freshness / synchronization metric 的相关文献，但不直接覆盖当前思路。

---

## 5. DT 同步低开销调度：TV-PoD

### 5.1 基本信息

- **论文**：Low-Overhead Scheduling for Synchronization in Large-Scale Heterogeneous Digital Twin Systems
- **作者**：Zifan Zhou, Juaren Steiger, Yin Sun, Bin Li
- **会议**：IEEE INFOCOM 2026
- **PDF**：https://bpb-us-e1.wpmucdn.com/sites.psu.edu/dist/a/136919/files/2026/01/INFOCOM2026_digital_twins.pdf
- **项目主页 / 论文列表**：https://sites.psu.edu/binli/publications/
- **CARLA-Twin**：https://github.com/Ziefen-Chou/CARLA-TWIN

### 5.2 核心思想

TV-PoD 用 VAoI 衡量 physical entity 与 twin representation 之间的版本差异。中心 scheduler 随机采样 d 个实体，只让 VAoI 超过阈值的实体上报，并选择其中 VAoI 最大的实体进行更新。

其重点是：

- 大规模 DT；
- 低通信开销；
- entity-level synchronization；
- mean-field analysis；
- CARLA 系统验证。

### 5.3 与当前工作的关系

TV-PoD 与当前工作在 DT 同步大叙事上非常接近，但它不是节点组内 AoII belief 机制：

| 维度 | TV-PoD | 当前工作 |
|---|---|---|
| 调度方式 | 中心 scheduler 抽样、收集、决策 | 云端价格 + 节点分布式竞争 |
| 信息获取 | 被抽样实体主动报告 VAoI | 节点通过 overhearing 维护组内 belief |
| 优化粒度 | 单实体 VAoI | 协作组快照一致性 |
| 是否有组内 span | 否 | 是 |
| 是否考虑节点间联合消费 | 否 | 是 |

### 5.4 对当前工作的影响

TV-PoD 已经占据“大规模 DT 低开销同步调度”这一宽泛主题。因此当前工作必须避免和它正面竞争这个叙事，而应强调：

> TV-PoD 关注单实体和 DT 副本之间的同步，而当前工作关注同一协作组内多个 DT 状态之间的联合快照一致性。

---

## 6. Overhearing / Eavesdropping Freshness 相关方向

检索中还发现一些与 overhearing、eavesdropping、Age of Leaked Information 相关的 freshness 工作，例如：

- **Analysis and Optimization of Age of Information and Age of Leaked Information for IoT Networks**
  - IEEE Wireless Communications Letters, 2024
  - DOI: https://doi.org/10.1109/LWC.2024.3481059

- **AoI-Based Transmission Scheduling for Cyber-Physical Systems Over Fading Channel Against Eavesdropping**
  - IEEE Internet of Things Journal, 2024
  - IEEE Xplore: https://ieeexplore.ieee.org/abstract/document/10225521

这些工作说明 wireless overhearing / unintended receiver freshness 是一个存在的研究方向，但它们通常关注信息泄露、隐私或安全，不是让同组节点利用 overhearing 来做协同调度。

因此，它们和当前工作的关系较弱，主要可作为“无线广播特性使 overhearing 可行”的背景参考。

---

## 7. 综合判断

### 7.1 已经有明确先例的部分

以下部分已经有顶会 / 顶刊论文支撑或覆盖：

1. **节点通过公共反馈推断其他节点 freshness / AoII 状态**  
   DELTA / INFOCOM 2025 是非常直接的先例。

2. **CSMA / random access 下 freshness-aware MAC 设计**  
   Maatouk et al., IEEE/ACM ToN 2020 是重要背景。

3. **DT 中低开销同步调度**  
   TV-PoD / INFOCOM 2026 已经覆盖较完整。

4. **相关源监测与 AoI 调度**  
   INFOCOM 2024 / TMC 2025 的 correlated sources 工作覆盖相关源调度的一部分。

### 7.2 尚未被完全覆盖的部分

当前工作仍可能有空间的部分是：

1. **组级 snapshot incoherence 目标**  
   不只是 entity-level synchronization，而是组内联合快照一致性。

2. **span penalty 导致的组内耦合**  
   节点传输价值不只取决于自身 AoII，还取决于它对组内 max-min span 的影响。

3. **基于组边际收益的分布式调度**  
   节点不是判断“我是不是 AoII 最大”，而是判断“我传输是否能最大程度降低组级不一致成本”。

4. **混合系统中的统一价格竞争**  
   独立节点可视为 singleton group，有关联节点有额外 sync benefit，所有节点通过同一个 λ 和 MAC 竞争。

---

## 8. 对当前工作的写法建议

### 8.1 不建议写法

不建议将主创新写成：

> We propose a novel mechanism for nodes to infer peers' AoII via overhearing.

原因是 DELTA 已经非常接近。

也不建议写成：

> We propose a low-overhead DT synchronization scheduling policy.

原因是 TV-PoD 已经覆盖这个大叙事。

### 8.2 建议写法

更安全的表述是：

> Inspired by public-feedback-based AoII inference in distributed random access, we use overheard freshness information as a lightweight mechanism for local group-state belief tracking. Different from existing AoII inference protocols that prioritize the node with the largest individual AoII, our goal is to minimize group-level snapshot incoherence, where a transmission is valuable only if it reduces the joint inconsistency of a correlated group.

中文表述：

> 本文借鉴已有公共反馈 / 监听式 AoII 推断思想，但不同于已有工作只优化单节点 AoII，本文将该机制用于估计协作组的组级不一致状态，并据此计算传输的组级边际收益。

### 8.3 推荐 related work 论述结构

在论文 related work 中，可以分成三类：

1. **AoII and distributed random access**  
   讨论 DELTA，承认公共反馈推断 AoII 已有工作。

2. **DT synchronization and low-overhead scheduling**  
   讨论 TV-PoD，承认低开销 DT 同步已有工作。

3. **Correlated / group-aware freshness**  
   讨论 correlated sources、AoS 等工作，指出它们没有处理协同 DT 组级快照一致性。

然后引出本文缺口：

> Existing works either optimize individual AoII/VAoI or exploit distributed belief for anomaly reporting. None of them directly addresses group-level snapshot incoherence in collaborative DT systems, where the scheduling value of a transmission depends on its marginal effect on the joint consistency of a correlated group.

---

## 9. 最终评价

有关联节点感知或推断组内其他节点 AoII 这一设定是合理的，也有文献先例支撑，尤其是 DELTA / INFOCOM 2025。

但这也意味着：

- 该机制不能作为当前工作的主创新；
- 它更适合作为当前算法的底层信息获取机制；
- 当前工作的主创新必须放在组级快照一致性目标和组边际收益调度上。

最终判断：

> “节点推断其他节点 AoII”已有强相关先例；“节点利用组内 AoII belief 优化协同 DT 的组级 snapshot incoherence”仍可能有研究空间，但必须通过清晰问题建模和强实验对比来证明其必要性。

---

## 10. 参考链接

- DELTA / INFOCOM 2025 DOI: https://doi.org/10.1109/INFOCOM55648.2025.11044748
- DELTA arXiv: https://arxiv.org/abs/2412.07503
- On the Age of Information in a CSMA Environment DOI: https://doi.org/10.1109/TNET.2020.2971350
- On the Age of Information in a CSMA Environment DBLP: https://dblp.org/rec/journals/ton/MaatoukAE20
- Monitoring Correlated Sources arXiv: https://arxiv.org/abs/2312.16813
- Monitoring Correlated Sources TMC DOI: https://doi.org/10.1109/TMC.2024.3471391
- Scheduling to Minimize Age of Synchronization arXiv: https://arxiv.org/abs/1907.07380
- AoS under Throughput Constraints DOI: https://doi.org/10.3390/e25091331
- AoS under Throughput Constraints PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC10529603/
- TV-PoD INFOCOM 2026 PDF: https://bpb-us-e1.wpmucdn.com/sites.psu.edu/dist/a/136919/files/2026/01/INFOCOM2026_digital_twins.pdf
- PSU SNeC Lab publications: https://sites.psu.edu/binli/publications/
- CARLA-Twin GitHub: https://github.com/Ziefen-Chou/CARLA-TWIN
- Age of Leaked Information DOI: https://doi.org/10.1109/LWC.2024.3481059
- AoI Scheduling Against Eavesdropping: https://ieeexplore.ieee.org/abstract/document/10225521
