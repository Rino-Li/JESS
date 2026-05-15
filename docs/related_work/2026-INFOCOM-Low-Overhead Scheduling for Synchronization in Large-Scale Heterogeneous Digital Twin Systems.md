# Low-Overhead Scheduling for Synchronization in Large-Scale Heterogeneous Digital Twin Systems

Zifan Zhou $ ^{*} $, Juaren Steiger $ ^{*} $, Yin Sun $ ^{\dagger} $, and Bin Li $ ^{*} $

 $ ^{*} $Department of Electrical Engineering, The Pennsylvania State University, University Park, Pennsylvania, USA

 $ ^{\dagger} $Department of Electrical and Computer Engineering, Auburn University, Auburn, Alabama, USA

Abstract—Digital Twin (DT) creates a twin world of physical systems, enabling intelligent decision-making through predictive simulation and data analysis. Its effectiveness relies on precise synchronization between physical and twin worlds through up-to-date data transmission, which is challenging in large-scale deployments. This work explores a large-scale DT system where heterogeneous physical entities share a common network resource to update state. We quantify synchronization error using Version Age of Information (VAoI), tracking the number of unsynchronized updates. Baseline policies suffer from either poor synchronization or high communication overhead. As such, we propose a low-overhead Threshold-based VAoI-aware Power-of-d (TV-PoD) policy, wherein the scheduler randomly samples d entities, among which selects those with VAoI exceeding the threshold, and schedules the one with the maximum VAoI for state update. Analyzing TV-PoD is challenging due to the coupled VAoI processes across entities. In the large-system limit, such coupling becomes negligible, allowing us to develop a VAoI-oriented mean-field framework that characterizes system-level VAoI dynamics in heterogeneous settings, and quantifies TV-PoD's performance. Simulations validate our theoretical results and demonstrate that TV-PoD enables substantial overhead reduction while preserving synchronization quality. DT prototyping confirms the practical feasibility of our policy. To facilitate research in DT networking, we open-source the prototype [1].

## I. INTRODUCTION

Digital Twin (DT) technology creates a virtual counterpart of physical systems by continuously collecting real-time data from them. A typical DT system consists of three key components: the physical entities, the twin world comprising their virtual representations, and bidirectional information feedback links that enable synchronization and reverse feedback (see Fig. 1). This architecture supports predictive simulation and data-driven analysis in the twin world, which in turn greatly enhances decision-making in the physical world. As a result, DT has attracted significant attention from both academia and industry. Notably, NVIDIA has introduced innovative DT platforms—such as Omniverse and COSMOS [2]—to facilitate fast and accurate deployment of DT systems.

The performance of a DT system heavily depends on the synchronization between the physical and twin worlds. For instance, in a DT-enabled intelligent traffic system, vehicles act as mobile data sources, continuously transmitting rich, high-dimensional data (e.g., LiDAR point clouds and RGB-D images) to the cloud. These data streams enable precise, real-time reconstruction of the twin world, supporting advanced data analytics and intelligent traffic control. However, in large-scale physical systems, data transmission delays caused by limited network resources can significantly impair synchronization accuracy, leading to an increasing mismatch between the physical and virtual representations. This desynchronization can result in erroneous traffic control decisions, ultimately increasing the risk of collisions and traffic congestion. This highlights a central question in DT networking research: how to allocate constrained network resources among a large number of physical entities to minimize synchronization error between the physical and twin worlds?

In this paper, we investigate the problem of state synchronization and communication overhead optimization in large-scale DT systems, with various types of physical entities exhibiting diverse state update frequencies. To quantify synchronization error, we employ the Version Age of Information (VAoI) instead of the Age of Information (AoI). While AoI has been extensively employed as a performance metric (e.g., [3]–[5], and see [6] for an overview), it merely measures the time gap since an entity was last scheduled. In contrast, VAoI captures the number of real state updates that have not been synchronized within the twin world, and thus more accurately captures the synchronization error.

To achieve low synchronization error, it is ideal to prioritize updating the physical entity with the maximum VAoI. However, two significant challenges arise: (1) each entity operates independently and lacks knowledge of others' versions; and (2) requiring all entities to report their versions to the scheduler results in prohibitive communication overhead. This kind of dilemma is commonly encountered in queueing systems, where it is impractical for the job dispatcher to query every queue's occupancy. A good solution is the queue length-based Power-of-d policy, widely used in load balancing (e.g., [7]–[9]), where it randomly samples d queues and assigns the incoming job to the shortest among them. We adapt this idea to the DT scenario by formulating a VAoI-aware Power-of-d (VPoD) policy that requests d entities at random to report their versions and schedules the maximum, balancing synchronization and communication overhead. However, achieving lower synchronization error typically requires a larger d, which

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//15ca6284-df1d-4d5d-9f9c-087cc2a5a8a3/markdown_1/imgs/img_in_image_box_95_102_1125_349.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A31Z%2F-1%2F%2F7ca948291f4e0faa89e0bcb0e4b085f4753b62d2ff8187e031d432ece1212225" alt="Image" width="84%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 1: A Large-Scale Digital Twin System for Smart City and Traffic Management: including the physical world with real entities (left), the twin world with virtual representations (right), and bidirectional information feedback link (middle).</div> </div>


increases communication overhead. This added overhead may be unnecessary—particularly when entities have not undergone significant state changes since they were last scheduled.

To further reduce communication overhead, we introduce a variant of the VPoD policy under which each physical entity only reports its version if its VAoI exceeds a threshold  $ \gamma $, referred to as Threshold-based VAoI-aware Power-of-d (TV-PoD) scheduling policy. Directly analyzing the performance of TV-PoD—specifically, the average VAoI and communication overhead—is challenging due to the interdependencies among the VAoI dynamics of physical entities. However, these dependencies diminish under the large-system limit, known as the mean-field assumption, as demonstrated through simulations in Section VI. This assumption enables tractable performance analysis of the TV-PoD policy. Nonetheless, system heterogeneity introduces significant complexity in deriving the steady-state distribution of VAoI. To address this, we characterize the dynamics of aggregated VAoI, which allows us to obtain its steady-state distribution and subsequently analyze both the average VAoI and communication overhead. Our main contributions are listed below:

- We first model a large-scale heterogeneous DT system that reflects practical DT scenarios. In our model, each physical entity belongs to a class and independently updates its state according to a class-specific updating rate. As such, it remains general and adaptable across a wide range of DT systems.

• Then, we propose the Threshold-based VAoI-aware Power-of-d (TV-PoD) scheduling policy, which randomly samples physical entities, selects those with VAoI exceeding a predefined threshold  $ \gamma $, and schedules the one with the maximum VAoI for state update.

• Next, we develop a novel mean-field analytical framework to capture the system-level VAoI dynamics under the TV-PoD policy. By focusing directly on the aggregate behavior, this framework avoids the coupled expressions that typically arise in per-class analyses. In contrast to prior work, which provides analytical results only for the case of d = 2, our approach enables the analysis of system performance for arbitrary values of d.

- In Proposition 1 and Proposition 2, we present the method for calculating the average VAoI and communication overhead, respectively. We also quantify how they are affected by algorithmic parameters d and  $ \gamma $.

- We then conduct extensive numerical simulations to validate the accuracy of our mean-field analysis and demonstrate the outstanding performance of our proposed policy compared with the low-VAoI and low-communication overhead baseline policies.

- Finally, we prototype a DT system using CARLA, an open-source simulator tailored for autonomous driving research, which provides a highly realistic environment with configurable sensors and diverse road structures [10]. Within this DT framework, we implement our proposed TV-PoD policy alongside several baseline scheduling policies. Experimental results demonstrate that the TV-PoD policy consistently outperforms the baselines in terms of application-level DT performance metrics, such as synchronization error and vehicle collision rate. To support further research in DT networking, we open-source our platform [1].

Notations: We use bold font to denote vectors. The notation  $ [N] $ represents the set  $ \{1,2,\ldots,N\} $, and  $ Z^{+} $ denotes the set of non-negative integers.

## II. RELATED WORK

In this section, we present a brief overview of prior research on Version Age of Information (VAoI) and mean-field analysis, which are closely related to our work.

a) Version Age of Information (VAoI): AoI and its variants (e.g., average AoI, peak AoI) have been widely studied recently for time-sensitive cyber-physical systems (e.g., [5], [11]–[18]). While AoI effectively measures data freshness by capturing the time elapsed since the last update, it fails to capture how much the state of a physical entity has actually changed. For example, a parked vehicle may have increasing AoI despite little to no change in its position. This limitation leads to unnecessary penalties in value assessment, particularly when the source exhibits low variability [19], [20]. To address this, Version Age of Information (VAoI) was proposed [21] as a more nuanced metric that captures the informational value by accounting for state changes [19]–[23] and it has been

increasingly adopted in dense sensing and gossip network studies [19]–[25]. For instance, Akar et al. [19] employed VAoI to evaluate monitoring systems, and Yates [21] analyzed VAoI behavior in gossip-based sensor networks.

Although VAoI aligns more naturally with the characteristics of DT systems, most existing DT studies still rely on AoI-based metrics (e.g., [12]–[15]). For example, Shu et al. [12] optimized long-term AoI in a DT-assisted energy dispatch scenario, and Li et al. [13] used AoI to evaluate service quality in DT-enabled mobile edge computing. While these studies offered rigorous mathematical models and optimization frameworks for DT systems, they overlooked the practical feasibility of deploying such algorithms in large-scale, real-world implementations. Moreover, to the best of our knowledge, no prior work has incorporated VAoI into the analysis or design of DT systems.

b) Mean-field Analysis: The queue length-based Power-of-d policy is a well-established approach in load balancing, recognized for effectively balancing resource consumption and system performance. In homogeneous scenarios, where servers or data sources' dynamic characteristics are assumed identical, several analytical methods effectively characterize the performance of this policy (see [8], [9], [26]–[30]). However, the homogeneity assumption limits the practical value of this policy, making it less applicable to diverse and dynamic real-world systems. Mukhopadhyay et al. [31] studied a heterogeneous system and their results reveal that as d increases, the equations quantifying each data source become tightly coupled, making analysis increasingly complex and ultimately intractable for larger d. Unlike the homogeneous case, which admits general and elegant solutions, a unified and tractable framework for Power-of-d type scheduling in heterogeneous systems, particularly when d > 2, remains scarce. In particular, no existing work has analyzed the VAoI-aware Power-of-d scheduling policy under a mean-field framework or incorporated a threshold mechanism to mitigate unnecessary resource consumption. Moreover, while most existing studies focus solely on d = 2, our work provides a general expression for arbitrary fixed d and predefined threshold.

## III. SYSTEM MODEL

We consider a DT system consisting of $N$ entities in the physical world indexed by $n=1,2,\ldots,N$, and a twin world deployed in a cloud server that maintains virtual representations of entities according to received real-time state data. Each entity belongs to one of $K$ classes indexed by $k=1,2,\ldots,K$. For example, classes in a DT-enabled intelligent traffic correspond to different types of vehicles, e.g., SUV, sedan, and truck. We use $\rho_k$ to denote the fraction of class-$k$ entities, where $\rho_k\geq0$ for all $k$ and $\sum_{k=1}^K\rho_k=1$. Let $\boldsymbol{\rho}\triangleq(\rho_k)_{k=1}^K$.

Each physical entity records its state whenever it changes, or periodically if its state is changing continuously. We let  $ V_n(t) $ denote entity  $ n $'s version at time  $ t $, which is incremented by 1 after every recording. Therefore, the version is a simple non-negative integer that is typically much smaller in message size compared to the state data, which may include large datasets.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//15ca6284-df1d-4d5d-9f9c-087cc2a5a8a3/markdown_2/imgs/img_in_chart_box_633_103_1106_396.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A33Z%2F-1%2F%2F05416fd6b6a0a2a867ec7caaecab08c60e23eb66ea061df3f479245a13963f6a" alt="Image" width="38%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 2: Evolution of VAoI and AoI with time.</div> </div>


such as images, LiDAR point clouds, and other sensor readings. We assume the time between any two consecutive version updates for an entity belonging to class  $ k $ is independently exponentially distributed with rate  $ \lambda_k $, i.e.,  $ V_n(t) $ is a Poisson process and different entities’ versions are independent.  $ \lambda \triangleq (\lambda_k)^{K}_{k=1} $ denotes the vector of heterogeneous version update rates. This heterogeneity has practical implications. For instance, trucks typically travel at lower speeds than sedans due to safety constraints. Consequently, their virtual representations require less frequent version updates to remain synchronized, compared to those of sedans.

We consider collision-free policies, allowing only one physical entity to upload its state to the twin world at a time, which is determined by a centralized scheduler. To facilitate the scheduling decision, the scheduler maintains an estimate  $ \widehat{V}_n(t) $ of each entity  $ n $'s version  $ V_n(t) $ at time  $ t $, which represents the latest version of the entity's state received by the twin world. Before the scheduler schedules an entity, we allow it to probe the VAoI of physical entities in order to make a better decision. If the communication channel becomes available at time  $ t $, a scheduling cycle proceeds in two phases: 1) Version Reporting Phase: The scheduler broadcasts a version request to physical entities, and the entities will report their version to the scheduler; 2) Scheduling Phase: The scheduler then schedules an entity to upload its state to the twin world based on the received version reports. We assume the time taken for each scheduling cycle is exponentially distributed $ ^1 $ with rate  $ N_\mu $. The entire DT system model is illustrated in Fig. 1.

We define the average communication overhead  $ \overline{C}^{n} $ under the scheduling policy  $ \pi $ as the average number of entities that report their version to the scheduler over scheduling cycles $ ^{2} $. The state mismatch between a physical entity and its virtual representation is quantified by the VAoI  $ Q_{n}(t) \triangleq $

 $ V_n(t) - \hat{V}_n(t) $, which defines the difference between the entity's true version  $ V_n(t) $ and the scheduler's estimate  $ \hat{V}_n(t) $. Fig. 2 compares the dynamics of AoI and VAoI and how they correspond to the true state evolution. We note that the AoI and VAoI differ the most when the state changes infrequently, as the VAoI directly measures the number of version changes since the entity was last scheduled, but the AoI just measures the time gap. We use  $ Q_n^{(\pi)}(t) $ to denote the VAoI of entity  $ n $ at time  $ t $ under a scheduling policy  $ \pi $. Let  $ \overline{Q}^{(\pi)} $ denote the average VAoI, computed by averaging over both time and entities. Our goal then is to design a scheduling policy  $ \pi $ that minimizes both the average VAoI  $ \overline{Q}^{(\pi)} $ and the average communication overhead  $ \overline{C}^{(\pi)} $.

## IV. Baseline Policies and Their Performance

In this section, we present three baseline scheduling policies and evaluate their performance in terms of average VAoI and communication overhead.

### A. Baseline Policies

We consider the following baseline scheduling policies.

Policy 1. The Proportional Randomized (PropRand) Policy: In the PropRand policy, each of the  $ N\rho_k $ entities belonging to each class  $ k $ is assigned the same probability  $ p_k^* $ of being scheduled (i.e.,  $ \sum_{k=1}^K N\rho_k p_k^* = 1 $). Here,  $ p_k^* $ is chosen to minimize the average VAoI.

Policy 2. The Round-Robin (RR) Policy: The RR policy schedules entity 1 in the first scheduling cycle, entity 2 in the second cycle, entity N in the  $ N^{th} $ cycle, and then returns to scheduling entity 1 in the  $ (N+1)^{th} $ cycle, and so on.

Policy 3. The Maximum VAoI (MaxVAoI) Policy: The MaxVAoI policy requests the version from all N physical entities and schedules the entity  $ \widehat{n}(t) \in \arg\max_{n \in [N]} Q_n(t) $ with the maximum VAoI during a scheduling cycle when the communication channel becomes available at time t.

Next, we analyze and compare the performance of these three baseline policies, which motivates our scheduling design.

### B. Performance Comparison of the Baseline Policies

In the PropRand policy, the scheduling probability  $ p_{k}^{*} $ assigned to each of the  $ N\rho_{k} $ entities belonging to each class k is given by solving the following problem:

 $ \min_{\mathbf{p}\in[0,1]^{K}}\sum_{k=1}^{K}\rho_{k}\underbrace{\left(\frac{\lambda_{k}}{p_{k}N\mu}\right)}_{mean class-k VAoI}\quad s.t.\quad\sum_{k=1}^{K}N\rho_{k}p_{k}=1. $ 

Explicitly, the optimal solution is given by  $ p_k^* = \frac{\sqrt{\lambda_k}}{N \sum_{i=1}^K \rho_i \sqrt{\lambda_i}} $ for each class  $ k $. Then  $ \overline{Q}_k^{\text{PropRand}} \triangleq \frac{\lambda_k}{p_k^* N \mu} $ denotes the average VAoI of class  $ k $, which can be characterized using an individual Continuous-Time Markov Chain (CTMC) with version update rate  $ \lambda_k $ and service rate  $ p_k^* N \mu $. As such,

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//15ca6284-df1d-4d5d-9f9c-087cc2a5a8a3/markdown_3/imgs/img_in_chart_box_643_118_1091_456.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A35Z%2F-1%2F%2Fff5058437c908b463c70ee832461d24cf70d05e7e3e1769379e04b4d65b0aa5f" alt="Image" width="36%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 3: Average VAoI comparison among baseline policies.</div> </div>


<div style="text-align: center;"><div style="text-align: center;">TABLE I: Performance Comparison among Baseline Policies</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Policy Metric</td><td style='text-align: center; word-wrap: break-word;'>PropRand</td><td style='text-align: center; word-wrap: break-word;'>RR</td><td style='text-align: center; word-wrap: break-word;'>MaxVAoI</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Average VAoI</td><td style='text-align: center; word-wrap: break-word;'>High</td><td style='text-align: center; word-wrap: break-word;'>Medium</td><td style='text-align: center; word-wrap: break-word;'>Extremely Low</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Communication Overhead</td><td style='text-align: center; word-wrap: break-word;'>0</td><td style='text-align: center; word-wrap: break-word;'>0</td><td style='text-align: center; word-wrap: break-word;'>Extremely High</td></tr></table>

 $ \overline{Q}_{k}^{\text{(PropRand)}} $ can be derived using the global balance equation (detailed calculations are omitted due to space limitations).

It is evident that both the PropRand and RR policies do not need physical entities to report their versions in each scheduling cycle, resulting in zero communication overhead. In contrast, the MaxVAoI policy requires all physical entities to report their versions, incurring a communication overhead of N. Fig. 3 compares the average VAoI among these three baseline policies under the setting with  $ K = 6 $ classes,  $ \lambda = \{0.9, 0.6, 0.4, 0.7, 0.8, 0.25\} $, and  $ \rho = \{0.1, 0.2, 0.2, 0.3, 0.1, 0.1\} $. As shown in Fig. 3, the MaxVAoI policy achieves the lowest average VAoI, and consequently the smallest synchronization error between the physical and twin worlds, but at the cost of prohibitive communication overhead. Interestingly, the RR policy outperforms the PropRand policy even when the latter uses optimal scheduling probabilities, as the stochastic nature of PropRand leads to inefficient consecutive updates. These baseline policies thus present a trade-off: they either incur significant communication overhead or suffer from high average VAoI, leading to large synchronization errors, as summarized in Table I. This observation motivates the design of a new policy that can simultaneously achieve low average VAoI and low communication overhead.

## V. ALGORITHM DESIGN AND MEAN-FIELD ANALYSIS

In this section, we propose a new Threshold-based VAoI-aware Power-of-d (TV-PoD) scheduling policy, and use mean-field analysis to characterize its average VAoI and communication overhead performance.

### A. Threshold-based VAoI-Aware Power-of-d (TV-PoD) Policy

We first define our proposed scheduling policy and intuitively explain its behavior. These intuitions will be formally

examined through mean-field analysis in the next subsection.

Policy 4. Threshold-based VAoI-aware Power-of-d (TV-PoD) Policy: When the communication channel becomes available at time t, a scheduling cycle proceeds as follows:

(1) The scheduler broadcasts a version request to d physical entities  $ n_{1}, n_{2}, \ldots, n_{d} $ chosen uniformly at random.

(2) For each $i = 1, 2, \ldots, d$, physical entity $n_i$ reports its version only if its VAoI is at least the threshold $\gamma^3$, i.e., $Q_{n_i}(t) \geq \gamma$.

(3) Among the physical entities that report their versions, the scheduler schedules the one with maximum VAoI, i.e., it schedules  $ \widehat{n}(t) \in \arg \max_{n_i: Q_{n_i}(t) \geq \gamma} Q_{n_i}(t) $.

In our TV-PoD policy, the threshold  $ \gamma $ governs entities' reporting behavior. Note that when the threshold  $ \gamma = 0 $, the TV-PoD policy reduces to the VPoD policy, analogous to the power-of-d policy in load balancing. We use  $ (d, \gamma) $ to denote the TV-PoD policy with parameters  $ d $ and  $ \gamma $. Intuitively, increasing  $ \gamma $ leads to a higher average VAoI and lower communication overhead, as a higher  $ \gamma $ requires entities to reach a higher VAoI before data transmission. In contrast, increasing  $ d $ results in a lower average VAoI but higher communication overhead, since selecting from more candidates increases the likelihood of scheduling the entity with a larger VAoI. We will rigorously prove these insights in the next subsection.

### B. Mean-Field Analysis

While the version  $ V_n(t) $ of each entity  $ n $ is a Poisson process that evolves independently from the versions of other physical entities, its VAoI  $ Q_n(t) $ does not. For example, if entity  $ n $ is currently scheduled, the VAoI of all other entities cannot decrease, since only one entity can be scheduled at a time. In the large-system limit (i.e.,  $ N \to \infty $), these dependencies vanish $ ^4 $, thus facilitating our analysis under the TV-PoD policy.

We now characterize the system-level (i.e., aggregated VAoI) dynamics under the TV-PoD policy with parameters  $ d $ and  $ \gamma $ in the large-system limit and introduce the following notations to facilitate the analysis. Let  $ \nu_{k,m}^{(d,\gamma)}(t) $ denote the fraction of class- $ k $ entities with VAoI equal to  $ m $ at time  $ t $, and let  $ q_{k,m,0}^{(d,\gamma)}(t) $ represent the fraction of those entities whose VAoI transitions from  $ m $ to  $ 0 $ (i.e., are selected for state updates) at time  $ t $. Accordingly, we define  $ \nu_{m}^{(d,\gamma)}(t) \triangleq \sum_{k=1}^{K} \rho_k \nu_{k,m}^{(d,\gamma)}(t) $ as the total fraction of entities with VAoI equal to  $ m $,  $ s_m^{(d,\gamma)}(t) \triangleq \sum_{i=m}^{\infty} \nu_i^{(d,\gamma)}(t) $ as the total fraction of entities with VAoI at least  $ m $, and  $ q_{m,0}^{(d,\gamma)}(t) \triangleq \sum_{k=1}^{K} \rho_k q_{k,m,0}^{(d,\gamma)}(t) $ as the total fraction transitioning from  $ m $ to  $ 0 $ at time  $ t $. Hence,  $ s_0^{(d,\gamma)}(t) = 1 $ holds for all  $ t \geq 0 $, since VAoI is non-negative. We use  $ \Lambda \triangleq \sum_{k=1}^{K} \rho_k \lambda_k $ to denote the aggregate version update rate across all physical entity classes.

 $ ^{3} $We assume entities are made aware of the threshold value  $ \gamma $ upon entering the system. In future work, we would like to study the case where each entity independently selects its threshold instead of using a uniform threshold decided by the scheduler. This problem would have more of a game-theoretic flavor, as each entity would like to selfishly optimize their own threshold.

 $ ^{4} $While we do not provide a formal proof of asymptotic independence in the large-system limit, we validate this assumption through simulations in Section VI.

The evolution of the system-level VAoI can be described by the following two differential equations 1) For all  $ m \in [1, \gamma - 1] $, the fraction of physical entities with VAoI equal to m evolves as:

 $ \begin{array}{r}{\frac{d\nu_{m}^{(d,\gamma)}(t)}{d t}=\Lambda\nu_{m-1}^{(d,\gamma)}(t)-\Lambda\nu_{m}^{(d,\gamma)}(t).}\end{array} $ 

2) For all  $ m \geq \gamma $, the fraction  $  s_{m}^{(d,\gamma)}(t)  $ evolves according to:

 $ \frac{ds_{m}^{(d,\gamma)}(t)}{dt} = \Lambda \left( s_{m-1}^{(d,\gamma)}(t) - s_{m}^{(d,\gamma)}(t) \right) $

 $ -\sum_{i=m}^{\infty} \left( s_{i}^{(d,\gamma)}(t) - s_{i+1}^{(d,\gamma)}(t) \right) q_{i,0}^{(d,\gamma)}(t). $ (3)

In differential equation (2), the left-hand side (LHS) represents the rate of change in the fraction of physical entities with VAoI equal to m at time t. This rate is determined by the inflow of entities whose VAoI increases from m - 1 to m, given by  $ \Lambda\nu_{m-1}^{(d,\gamma)}(t) $, minus the outflow of entities whose VAoI increases from m to  $ m+1 $, given by  $ \Lambda\nu_{m}^{(d,\gamma)}(t) $. Here, we use the following two facts: (i) the version update process is continuous and has at most one update at any time instance, and (ii) each update event occurs independently of the entities' current VAoI values.

For differential equation (3), the LHS denotes the rate of change in the fraction of entities with VAoI at least m at time t. This rate is determined by the inflow of entities whose VAoI increases from m - 1 to m, expressed as  $ \Lambda\nu_{m-1}^{(d,\gamma)}(t) = \Lambda\left(s_{m-1}^{(d,\gamma)}(t) - s_{m}^{(d,\gamma)}(t)\right) $, minus the outflow of entities whose VAoI decreases from  $ i \geq m $ to 0 due to being scheduled for state updates. The latter is given by  $ \sum_{i=m}^{\infty}\nu_{i}^{(d,\gamma)}(t)q_{i,0}^{(d,\gamma)}(t) = \sum_{i=m}^{\infty}\left(s_{i}^{(d,\gamma)}(t) - s_{i+1}^{(d,\gamma)}(t)\right)q_{i,0}^{(d,\gamma)}(t) $. The following lemma gives an expression for  $ q_{m,0}^{(d,\gamma)}(t) $.

Lemma 1. Under the Threshold-based VAoI-aware Power-of-d (TV-PoD) scheduling policy, the scheduling behavior can be quantified by transition rate  $ q_{m,0}^{(d,\gamma)}(t) = 0 $ for  $ m < \gamma $, and  $ q_{m,0}^{(d,\gamma)}(t) $ for  $ m \geq \gamma $ can be expressed as

 $ q_{m,0}^{(d,\gamma)}(t)=\frac{\mu}{\nu_{m}^{(d,\gamma)}(t)}[(1-s_{m+1}^{(d,\gamma)}(t))^{d}-(1-s_{m}^{(d,\gamma)}(t))^{d}]. $ 

Proof. See Appendix A.

We now proceed to derive the steady-state expressions for the average VAoI and communication overhead under the TV-PoD policy, and analyze how algorithmic parameters d and  $ \gamma $ influence these performance metrics.

Proposition 1. Under the Threshold-based VAoI-aware Power-of-d (TV-PoD) scheduling policy, given the policy parameters integer d and  $ \gamma $ and the system parameters  $ \lambda $,  $ \rho $,  $ \mu $. The distribution of the VAoI of the large-scale system in steady state is uniquely determined by the sequence of stationary tail probabilities  $ s_m^{(d,\gamma)} $ for all  $ m \in \mathbb{Z}^+ $, which can be calculated iteratively using the equations

 $ \left\{\begin{array}{l}1-(1-s_{m}^{(d,\gamma)})^{d}+s_{m}^{(d,\gamma)}\frac{\Lambda}{\mu}=s_{m-1}^{(d,\gamma)}\frac{\Lambda}{\mu},\quad m\geq\gamma.\\ s_{m}^{(d,\gamma)}=1-m\nu_{0}^{(d,\gamma)},\quad m\leq\gamma.\end{array}\right. $ 

where  $ \nu_{0}^{(d,\gamma)} $ is uniquely determined by solving

 $ 1-(\gamma\nu_{0}^{(d,\gamma)})^{d}=\frac{\Lambda}{\mu}\nu_{0}^{(d,\gamma)}. $ 

Then, the average VAoI is given by

 $ \overline{{Q}}^{(d,\gamma)}=\sum_{m=0}^{\infty}m\nu_{m}^{(d,\gamma)}=\sum_{m=1}^{\infty}s_{m}^{(d,\gamma)}. $ 

Moreover, for a fixed  $ d \in \mathbb{Z}^+ $, the average VAoI increases as  $ \gamma $ increases, i.e.,

 $ \overline{{Q}}^{(d,\gamma)}<\overline{{Q}}^{(d,\gamma+1)}\quad\forall\gamma\in\mathbb{Z}^{+}, $ 

and for a fixed $\gamma \in \mathbb{Z}^{+}$, the average VAoI decreases as the number of requested entities $d$ increases, i.e.,

 $ \overline{{Q}}^{(d+1,\gamma)}<\overline{{Q}}^{(d,\gamma)}\quad\forall d\in\mathbb{Z}^{+}. $ 

Sketch of Proof. Note that differential equations (2) and (3) characterize the system-level VAoI dynamics under the TV-PoD policy. In steady state, by setting the LHS of these equations to zero, we obtain the following two balance equations:

(i) For  $ m < \gamma: \nu_{m-1}^{(d,\gamma)}\Lambda = \nu_{m}^{(d,\gamma)}\Lambda \implies \nu_{m-1}^{(d,\gamma)} = \nu_{m}^{(d,\gamma)} $.

(ii) For  $ m \geq \gamma $:  $ 1 - (1 - s_m^{(d,\gamma)})^d + \frac{\Lambda}{\mu} s_m^{(d,\gamma)} = \frac{\Lambda}{\mu} s_{m-1}^{(d,\gamma)} $,

where (ii) utilizes the Lemma 1. Eq. (6) can be obtained by substituting  $ s_{\gamma-1}^{(d,\gamma)} $ and  $ s_{\gamma}^{(d,\gamma)} $ into (ii). The derivations of Eq. (8) and Eq. (9) follow from detailed calculus and mathematical induction using Eq. (5). Due to space constraints, we omit the intermediate steps.

Remark 1. Regarding the average VAoI, increasing  $ \gamma $ reduces the probability of an entity being scheduled, because it must have a VAoI  $ \geq \gamma $ to be selected. This leads to less frequent update packet transmissions, ultimately resulting in a higher average VAoI. Conversely, increasing d raises the probability of selecting a physical entity with a larger VAoI, which promotes more frequent version updates and leads to a reduction in the average VAoI. An interesting observation from Eq. (6) is that the LHS represents the probability that at least one physical entity responds to a report request from the scheduler. By rearranging the right-hand side (RHS), we obtain the expression  $ \frac{\Delta}{\mu\gamma}[\gamma\nu_0^{(d,\gamma)}] $, where  $ \gamma\nu_0^{(d,\gamma)} $ corresponds to the probability that a single entity does not respond to the report request, and  $ \frac{\Delta}{\mu\gamma} $ serves as a constant scaling factor. This formulation highlights that the reporting behavior of entities is entirely governed by system and algorithmic parameters.

Proposition 2. Under the Threshold-based VAoI-aware Power-of-d (TV-PoD) scheduling policy, given the policy parameters integer d and  $ \gamma $ and the system parameters  $ \lambda $,  $ \rho $,  $ \mu $. The average communication overhead is given by

 $ \overline{{C}}^{(d,\gamma)}=d s_{\gamma}^{(d,\gamma)}=d(1-\gamma\nu_{0}^{(d,\gamma)}). $ 

Moreover, for a fixed  $ d \in \mathbb{Z}^+ $, the communication overhead decreases as  $ \gamma $ increases, i.e.,

 $ \overline{{C}}^{(d,\gamma)}>\overline{{C}}^{(d,\gamma+1)}\quad\forall\gamma\in\mathbb{Z}^{+}, $ 

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_0/imgs/img_in_image_box_620_103_1126_293.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A41Z%2F-1%2F%2F5f992aa0e786a454ae85c303f97883a87c22672b6ea077353a7c6d8cffdfb187" alt="Image" width="41%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 4: Qualitative performance comparison among policies.</div> </div>


and for a fixed  $ \gamma \in \mathbb{Z}^+ $, the communication overhead increases as the number of requested entities d increases, i.e.,

 $ \overline{{C}}^{(d,\gamma)}<\overline{{C}}^{(d+1,\gamma)}\quad\forall d\in\mathbb{Z}^{+}. $ 

Sketch of Proof. We fix $\gamma$ and note that the probability of a physical entity reporting its version is $s_{\gamma}^{(d,\gamma)}$). Then the number of reporting entities per scheduling cycle follows the Binomial$(d,s_{\gamma}^{(d,\gamma)})$ distribution and thus the average number of reporting entities is equal to $ds_{\gamma}^{(d,\gamma)}$). Then, using Eq. (5), we obtain Eq. (10). The impacts of algorithmic parameters $d$ and $\gamma$ on communication overhead (i.e., Eq. (11) and Eq. (12)) follow from detailed calculus using Eq. (6). Due to space constraints, we omit the intermediate steps.

Remark 2. As  $ \gamma $ increases, fewer physical entities meet the VAoI reporting threshold, leading to a reduced number of reports and, consequently, lower communication overhead. Furthermore, according to Eq. (10), the TV-PoD policy reduces the average communication overhead compared to the VPoD policy by a factor of  $ \frac{d-\overline{C}^{(d,\gamma)}}{d} = \gamma \nu_0^{(d,\gamma)} $, which increases with respect to  $ \gamma $, following from Eq. (6). This implies that larger values of  $ \gamma $ yield greater reductions in communication overhead under the TV-PoD policy compared to VPoD.

As d increases, the scheduler can broadcast a larger number of requests, thereby improving the likelihood of capturing physical entities with VAoI at least  $ \gamma $. This more aggressive probing leads to a larger communication overhead.

Fig. 4 provides an abstract performance comparison between different scheduling policies, illustrating the outstanding performance of our proposed TV-PoD policy. In the following section, we present detailed quantitative results based on numerical simulations and DT system experiments to further validate these findings.

## VI. NUMERICAL RESULT AND SYSTEM DEPLOYMENT

In this section, we first validate the accuracy of the mean-field analysis using event-driven simulations, then evaluate the overall performance of the proposed TV-PoD scheduling policy in comparison with several baselines. All comparative experiments are conducted with  $ N = 10^4 $ physical entities over a simulation duration of  $ T = 10^7 $ time units, with the service rate parameter set to  $ \mu = 1 $. To further assess real system applicability, we implement a Digital Twin (DT) system based on CARLA, an autonomous driving research platform.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_1/imgs/img_in_chart_box_98_110_340_298.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A43Z%2F-1%2F%2F95181dd27a2d17d2beb24b1ece9f24b86c596640c9a03e32f6f907b5c4e73e27" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) Performance- $ \overline{Q}^{(d,\gamma)} $.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_1/imgs/img_in_chart_box_344_111_584_297.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A43Z%2F-1%2F%2F456682ed30b20111c55e78e8d13d9b573b8f8966cf60797b0d381d9e8df1fafd" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) Performance- $ \overline{C}^{(d,\gamma)} $</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 5: Experimental results of TV-PoD policy: lines and markers denote simulation and theoretical outcomes, respectively.</div> </div>


<div style="text-align: center;"><div style="text-align: center;">TABLE II: Heterogeneous Setup Parameters</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Heterogeneity</td><td style='text-align: center; word-wrap: break-word;'>Detailed Parameters</td></tr><tr><td rowspan="2">Setup 1</td><td style='text-align: center; word-wrap: break-word;'>$ \lambda = \{0.9, 0.6, 0.4, 0.7, 0.8, 0.25\} $</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ \rho = \{0.1, 0.2, 0.2, 0.3, 0.1, 0.1\} $</td></tr><tr><td rowspan="2">Setup 2</td><td style='text-align: center; word-wrap: break-word;'>$ \lambda = \{1.0, 1.5, 1.1, 2.0, 2.3, 3.0, 1.2, 1.8\} $</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ \rho = \{0.1, 0.2, 0.2, 0.1, 0.1, 0.1, 0.1, 0.1\} $</td></tr><tr><td rowspan="2">Setup 3</td><td style='text-align: center; word-wrap: break-word;'>$ \lambda = \{0.1, 0.2, 0.35, 0.4, 0.5, 0.7, 0.8, 0.9\} $</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ \rho = \{0.1, 0.2, 0.2, 0.1, 0.1, 0.1, 0.1, 0.1\} $</td></tr></table>

We integrate the policies mentioned above into our framework and assess their impact on overall DT system performance, such as synchronization error and vehicle collision rate.

### A. Event-Driven Simulation

In this subsection, we first validate the accuracy of our analysis using event-driven simulations. In detail, for each setup, we simulate a sequence of events, including “arrival” events where an entity’s version changes, and “service” events where the scheduler starts a new scheduling cycle. We calculate metrics by monitoring the number of entities scheduled at each cycle and tracking the evolution of VAoI over the entire simulation. The theoretical values of  $ \overline{Q}^{(d,\gamma)} $ and  $ \overline{C}^{(d,\gamma)} $ are calculated from Proposition 1 and Proposition 2, respectively.

To demonstrate the robustness of our policy, we defined three heterogeneous configurations (see Table II). Specifically, Setups 2 and 3 have more classes than Setup 1, while Setup 2 exhibits higher state dynamics due to the larger value of  $ \lambda $. Fig. 5 presents the verification results of the TV-PoD policy under these configurations. It is evident that the simulation results align closely with the theoretical calculations across various settings. This strong agreement validates the accuracy of the mean-field analysis and our assumption.

Fig. 6 demonstrates that the simulation results converge to the theoretical outcomes under different settings as the total number of physical entities N increases, and the theoretical analysis is accurate even for N = 400, demonstrating that our approach is not only asymptotically valid but also effective and deployable in practical, moderately sized systems.

Then, we compare the overall performance of different policies. Fig. 7 shows the results under exponential distribution service times. Fig. 7a and Fig. 7b show the performance under Setup 1 and  $ \gamma = 1.0 $. From Fig. 7a and Fig. 7b, we observe that our policy achieves an average VAoI comparable to that of the VPoD policy, while incurring only one-twentieth of

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_1/imgs/img_in_chart_box_624_107_865_291.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A44Z%2F-1%2F%2F5f64a46e7acbf099217d974a28baa5a3707cff6839e4e4dfb822e6c2a668881d" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) Setup 1, d = 5, and  $ \gamma = 1 $</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_1/imgs/img_in_chart_box_866_108_1127_290.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A44Z%2F-1%2F%2Ffb0c63eafb7a18f6b0ef4163ca96e868ddc28176d0b8fe7e4d18c8a2e507b126" alt="Image" width="21%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) Setup 2, d = 5, and  $ \gamma = 2 $</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 6: Convergence of experiments to theory as  $ N \to \infty $.</div> </div>


the average communication overhead at $d = 30$. Fig. 7c and Fig. 7d present the simulation results under Setup 2 and $\gamma = 2.0$. While Fig. 7d clearly shows a significant reduction in communication overhead for our policy compared to the VPoD policy, we observe a slight increase in the average VAoI from Fig. 7c. This outcome is consistent with our theoretical analysis that the reduction in $\overline{C}^{(\pi)}$ comes at the expense of $\overline{Q}^{(\pi)}$. The trends of both $\overline{Q}^{(\pi)}$ and $\overline{C}^{(\pi)}$ as the algorithmic parameter varies match with our theoretical results.

To demonstrate the generalizability of our TV-PoD policy, we also conduct simulations using a log-normal service time distribution $ ^{5} $, configured to have the same mean as the exponential distribution. The PropRand policy is omitted in this setting, as we do not have the optimal scheduling probability under the log-normal distribution. The simulation results are presented in Fig. 8. The performance trends of the various policies are consistent with those observed under exponential service times. Notably, our TV-PoD policy continues to demonstrate stable performance, achieving both low average VAoI and low average communication overhead.

### B. Evaluation of Scheduling Policies in a Digital Twin System

To evaluate the practical deployability and feasibility of the TV-PoD policy, we would like to implement it within a DT system. Due to privacy constraints and limited access to physical infrastructure, we utilize the CARLA simulator to simulate a large-scale physical environment (physical CARLA). CARLA is a high-fidelity, open-source platform for autonomous driving research, offering customizable urban landscapes, vehicle dynamics, and traffic control systems. In our experimental setup, real-time state data, such as vehicle position and speed, are extracted from the physical CARLA and synchronized with a corresponding twin world managed by a parallel CARLA instance (twin CARLA). To manage state updates, we implement a scheduler between the physical and the twin CARLA. During each scheduling cycle, the scheduler samples a subset of entities and prioritizes state updates based on a given policy, as illustrated in Fig. 10.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_111_110_351_297.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A45Z%2F-1%2F%2F32e31d172a4bf665f235710c9d3d651d82a7236a0faff4585da595c72fd692b7" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) Setup  $ 1-\overline{Q}^{(\pi)} $</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_363_111_600_298.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A45Z%2F-1%2F%2F83eebce22b0670117c42bfdd916008538d7efcb3831a0616f85feb1652ec4e59" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) Setup 1- $ \overline{C}^{(\pi)} $</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_610_108_850_298.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A45Z%2F-1%2F%2F832be50a461ec2980010b2fe50f88e8ab93d1e681587d9983329b7d6d484bbff" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c) Setup  $ 2-\overline{Q}^{(\pi)} $</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_863_109_1098_298.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A46Z%2F-1%2F%2Fc04e671ec721513708ff33eccb91599c34570afb73c107dccae78996be503c1c" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(d) Setup 2- $ \overline{C}^{(\pi)} $</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 7: Performance comparison of event-driven simulation, the service time follows an exponential distribution.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_110_375_352_564.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A46Z%2F-1%2F%2F8cc08d8e663a50dc05157d11efc677fdf3a5266ec2a25be28405b0c4d9499a52" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) Setup 1-Q $ ^{(π)} $.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_362_375_602_565.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A46Z%2F-1%2F%2Ffa0275a067ac9f0c0b8c8db5ee6a26a28e5294dfb4e24359cb2188e82d78a626" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) Setup 1-C $ ^{(π)} $.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_610_375_850_563.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A46Z%2F-1%2F%2F41ecf08eae6944c03e6a763f1dd0def2d554ea7a5942dae4b3668d6035947575" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c) Setup 2-∅(π).</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_860_375_1098_564.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A46Z%2F-1%2F%2F00e6935ea2b460864402a2ad5896678cca006df027b113bea176bbf58ed3cc65" alt="Image" width="19%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(d) Setup 2-∛(π).</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 8: Performance comparison of event-driven simulation, the service time follows a log-normal distribution.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_109_648_428_889.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A46Z%2F-1%2F%2Fed85c2a40c125b14a5e1efc88af00ad9c4d03d0c2e39f0b132ac6909b0d5332c" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) Synchronization Error.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_447_642_762_892.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A46Z%2F-1%2F%2F45f0404274a6f6f1f4336376aa8b0a3eeab69cd24d21730b41330c5c9cd7d66d" alt="Image" width="25%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) Communication Overhead.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_chart_box_772_648_1091_892.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A47Z%2F-1%2F%2Fec8d00684cb7895e8dd7ebd25a549114c496c005bff78c818b3d3888e627de0a" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c) Collision Rate.</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 9: Performance comparison under DT system, the service time follows a log-normal distribution.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa0402b4-bd35-45d5-abbe-0d68294e0d13/markdown_2/imgs/img_in_image_box_92_977_603_1162.jpg?authorization=bce-auth-v1%2FALTAKzReLNvew3ySINYJ0fuAMN%2F2026-04-03T07%3A19%3A47Z%2F-1%2F%2F00792a82d02be6409a2042c2a71e16d582dd0ccf235dfafaea46d9a97100f656" alt="Image" width="41%" /></div>


To evaluate the performance of different policies, we define

<div style="text-align: center;"><div style="text-align: center;">Fig. 10: Our DT system consists of three main components: the physical CARLA on the left (black labels indicate physical entities), the twin CARLA on the right (blue labels indicate synchronized virtual representations), and a central scheduler which collects information from the physical world and sends it to the twin world for synchronization.</div> </div>


(see [35] for detailed hardware and configuration). Building upon this DT framework, we demonstrate that the TV-PoD policy achieves superior application-level performance. Three key metrics: (i) average synchronization error, which measures the spatial lag between the physical and twin worlds and serves as a primary indicator of DT fidelity; (ii) average number of reporting vehicles per scheduling event (communication overhead), which quantifies the network resource consumption of the policy; and (iii) collision rate, which is a scenario-specific metric defined as the average number of collisions per meter per second ( $ \#/(m \cdot s) $). This captures the real-world impact of DT performance; for example, poor synchronization leads to misguided instructions (e.g., avoiding non-existent accidents), which directly result in resource wastage and low traffic efficiency.

To balance realism with computational constraints, each experiment involves 100 autonomous vehicles with randomly assigned origins and destinations. Data collection is handled independently by both the physical and twin CARLA instances. To maintain precise time alignment, the physical CARLA includes a simulation timestamp in each transmitted packet, which the twin CARLA uses to synchronize its internal

clock, ensuring a consistent global time reference. After the simulation, we process the captured data to derive metrics: (i) we compare the position logs to calculate the average synchronization error in meters across all vehicles and time steps; (ii) the scheduler tracks the number of vehicles that report their version at each scheduling event to determine the communication overhead; and (iii) collision rate is measured via integrated CARLA collision sensors that log the precise timestamp and location of incidents. Due to space limitations, we only consider the log-normal service time distribution.

Fig. 9 shows results under the log-normal service time distribution with a mean of 0.05, and a synchronization threshold of 0.02 meters. Fig. 9a and Fig. 9b compare the average synchronization error and the communication overhead, respectively. Fig. 9c presents the collision rate, which closely mirrors the trend observed in synchronization error. This is expected: better synchronization allows the twin CARLA to more accurately reflect physical world vehicle movements, reducing spatial inconsistencies like overlapping paths or delayed reactions, which are key contributors to collisions. In short, enhanced synchronization leads directly to fewer collisions. While our theoretical analysis assumes exponential service times and Poisson-distributed version updates, we demonstrate the generality and robustness of our policy under log-normal service times and non-Poisson update patterns, capturing more realistic and stable system behaviors.

## VII. Conclusion

In this paper, we studied the problem of minimizing average Version Age of Information (VAoI) and communication overhead in large-scale Digital Twin (DT) systems with heterogeneous physical entities sharing a common network resource. Motivated by the limitations of three baseline policies (Proportional Randomized, Round-Robin, and Maximum VAoI), we proposed the Threshold-based VAoI-aware Power-of-d (TV-PoD) scheduling policy to efficiently allocate communication resources and achieve a low average VAoI. Leveraging mean-field analysis and a novel system-level VAoI analytical framework, we derived the steady-state VAoI distribution without the coupling complexities of traditional per-class analysis. We then theoretically captured how the system parameters affect the system performance. Numerical simulations and experiments on a custom DT platform validate both the theoretical accuracy and practical effectiveness of our proposed policy.

## APPENDIX A PROOF OF LEMMA 1

From the definition of TV-PoD, we know that  $ q_{m,0}^{(d,\gamma)}(t) = 0 $ for  $ m < \gamma $, because the entity with VAoI  $ m < \gamma $ never reports their version. Then, to capture the transition rate  $ q_{m,0}^{(d,\gamma)}(t) $ for  $ m \geq \gamma $, we set during a small time interval  $ [t, t + \delta] $ for sufficiently small  $ \delta > 0 $, the following equation holds:

 $ q_{m,0}^{(d,\gamma)}(t)\delta{=}N\mu\delta{\cdot}\mathrm{P r}\{\mathrm{E n t i t y~w i t h~V A o I~}m\mathrm{~i s~s c h e d u l e d}\}.~(13) $ 

Here,  $  q_{m,0}^{(d,\gamma)}(t) \delta  $ represents the probability that entity from VAoI m to 0.  $  N \mu \delta  $ represents the probability that the scheduler provides the service. This equality is due to a standard approximation in CTMC and stochastic queueing models [36]. Pr{Entity with VAoI m is scheduled} also can be expressed as the conditional probability Pr{ $ B \mid C $ } \times Pr{ $ C $ }.

• Event B: Entity with VAoI m is selected.

• Event C: m is the largest VAoI among d selected entities.

The expected number of entities with VAoI m in the system is  $ \sum_{k=1}^{K} N \rho_k \nu_{k,m}^{(d,\gamma)}(t) $ because  $ \nu_{k,m}^{(d,\gamma)}(t) $ can be interpreted as the fraction of entities with VAoI m belonging to class k. Then  $ \Pr\{\mathcal{B} \mid \mathcal{C}\} $ can be expressed as:

 $ \begin{array}{r}{\operatorname*{P r}\{\mathcal{B}\mid\mathcal{C}\}=\frac{1}{\sum_{k=1}^{K}N\rho_{k}\nu_{k,m}^{(d,\gamma)}(t)}=\frac{1}{N\nu_{m}^{(d,\gamma)}(t)}.}\end{array} $ 

For Pr{C}, we assume the selected $d$ physical entities to have the VAoI in descending stochastic order as $Q_{(1)} \geq_{st} Q_{(2)} \geq_{st} \cdots \geq_{st} Q_{(d)}$, where $Q_{(i)}$ means the $i^{th}$ largest VAoI value and $Q_{(i)} \geq_{st} Q_{(j)}$ means $\Pr\{Q_{(i)} \geq m\} \geq \Pr\{Q_{(j)} \geq m\}$, $\forall m$, so we have $\Pr\{C\} = \Pr\{Q_{(1)} = m\}$ and the following equation:

 $ \Pr\{\mathcal{C}\}=\Pr\{Q_{(1)}\leq m\}-\Pr\{Q_{(1)}\leq m-1\}. $ 

We first calculate  $ \Pr\{Q_{(1)} \leq m\} $ by

 $ \begin{align*}\Pr\{Q_{(1)}\leq m\}&=\Pr\{\max\{Q_{(1)},Q_{(2)},\cdots Q_{(d)}\}\leq m\}\\&=\Pr\{Q_{(1)}\leq m,\cdots Q_{(d)}\leq m\}\\&=\prod_{i=1}^{d}\Pr\{Q_{(i)}\leq m\}.\end{align*} $ 

This is due to the mean-field assumption among selected entities (e.g., independence among  $ Q_{(i)} $). The key point is that we do not know how many physical entities come from which class  $ k $, so for now, we assume  $ \mathbf{X} = \{x_1, x_2, \cdots, x_K\} $ is a possible combination for the selected  $ d $ physical entities, where  $ x_k $ is the number of selected physical entities with parameter  $ \lambda_k $ (from the class  $ k $), so we have the constraint  $ \sum_{k=1}^{K} x_k = d $, and we let  $ \mathcal{X} $ defines the all possible permutation of the selected  $ d $ physical entities. Then for a specified  $ \mathbf{X} \in \mathcal{X} $, we have its probability as

 $ \Pr\{X\}=\frac{d!}{x_{1}!x_{2}!\cdots x_{K}!}\prod_{k=1}^{K}\rho_{k}^{x_{k}}. $ 

Then we can express Eq. (16) as

 $ \begin{aligned}&\Pr\{Q_{(1)}\leq m\}=\sum_{\boldsymbol{X}\in\mathcal{X}}\Pr\{Q_{(1)}\leq m,\boldsymbol{X}\}\\&\quad=\sum_{\boldsymbol{X}\in\mathcal{X}}\left(\frac{d!}{x_{1}!x_{2}!\cdots x_{K}!}\prod_{k=1}^{K}\rho_{k}^{x_{k}}[1-s_{k,m+1}^{(d,\gamma)}(t)]^{x_{k}}\right)\\&\quad=\left(\sum_{k=1}^{K}\rho_{k}[1-s_{k,m+1}^{(d,\gamma)}(t)]\right)^{d}\\&\quad=\left(1-s_{m+1}^{(d,\gamma)}(t)\right)^{d}.\\ \end{aligned} $ 

where the second last equality sign is due to the multinomial theorem, so we can express event C as

 $ \begin{align*}\Pr\{\mathcal{C}\}&=\Pr\{Q_{(1)}\leq m\}-\Pr\{Q_{(1)}\leq m-1\}\\&=\left(1-s_{m+1}^{(d,\gamma)}(t)\right)^{d}-\left(1-s_{m}^{(d,\gamma)}(t)\right)^{d}.\end{align*} $ 

Then, by combining Eq. (13), Eq. (14), and Eq. (19), we can get Lemma 1.

## REFERENCES

[1] "CARLA-Twin: A Large-Scale Digital Twin Platform for Advanced Networking Research," https://github.com/Ziefen-Chou/CARLA-TWIN.git, 2025, GitHub repository.

[2] N. Agarwal, A. Ali, M. Bala, Y. Balaji, E. Barker, T. Cai, P. Chattopadhyay, Y. Chen, Y. Cui, Y. Ding et al., “COSMOS World Foundation Model platform for physical AI,” arXiv preprint arXiv:2501.03575, 2025.

[3] S. Kaul, R. Yates, and M. Gruteser, "Real-time status: How often should one update?" in 2012 Proceedings IEEE INFOCOM. IEEE, 2012, pp. 2731–2735.

[4] B. Li, R. Li, and A. Eryilmaz, “Throughput-optimal scheduling design with regular service guarantees in wireless networks,” IEEE/ACM Transactions on Networking, vol. 23, no. 5, pp. 1542–1552, 2014.

[5] I. Kadota, A. Sinha, E. Uysal-Biyikoglu, R. Singh, and E. Modiano, "Scheduling policies for minimizing Age of Information in broadcast wireless networks," IEEE/ACM Transactions on Networking, vol. 26, no. 6, pp. 2637–2650, 2018.

[6] Y. Sun, I. Kadota, R. Talak, and E. Modiano, Age of Information: A new metric for information freshness. Springer Nature, 2022.

[7] M. Bramson, Y. Lu, and B. Prabhakar, “Randomized load balancing with general service time distributions,” ACM SIGMETRICS performance evaluation review, vol. 38, no. 1, pp. 275–286, 2010.

[8] M. Mitzenmacher, “The Power of Two choices in randomized load balancing,” IEEE transactions on parallel and distributed systems, vol. 12, no. 10, pp. 1094–1104, 2002.

[9] R. Sitaraman, “The Power of Two random choices: A survey of techniques and results,” 2001.

[10] A. Dosovitskiy, G. Ros, F. Codevilla, A. Lopez, and V. Koltun, "CARLA: An open urban driving simulator," in Conference on robot learning. PMLR, 2017, pp. 1–16.

[11] R. V. Ramakanth, V. Tripathi, and E. Modiano, “Monitoring correlated sources: AoI-based scheduling is nearly optimal,” IEEE Transactions on Mobile Computing, 2024.

[12] Y. Shu, Z. Wang, H. Liao, Z. Zhou, N. Nasser, and M. Imran, “Age-of-Information-aware Digital Twin assisted resource management for distributed energy scheduling,” in GLOBECOM 2022-2022 IEEE Global Communications Conference. IEEE, 2022, pp. 5705–5710.

[13] J. Li, J. Wang, Q. Chen, Y. Li, and A. Y. Zomaya, "Digital Twin-enabled service satisfaction enhancement in edge computing," in IEEE INFO-COM 2023-IEEE Conference on Computer Communications. IEEE, 2023, pp. 1–10.

[14] H. Liao, Z. Zhou, Z. Jia, Y. Shu, M. Tariq, J. Rodriguez, and V. Frascolla, “Ultra-low AoI Digital Twin-assisted resource allocation for multi-mode power IoT in distribution grid energy management,” IEEE Journal on Selected Areas in Communications, vol. 41, no. 10, pp. 3122–3132, 2023.

[15] J. Li, S. Guo, W. Liang, J. Wang, Q. Chen, Z. Hong, Z. Xu, W. Xu, and B. Xiao, "AoI-aware service provisioning in Edge Computing for Digital Twin network slicing requests," IEEE Transactions on Mobile Computing, 2024.

[16] B. Li, A. Eryilmaz, and R. Srikant, “Emulating round-robin in wireless networks,” in Proceedings of the 18th ACM International Symposium on Mobile Ad Hoc Networking and Computing, 2017, pp. 1–10.

[17] N. Lu, B. Ji, and B. Li, “Age-based scheduling: Improving data freshness for wireless real-time traffic,” in Proceedings of the eighteenth ACM international symposium on mobile ad hoc networking and computing, 2018, pp. 191–200.

[18] B. Li, A. Eryilmaz, and R. Srikant, “Emulating round-robin for serving dynamic flows over wireless fading channels,” in Proceedings of the Twenty-First International Symposium on Theory, Algorithmic Foundations, and Protocol Design for Mobile Networks and Mobile Computing, 2020, pp. 231–240.

[19] N. Akar and S. Ulukus, "Query-based sampling of heterogeneous CTMCs: Modeling and optimization with binary freshness," IEEE Transactions on Communications, 2024.

[20] P. Mitra and S. Ulukus, “Age-aware Gossiping in Network Topologies,” IEEE Transactions on Communications, 2024.

[21] R. D. Yates, “The Age of Gossip in Networks,” in 2021 IEEE International Symposium on Information Theory (ISIT). IEEE, 2021, pp. 2984–2989.

[22] P. Kaswan, P. Mitra, A. Srivastava, and S. Ulukus, “Age of Information in Gossip Networks: A friendly introduction and literature survey,” arXiv preprint arXiv:2312.16163, 2023.

[23] M. Bastopcu and S. Ulukus, “Who should Google Scholar update more often?” in IEEE INFOCOM 2020-IEEE Conference on Computer Communications Workshops (INFOCOM WKSHPS). IEEE, 2020, pp. 696–701.

[24] P. Mitra and S. Ulukus, "Timely opportunistic Gossiping in dense networks," in IEEE INFOCOM 2023-IEEE Conference on Computer Communications Workshops (INFOCOM WKSHPS). IEEE, 2023, pp. 1–6.

[25] B. Buyukates, M. Bastopcu, and S. Ulukus, “Version Age of Information in clustered Gossip Networks,” IEEE Journal on Selected Areas in Information Theory, vol. 3, no. 1, pp. 85–97, 2022.

[26] B. Li, A. Ramamoorthy, and R. Srikant, “Mean-field Analysis of coding versus replication in large data storage systems,” ACM Transactions on Modeling and Performance Evaluation of Computing Systems (TOM-PECS), vol. 3, no. 1, pp. 1–28, 2018.

[27] N. D. Vvedenskaya, R. L. Dobrushin, and F. I. Karpelevich, “Queueing system with selection of the shortest of two queues: An asymptotic approach,” Problemy Peredachi Informatsii, vol. 32, no. 1, pp. 20–34, 1996.

[28] C. Graham, “Chaoticity on path space for a Queueing Network with selection of the shortest queue among several,” Journal of Applied Probability, vol. 37, no. 1, pp. 198–211, 2000.

[29] M. Bramson, Y. Lu, and B. Prabhakar, “Asymptotic independence of queues under randomized load balancing,” Queueing Systems, vol. 71, pp. 247–292, 2012.

[30] B. Li, A. Ramamoorthy, and R. Srikant, “Mean-field-analysis of coding versus replication in cloud storage systems,” in IEEE INFOCOM 2016-The 35th Annual IEEE International Conference on Computer Communications. IEEE, 2016, pp. 1–9.

[31] A. Mukhopadhyay and R. R. Mazumdar, "Analysis of Randomized Joint-the-Shortest-Queue (JSQ) schemes in large heterogeneous processor-sharing systems," IEEE Transactions on Control of Network Systems, vol. 3, no. 2, pp. 116–126, 2015.

[32] M. Alasmar, R. Clegg, N. Zakhleniuk, and G. Parisis, “Internet traffic volumes are not Gaussian—They are log-normal: An 18-year longitudinal study with implications for modelling and prediction,” IEEE/ACM Transactions on Networking, vol. 29, no. 3, pp. 1266–1279, 2021.

[33] G. Zhou and M. Maas, "Learning on distributed traces for data center storage systems," Proceedings of Machine Learning and Systems, vol. 3, pp. 350–364, 2021.

[34] S. Gualandi and G. Toscani, "Call center service times are lognormal: a Fokker–Planck description," Mathematical Models and Methods in Applied Sciences, vol. 28, no. 08, pp. 1513–1527, 2018.

[35] Z. Zhou, C.-C. Lai, B. Han, C.-H. Hsu, S. Chen, and B. Li, "Carla-twin: A large-scale digital twin platform for advanced networking research," in IEEE INFOCOM 2025-IEEE Conference on Computer Communications Workshops (INFOCOM WKSHPS). IEEE, 2025, pp. 1–6.

[36] J. R. Norris, Markov Chains, ser. Cambridge Series in Statistical and Probabilistic Mathematics. Cambridge University Press, 1997.

