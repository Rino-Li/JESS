# Aol Minimization Data Collection Scheduling for Battery-Free Wireless Sensor Networks

Tongxin Zhu $ ^{ID} $, Jianzhong Li $ ^{ID} $, Hong Gao $ ^{ID} $, Yingshu Li $ ^{ID} $, Member, IEEE, and Zhipeng Cai $ ^{ID} $, Member, IEEE

Abstract—Age of Information (AoI) is a new metric for measuring the freshness of sensory data in wireless sensor networks. The Battery-Free Wireless Sensor Network (BF-WSN) is proposed to break through the lifetime limitation of battery-powered wireless sensor networks. However, the emerging BF-WSN also brings challenges to the minimization of AoI, on account of its energy characteristics. In this paper, we investigate the AoI minimization data collection scheduling problem for BF-WSNs. The off-the-shelf works for the AoI minimization data collection scheduling problem either focus on simple networks with no more than three nodes or assume that battery-free sensor nodes have specific energy harvesting process, such as Bernoulli process and Poisson process. Different from these works, we first consider the AoI minimization data collection scheduling for one-hop BF-WSNs with multiple battery-free sensor nodes transmitting their sensory data to the sink node, where the energy harvesting processes of battery-free sensor nodes are non-specific. We propose the optimal offline algorithm and the online algorithm for the problem, respectively. The optimality of the offline algorithm and the competitive ratio of the online algorithm are theoretical proved and analyzed. Numerical results are provided to verify the performances of the proposed algorithms.

Index Terms—Age of information, battery-free wireless sensor networks, data collection scheduling

## 1 INTRODUCTION

AGE of Information (AoI) is a new metric for measuring the freshness of sensory data in wireless sensor networks. AoI was first proposed in [1], [2] and has been receiving increasing attention since AoI characterizes the freshness of sensory data from the destination's perspective and is defined as the time that elapsed since the last received sensory data was generated. Different from traditional packet-centric metrics, such as delay and throughput, AoI is a destination-centric metric. An increasing number of applications in wireless sensor networks require time-sensitive sensory data to improve the quality of service. What's more, stale sensory data is of little value to these applications. Therefore, plenty of works have been devoted to investigating the AoI minimization data collection scheduling problem in wireless sensor networks.

Energy supply is the major limitation in wireless sensor networks and restricts its wide applications to a certain extent. The energy supply in wireless sensor networks mainly relies on batteries equipped in sensors, which have limited battery capacity. Replacing batteries is necessary for network sustainability. However, it is difficult or even infeasible to replace batteries in many applications. To break through this limitation, the Battery-Free Wireless Sensor Network (BF-WSN) emerges in recent years. BF-WSNs are composed of battery-free sensor nodes, which can harvest energy from the sustainable power sources in their ambient environments instead of batteries, such as solar power [3], [4], wind power [5], and Radio Frequency (RF) signal power [6], [7], etc. To store the harvested energy, battery-free sensor nodes are equipped with capacitors which can be recharged infinitely.

Despite the sustainable energy supply from power sources in the ambient environments, the energy supply in BF-WSNs is uncontrollable and insufficient for continuous working. Therefore, the energy constraint is a major concern for the AoI minimization data collection scheduling problem in BF-WSNs. A few recent works start to investigate the AoI minimization data collection scheduling problem under an energy harvesting setting [8], [9], [10], [11], [12], [13], [14], [15], [16], [17]. Most of the works only consider the simple scenario, where the network only consists of one battery-free sensor node transmitting its sensory data to one sink node. However, the methods proposed by these works are inapplicable to networks with multiple battery-free sensor nodes transmitting their sensory data to one sink node since the inevitable interference among transmissions is not considered in these methods. Besides, some existing works are proposed based on the assumption that the energy harvesting process of a battery-free sensor node follows a Bernoulli process [8], [9] or a Poisson process [10], [11], [12], [13].

However, the scheduling algorithms proposed by these works may be infeasible for BF-WSNs with other energy harvesting processes.

In this paper, we solve the above problems and investigate the AoI minimization data collection scheduling problem in one-hop BF-WSNs. Transmission interference among multiple battery-free sensor nodes is considered in the data collection scheduling. We propose data collection scheduling algorithms for BF-WSNs with non-specific energy harvesting processes. The main contributions of this paper are as follows.

1) The problem of AoI Minimization Scheduling (AMS) to generate data collection schedules with minimum weighted sum of average peak ages for one-hop BF-WSNs, is formally defined.

2) An optimal offline algorithm is proposed for the offline version of the AMS problem, provided that the sink node has the global knowledge of the future energy profiles of all battery-free sensor nodes. The optimality of the offline algorithm is proved.

3) An online algorithm is proposed for the online version of the AMS problem, provided that the network has no knowledge of the future energy profiles of battery-free sensor nodes. The competitive ratio of the online algorithm is theoretically analyzed.

4) Numerical results are provided to evaluate the performances of the proposed algorithms.

The organization of this paper is as follows. In Section 2, we discuss the related works. Section 3 provides the formal definition of the AoI Minimization Scheduling (AMS) problem. The optimal offline algorithm and the online algorithm are proposed and analyzed in Section 4 and 5, respectively. In Section 6, numerical results are presented to verify the performances of the proposed algorithms. Finally, Section 7 concludes the paper.

## 2 RELATED WORKS

Age of Information (AoI) was first proposed in [1], [2], and has been receiving increasing attention since [18], [19], [20]. Plenty of works have been proposed to optimize AoI for data collection scheduling in wireless sensor networks [8], [9], [10], [11], [12], [14], [15], [16], [17], [21], [22], [23], [24], [25], [26], including battery-powered wireless sensor networks and battery-free wireless sensor networks.

### 2.1 Battery-Powered Wireless Sensor Networks

The works in [21], [22], [23], [24], [25], [26] investigated the AoI optimization data collection scheduling problem in battery-powered wireless sensor networks. The work in [21] investigated to minimize the average age penalty of the status update packets transmitted by a single source node. It formulated the average age penalty minimization problem as a constrained semi-Markov decision process with an uncountable state space and proposed algorithms for the problem to find the optimal status update policy. The works in [22] and [23] investigated to optimize AoI in single-hop wireless sensor networks, where a number of sources transmitting their packets to one destination. The work in [22] considered the unreliable wireless channel, and proposed algorithms to minimize the expected weighted sum AoI of the network while satisfying both interference and throughput constraints. The work in [23] considered two optimization objectives, i.e., minimizing the total average peak age and the total average age of the sources. The work in [24] considered the scheduling for a mobile agent collecting data from multiple sources. It designed the trajectory for the mobile agent to minimize peak AoI and average AoI of the network. The work in [25] studied the minimum age transmission scheduling problem for multiple sender-receiver pairs. The authors proposed a randomized 2.733-approximation algorithm and a dynamic-programming-based exact algorithm to minimize the total age of all receivers at all time indices. The work in [26] investigated to minimize the peak age and average age in wireless sensor networks with multiple source-destination links. The authors considered two types of sources, i.e., active sources and buffered sources, and proposed scheduling policies for them. However, these works are not applicable to battery-free wireless sensor networks any more, on account of the energy characteristics of battery-free sensor nodes.

### 2.2 Battery-Free Wireless Sensor Networks

A few recent works have been proposed to investigate the AoI minimization data collection scheduling problem under an energy harvesting setting [8], [9], [10], [11], [12], [14], [15], [16], [17]. These works considered the AoI minimization data collection scheduling problem in simple networks, which consists no more than three nodes. Most of the works assume that battery-free sensor nodes have specific energy harvesting process, such as the Bernoulli process and the Poisson process. Therefore, these works can be divided into two categories according to the energy harvesting process applied in these works.

The first category of works considered the BF-WSNs with battery-free sensor nodes having specific energy harvesting process. The work in [8] considered the transmission between one battery-free sensor node and one sink node and assumed that the energy harvesting process of the battery-free sensor node followed a Bernoulli process. The authors studied the AoI minimization scheduling problem for networks with an erasure channel. The work in [9] considered a more complex network with two source nodes and one common destination, where one source node is battery-free and the other one is battery-powered. The energy harvesting process of the battery-free sensor node is also assumed to follow the Bernoulli process. The authors investigated to minimize the delay and AoI in a multiple access channel. The following works considered the transmission between one battery-free sensor node and one sink node and assumed that the energy harvesting process of the battery-free sensor node followed a Poisson process. The authors in [17] considered the optimal online policies to minimize the long-term average AoI under three scenarios, i.e., the battery size of the source node is infinite, finite, and one unit only, respectively. The work in [10] studied to minimize the long term average AoI at the destination. It proved that the optimal policy was a renewal policy. The works in [11], [12] investigated to minimize the long-term average AoI for networks with noisy channel. An average-cost reinforcement learning algorithm was proposed in [14] to

minimize the expected average AoI. Although assuming the specific energy harvesting process of battery-free sensor nodes can help to get better theoretical results. The assumption of battery-free sensor nodes with specific energy harvesting process may be invalid in most cases.

The second category of works considered the BF-WSNs with battery-free sensor nodes having non-specific energy harvesting process. The work in [15] first proposed an offline policy to minimize both the average AoI and the peak AoI for a simple network with one pair of transmitter-receiver. Then, it proposed a threshold policy to minimize the average AoI for the online problem, which achieved performance close to the offline policy. The work in [16] also considered the transmission between one battery-free sensor node and one sink node. The authors studied to minimize the average AoI for networks where the transmission delay was the function of the energy consumption for transmission. They formulated the problem under different scenarios and characterized the corresponding optimal solutions.

However, the networks in practice are more complex. In networks with multiple battery-free sensor nodes transmitting their sensory data to one sink node, the interference among these transmissions are inevitable. Since the above works did not consider interference among the simultaneous transmissions of multiple sensor nodes, they are not applicable for complex networks any more. Therefore, in this paper, we investigate the AoI minimization data collection scheduling problem in BF-WSNs with multiple battery-free sensor nodes having non-specific energy harvesting processes.

## 3 PROBLEM DEFINITION

### 3.1 System Model

In this paper, we consider a one-hop Battery-Free Wireless Sensor Network (BF-WSN) with one sink node,  $ v_0 $, collecting time-sensitive sensory data from  $ n $ battery-free sensor nodes,  $ V = \{v_1, v_2, \ldots, v_n\} $. We adopt a discrete-time system in this paper, where time is slotted into equal time slots and the length of each time slot is the time consumption for a battery-free sensor node generating and transmitting one sensory data packet to the sink node. We consider the scheduling for the network in  $ T $ time slots and index the time slots by  $ 1, 2, \ldots, T $. Without loss of generality, we assume that  $ T = mn + 1 $, where  $ m \in \mathbb{N} $ and  $ m > n $ in general. In each time slot, the sink node can only receive one data packet from a single battery-free sensor node for transmission interference. We use an indicator  $ s_i(t) = (i = 1, 2, \ldots, n) $ to denote the wireless channel assignment in time slot  $ t $. When  $ s_i(t) = 1 $, the wireless channel is assigned to battery-free sensor node  $ v_i $ in time slot  $ t $ for transmitting its sensory data packet to the sink node, and  $ s_i(t) = 0 $ otherwise. Due to the transmission interference, the indicators in time slot  $ t $ satisfy that

 $$ \sum_{i=1}^{n}s_{i}(t)\leq1,\quad\forall t\in\{1,2,\ldots,T\}. $$ 

Besides, we assume that the wireless channel in the BF-WSN is reliable [13], [17], [25], thus each sensory data packet transmitted by a battery-free sensor node  $ v_i $ in time slot  $ t $ can be successfully received by the sink node if  $ s_i(t) = 1 $ and  $ \sum_{j=1}^n s_j(t) \leq 1 $. In the future works, we will consider a more realistic wireless channel setting, i.e., erasure wireless channel [8], [15], [18], [22], where each transmission in the wireless channel may fail with a certain probability.

### 3.2 Energy Model

Battery-free sensor nodes harvest energy from power sources in their ambient environment, such as solar power, wind power, and RF signal power, etc. The amount of energy harvested by an individual battery-free sensor node varies with time. Besides, the amount of energy harvested by different battery-free sensor nodes in the same time slot may be different. We use  $ E_i^{H}(t) $ to denote the energy harvested by battery-free sensor node  $ v_i $ in time slot  $ t $. Without loss of generality, we assume that  $ E_i^{H}(0) = 0 $. Plenty of works have been devoted to constructing energy prediction models for battery-free sensor nodes harvesting energy from different power sources [27], [28], [29], [30], [31], [32], [33], [34], [35]. However, the accuracy of these energy prediction models cannot be guaranteed. In general,  $ E_i^{H}(t) $ cannot be estimated precisely before time slot  $ t $.

We use  $ E_i^C(t) $ to denote the amount of energy consumed by battery-free sensor node  $ v_i $ in time slot  $ t $. We say that a battery-free sensor node  $ v_i $ is in active state in time slot  $ t $ if  $ v_i $ generates a sensory data packet and transmits it to the sink node in time slot  $ t $. Otherwise, we say that  $ v_i $ is in idle state in time slot  $ t $. All battery-free sensor nodes have the uniform energy consumption for generating and transmitting a sensory data packet, denoted by  $ e_s $. We assume that the energy consumption of a battery-free sensor node in idle state is negligible. Therefore, the energy consumption of  $ v_i \in V $ in time slot  $ t $ is,

 $$ E_{i}^{C}(t)=\left\{\begin{array}{ll}e_{s},&if v_{i}is in active state,\\0,&otherwise.\end{array}\right. $$ 

Then, we use  $ E_{i}(t) $ to denote the energy stored in  $ v_{i} $ at the beginning of time slot t, where

 $$ E_{i}(t)=E_{i}(t-1)+E_{i}^{H}(t-1)-E_{i}^{C}(t-1). $$ 

We use an indicator  $ f_i(t) $ to denote whether  $ v_i \in V $ has enough energy for generating and transmitting a sensory data packet at the beginning of time slot  $ t $, i.e.,

 $$ f_{i}(t)=\begin{cases}1,&if E_{i}(t)\geq e_{s},\\0,&otherwise.\end{cases} $$ 

### 3.3 Problem Statement

Age of Information (AoI) is a destination-centric measurement for the freshness of information that received by the sink node. We use  $ a_{i}(t) $ to denote the AoI with respect to battery-free sensor node  $ v_{i} $ in time slot t, which is the time that elapsed since the generation of the sensory data packet that was most recently transmitted from  $ v_{i} $ to the sink node, i.e.,

 $$ a_{i}(t)=t-u_{i}(t), $$ 

where  $ u_{i}(t) $ is the generation time of the freshest sensory data packet received by the sink node from battery-free sensor node  $ v_{i} $. We consider the generate-at-will model similar

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//18decf6a-e26a-408f-8c30-b325e2e6822c/markdown_3/imgs/img_in_chart_box_107_86_496_284.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A34Z%2F-1%2F%2F4708d6a240b66873ac6d1a70e66dbb4e5263cedde80801b36d94821fc4fa34f3" alt="Image" width="34%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 1. The Aol for a battery-free sensor node.</div> </div>


to [11], [21]. That is, each battery-free sensor node can generate its sensory data packet at any time by its own will and transmit the generated sensory data packet to the sink node instantly. As Fig. 1 shows, the AoI  $ a_{i}(t) $ drops to 1 if a new sensory data packet is transmitted from  $ v_{i} $ to the sink node in time slot  $ (t-1) $, and increases linearly in time otherwise. That is,

 $$ a_{i}(t+1)=\begin{cases}1,&if s_{i}(t)f_{i}(t)=1,\\a_{i}(t)+1,&otherwise.\end{cases} $$ 

For simplicity, and without loss of generality, we assume that  $ a_i(0) = 0 $ for each battery-free sensor node  $ v_i \in V $.

In this paper, we consider the weighted sum of average peak ages as the age metric, which is a common age metric in wireless sensor networks [24], [26], [36]. Different from the delay metric and the throughput metric, the age metric has higher demands. Specifically, the minimum delay problem only cares for the delay of data packets transmitted from the source to the destination and the minimum throughput problem only cares for the times of successful transmissions from the source to the destination. But the minimum AoI problem also cares for how regularly the successful transmissions with low delay happen. To achieve a good age performance for data collection in wireless sensor networks, it requires to collect data with low delay regularly [18].

From Fig. 1, we can see that the peak age with respect to battery-free sensor node  $ v_i $ is achieved just before a new sensory data packet is successfully received by the sink node from  $ v_i $. Besides, the last peak age with respect to battery-free sensor node  $ v_i $ in  $ T $ time slots is achieved in the last time slot  $ T $. A battery-free sensor node  $ v_i $ can generate a sensory data packet and transmit it to the sink node in time slot  $ t $ only when the wireless channel is assigned to  $ v_i $ in time slot  $ t $ and the energy stored in  $ v_i $ at the beginning of time slot  $ t $ is no less than  $ e_s $, i.e.,  $ s_i(t)f_i(t) = 1 $. Otherwise, battery-free sensor node  $ v_i $ keeps idle in time slot  $ t $.

Therefore, the average peak age with respect to  $ v_{i} $ in T time slots is defined as,

 $$ \overline{{\Delta_{i}^{P}}}=\frac{\sum_{t=1}^{T}s_{i}(t)f_{i}(t)a_{i}(t)}{\sum_{t=1}^{T}s_{i}(t)f_{i}(t)}. $$ 

For simplicity of exposition, we set  $ s_i(T)f_i(T) = 1, \forall v_i \in V $. Therefore, the weighted sum of average peak ages in the BF-WSN is defined as,

 $$ \overline{{\Delta^{P}}}=\sum_{i=1}^{n}w_{i}\overline{{\Delta_{i}^{P}}}, $$ 

where  $ w_i > 0 $ is the weight of battery-free sensor node  $ v_i $ and  $ \sum_{i=1}^n w_i = 1 $. The weights of battery-free sensor nodes represent their different demands for the information of freshness.

A data collection scheduling policy for the one-hop BF-WSN in T time slots can be denoted as a sequence  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $, where  $ \pi(t) \in \{0, 1, \ldots, n\} $.  $ \pi(t) = 0 $ means that no battery-free sensor node transmits its sensory data packet to the sink node in time slot  $ t $, otherwise, battery-free sensor node  $ v_{\pi(t)} $ generates a sensory data packet and transmits it to the sink node in time slot  $ t $. In this paper, we study the data collection scheduling problem in one-hop BF-WSNs to minimize the weighted sum of average peak ages, called AoI Minimization Scheduling (AMS) problem. The AMS problem can be formulated as follows.

Input:

1)  $ V = \{v_1, v_2, \ldots, v_n\} $, the set of battery-free sensor nodes in a one-hop BF-WSN,

2) T, the number of time slots, where  $ T = mn + 1 $ and m > n in general,

3)  $ E_{i}(1) $ ( $ i = 1, \ldots, n $), the initial energy stored in battery-free sensor node  $ v_{i} $,

 $ E_{i}^{H}(t) $ ( $ i = 1, \ldots, n $ and  $ t = 1, \ldots, T $), the amount of energy harvested by  $ v_{i} $ in time slot t,

5)  $ e_{s} $, the amount of energy consumed by each battery-free sensor node to generate and transmit one sensory data packet.

Output:  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $, where  $ \pi(t) \in \{0, 1, \ldots, n\} $, the data collection schedule for battery-free sensor nodes of the one-hop BF-WSN in  $ T $ time slots to minimize the weighted sum of average peak ages,  $ \Delta^P $.

## 4 THE OFFLINE ALGORITHM

In this section, we first consider the offline version of the AoI Minimization Scheduling (OFF-AMS) problem, provided that the sink node has the global knowledge of the energy profiles of all battery-free sensor nodes in the following T time slots. A large number of works have been devoted to building energy prediction models for battery-free sensor nodes harvesting energy from solar power [27], [28], [29], wind power [30], [31], and RF signal power [32], [33], [34], [35]. When the accuracy of these energy prediction models is guaranteed, it is possible for the sink node to get the global knowledge of the energy profiles of all battery-free sensor nodes in the following T time slots. We devise an optimal offline algorithm, called the Large Age Revenue First (LARF) algorithm, for the OFF-AMS problem.

### 4.1 The LARF Algorithm

Before the description of the offline algorithm, we first introduce the following definitions.

Definition 1 (Maximum number of transmissions). The maximum number of transmissions for a battery-free sensor node  $ v_i $ is defined as  $ H_i = \lfloor \frac{E_i(1) + \sum_{t=1}^{T-1} E_i^H(t)}{e_s} \rfloor $. That is, battery-free sensor node  $ v_i $ can transmit at most  $ H_i $ data packets to the sink node in the following T time slots for energy constraint.

Definition 2 (Energy profile). The energy profile for a battery-free sensor node  $ v_i $ in the following T time slots is defined as a sequence of  $ H_i $ time slots,  $ \mathcal{P}_i = \{\tau_i(1), \tau_i(2), \ldots, \tau_i(H_i)\} $, where  $ \tau_i(j) \quad (j = 1, \ldots, H_i) $ is the earliest time slot that  $ v_i $ can

transmit its jth data packet for energy constraint. And  $ \tau_{i}(j) $ is defined as

 $$ \tau_{i}(j)=\min\{\tau+1|E_{i}(1)+\sum_{t=0}^{\tau}E_{i}^{H}(t)\geq je_{s},0\leq\tau<T\}. $$ 

Definition 3 (Number of successful transmissions). The number of successful transmissions for a battery-free sensor node  $ v_i $ in schedule  $ \pi = \{\pi(1), \ldots, \pi(T)\} $ is defined as  $ C_i = \sum_{t=1}^{T-1} s_i(t) f_i(t) = \sum_{t=1}^{T-1} \mathbb{1}_{\pi(t)=i} $, where the indicator  $ \mathbb{1}_{\pi(t)=i} $ equals to 1 if  $ \pi(t) = i $ holds, and 0 otherwise. By definition,  $ C_i \leq H_i $. Besides,  $ \sum_{t=1}^{T} s_i(t) f_i(t) = C_i + 1 $, since  $ s_i(T) f_i(T) = 1 $.

According to the property of the peak age, we have the following lemma.

Lemma 1. For any schedule  $ \pi = \{\pi(1), \ldots, \pi(T)\} $, the sum of peak ages for battery-free sensor node  $ v_i $ in T time slots is T, i.e.,  $ \sum_{t=1}^{T} s_i(t) f_i(t) a_i(t) = T $, where  $ i = 1, \ldots, n $.

Proof. We assume that  $ s_i(t)f_i(t) = 1 $ when  $ t = t_1, t_2, \ldots, t_k $ in schedule  $ \pi $, where  $ 1 \leq t_1 < \cdots < t_k = T $. Therefore, we have that  $ \sum_{t=1}^T s_i(t)f_i(t)a_i(t) = \sum_{j=1}^k a_i(t_j) $. According to the definition of AoI in (6), we have  $ a_i(t_j + 1) = 1 $, and  $ a_i(t_{j+1}) = a_i(t_j + 1) + (t_{j+1} - (t_j + 1)) = t_{j+1} - t_j $, for any  $ j = 1, \ldots, k - 1 $. Besides,  $ a_i(t_1) = a_i(0) + t_1 = t_1 $. As a consequence, we have  $ \sum_{t=1}^T s_i(t)f_i(t)a_i(t) = \sum_{j=1}^k a_i(t_j) = t_1 + \sum_{j=1}^{k-1}(t_{j+1} - t_j) = t_k = T $. This completes the proof.

Therefore, the average peak age with respect to battery-free sensor node  $ v_i $ in  $ T $ time slots is rewritten as  $ \overline{\Delta_i^P} = \frac{T}{C_i+1} $. Then, the mathematical formulation of the OFF-AMS problem is as follows.

 $$ \begin{array}{r l}{\underset{\boldsymbol{\pi}}{\mathrm{m i n}}}&{{}\overline{{\Delta^{P}}}=\displaystyle\sum_{i=1}^{n}w_{i}\overline{{\Delta_{i}^{P}}}=\displaystyle\sum_{i=1}^{n}\frac{w_{i}T}{C_{i}+1}}\end{array} $$ 

s.t.

 $$ \begin{aligned}&s_{i}(t)\in\{0,1\},\quad t=1,\ldots,T,i=1,\ldots,n,\\&\sum_{i=1}^{n}s_{i}(t)\leq1,\quad t=1,\ldots,T,\\&\sum_{t=1}^{\tau_{i}(j)-1}\mathbb{1}_{\pi(t)=i}<j,\quad j=1,\ldots,H_{i},i=1,\ldots,n,\\ \end{aligned} $$ 

where  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $ and  $ \pi(t) = \sum_{i=1}^{n} i \cdot s_i(t) f_i(t) $. According to (9), the objective function of the OFF-AMS problem only depends on the number of successful transmissions of battery-free sensor nodes in  $ T $ time slots,  $ C_i $ ( $ i = 1, \ldots, n $). Therefore, we define the age revenues with respect to the successful transmissions of battery-free sensor nodes as follows.

Definition 4 (Age revenue). The age revenue with respect to the jth successful transmission of battery-free sensor node  $ v_i $ is defined as the reduction of the weighted sum of average peak ages  $ \overline{\Delta^P} $ after the jth ( $ j = 1, \ldots, H_i $) successful transmission of  $ v_i $, i.e.,

 $$ R_{i}(j)=\frac{w_{i}T}{(j-1)+1}-\frac{w_{i}T}{j+1}=\frac{w_{i}T}{j(j+1)}. $$ 

Theorem 1. For a battery-free sensor node  $ v_i $, its age revenues satisfy that  $ R_i(1) > R_i(2) > \cdots > R_i(H_i) $.

Proof. According to the definition of age revenue,  $ \forall 1 \leq j < k \leq H_i $,  $ R_i(j) - R_i(k) = \frac{w_i T}{j(j+1)} - \frac{w_i T}{k(k+1)} > 0 $. This finishes our proof.

By virtue of the age revenues of successful transmissions of all battery-free sensor nodes, we propose a greedy algorithm, the Large Age Revenue First (LARF) algorithm, for the OFF-AMS problem. In the LARF algorithm, the wireless channel assignment is initialized as  $ s_i(t) = 0 $ for  $ i = 1, \ldots, n $, and  $ t = 1, \ldots, T $. Accordingly, the data collection schedule is initialized as  $ \pi(t) = 0 $ for  $ t = 1, \ldots, T $. The LARF algorithm is presented in Algorithm 1, which consists of the following three steps.

Step 1. Calculate the age revenue with respect to each successful transmission of each battery-free sensor node by (10). There are at most  $ H_i $ age revenues for battery-free sensor node  $ v_i $ ( $ i = 1, \ldots, n $), i.e.,  $ R_i(1), R_i(2), \ldots, R_i(H_i) $.

Step 2. Sort all  $ K = \sum_{i=1}^{n} H_i $ age revenues in non-ascending order. Without loss of generality, we place the ordered age revenues into a queue Q.

Step 3. The age revenues are extracted from queue Q one by one to calculate the data collection schedule for the network in T time slots. Without loss of generality, we assume that the kth age revenue extracted from queue Q is  $ R_{i}(j) $. As a consequence, we assign the wireless channel to the jth transmission of battery-free sensor node  $ v_{i} $ as follows. There are two cases.

1) If  $ \{t|\tau_i(j) \leq t < T, \pi(t) = 0\} \neq \emptyset $, we set  $ \tau = \min\{t|\tau_i(j) \leq t < T, \pi(t) = 0\} $. Then, the wireless channel is assigned to the jth transmission of battery-free sensor node  $ v_i $ in time slot  $ \tau $, i.e.,  $ s_i(\tau) = 1 $. Since  $ E_i(1) + \sum_{t=0}^{\tau-1} E_i^H(t) \geq E_i(1) + \sum_{t=0}^{\tau_i(j)-1} E_i^H(t) \geq j e_s $ and  $ \sum_{t=0}^{\tau-1} E_i^C(t) = (j - 1) e_s $, we have that  $ E_i(\tau) \geq e_s $, i.e.,  $ f_i(\tau) = 1 $. Therefore,  $ v_i $ is scheduled to generate and transmit its jth data packet to the sink node in time slot  $ \tau $, i.e.,  $ \pi(\tau) = i $.

2) Otherwise, no interference-free wireless channel is available for the jth transmission of  $ v_{i} $.

After the above three steps, the data collection schedule for the network in the following T time slots is generated, i.e.,  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $.

In the LARF algorithm, the  $ j $th transmission of battery-free sensor node  $ v_i $ is scheduled in time slot  $ \tau = \min\{t | \tau_i(j) \leq t < T, \pi(t) = 0\} $, if  $ \{t | \tau_i(j) \leq t < T, \pi(t) = 0\} \neq \emptyset $. That means the  $ j $th transmission of battery-free sensor node  $ v_i $ is scheduled in the earliest possible time slot which satisfies both energy constraint and interference constraint, i.e., battery-free sensor node  $ v_i $ is scheduled to transmit its data packet as regular and timely as possible subjecting to its weight.

### 4.2 The Optimality of the LARF Algorithm

In this section, we prove that the OFF-AMS problem can be formulated in terms of finding a maximum-weight independent subset in a weighted matroid. Since matroids exhibit the greedy-choice property and the optimal-substructure property [37], the optimal solution of the OFF-AMS problem can be produced by a greedy algorithm. Therefore, we can prove the optimality of the proposed greedy algorithm, the LARF algorithm.

Algorithm 1. LARF Algorithm

Input: V, energy profiles  $ P_i = \{\tau_i(1), \ldots, \tau_i(H_i)\} $ ( $ i = 1, \ldots, n $), weights  $ w_i $ ( $ i = 1, \ldots, n $),  $ T $,  $ e_s $.

Output: Data collection schedule,  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $.

1 for  $ i = 1 $ to  $ n $ do

2     for  $ j = 1 $ to  $ H_i $ do

3         Calculate age revenue by  $ R_i(j) = \frac{w_i T}{j(j+1)} $;

4     Sort age revenues in non-ascending order and push them in queue Q;

5     while  $ Q \neq \emptyset $ do

6         Extract the maximum age revenue from queue Q, which is assumed as  $ R_i(j) $;

7         if  $ \{t|\tau_i(j) \leq t < T, \pi(t) = 0\} \neq \emptyset $ do

8          $ \tau = \min\{t|\tau_i(j) \leq t < T, \pi(t) = 0\} $;

9          $ s_i(\tau) = 1 $;  $ f_i(\tau) = 1 $;  $ \pi(\tau) = i $;

10     return  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $.

The OFF-AMS problem can be formulated as follows. There are totally  $ K = \sum_{i=1}^{n} H_i $ possible transmissions corresponding to  $ n $ battery-free sensor nodes in  $ T $ time slots. The set of all transmissions are denoted by  $ S = \{a_{i,j} | i = 1, \ldots, n, \text{ and } j = 1, \ldots, H_i\} $, where  $ a_{i,j} $ denotes the  $ j $th transmission of battery-free sensor node  $ v_i $. Transmission  $ a_{i,j} $ has an earliest start time  $ \tau_i(j) $ according to the energy profile of  $ v_i $ in Definition 2. Transmission  $ a_{i,j} $ in a schedule is valid if it is scheduled after its earliest start time  $ \tau_i(j) $. Otherwise, this transmission is fake since it violates the energy constraint. And a valid transmission  $ a_{i,j} $ can bring an age revenue  $ R_i(j) $. The OFF-AMS problem is equivalent to finding a schedule for all transmissions that maximize the total age revenues brought by valid transmissions.

We say that a set of transmissions A is independent if there exists a schedule for these transmissions such that all transmissions are valid. Let I denote the set of all independent sets of transmissions. Besides, for  $ t = 1, \ldots, T $, we apply  $ N_t(A) $ to denote the number of transmissions in independent set A whose earliest start time is later than or equal to t. Note that  $ N_T(A) = 0 $ for any independent set A. Then, we have the following lemma.

Lemma 2. For any set of transmissions, denoted by A, the following statements are equivalent.

1) A is an independent set.

2) For any t = 1, ..., T, we have N_t(A) ≤ T - t.

3) If the transmissions in A are sorted in monotonically decreasing order of their earliest start times, and can be scheduled in time slot T - 1, T - 2, ..., T - |A|, respectively, then all transmissions in A are valid.

Proof. The proof consists of three steps.

- We prove that (1) implies (2) with its contrapositive. If  $ N_{t}(A) > T - t $ for some t, then there is no way to schedule more than T - t transmissions in T - t time slots. Therefore, A is not independent.

(2) implies that there are at most $T-t$ transmissions, which should be scheduled in the last $T-t$ time slots for any $t$. Therefore, (3) claims.

• (3) trivially implies (1).

This completes the proof.

Based on Lemma 2, we prove the following theorem.

Theorem 2. If $S$ is a set of $K = \sum_{i=1}^{n} H_i$ transmissions with earliest start times, and $\mathcal{I}$ is the set of all independent sets of transmissions, then the corresponding system $(S, \mathcal{I})$ is a matroid.

Proof. We have to prove that  $ (S, \mathcal{I}) $ satisfies the three properties of matroid.

1) By definition, transmission set S is a finite set.

2) We will prove that $\mathcal{I}$ is nonempty and hereditary. It is clear that $\mathcal{I}$ is nonempty. Next, we prove that $\mathcal{I}$ is hereditary, i.e., if $A \in \mathcal{I}$ and $B \subseteq A$, then $B \in \mathcal{I}$. Since $B \subseteq A$, we have $N_t(B) \leq N_t(A)$ for any $t = 1, \ldots, T$. Based on Lemma 2, we have $N_t(B) \leq N_t(A) \leq T - t$ for $t = 1, \ldots, T$, then $B$ is independent and $B \in \mathcal{I}$.

3) We will prove that $(S, \mathcal{I})$ satisfies the exchange property, i.e., if $A \in \mathcal{I}$, $B \in \mathcal{I}$, and $|A| < |B|$, then there exists a transmission $x \in B - A$ such that $A \cup \{x\} \in \mathcal{I}$. Since $|B| > |A|$, there must exist a time slot $k$ satisfying that $N_k(B) > N_k(A)$, $\forall 1 \leq t \leq k$. Therefore, we have that there is at least one transmission $x \in B - A$ whose earliest start time is time slot $k$. We will prove that $A \cup \{x\} \in \mathcal{I}$. According to Lemma 2, we have that $N_t(A) \leq T - t$ and $N_t(B) \leq T - t$ for $1 \leq t \leq T$ since $A \in \mathcal{I}$ and $B \in \mathcal{I}$. There are two cases.

 $$ 1\leq t\leq k,\quad N_{t}(A\cup\{x\})=N_{t}(A)+1\leq $$ 

 $$ N_{t}(B)\leq T-t. $$ 

- For  $ k < t \leq T $,  $ N_t(A \cup \{x\}) = N_t(A) \leq T - t $.

  That is, for any  $ t = 1, \ldots, T $,  $ N_t(A \cup \{x\}) \leq T - t $, then  $ A \cup \{x\} $ is independent based on Lemma 2 and  $ A \cup \{x\} \in \mathcal{I} $.

In consequence,  $ (S, \mathcal{I}) $ is a matroid.

Theorem 3. The LARF algorithm is an optimal solution for the OFF-AMS problem.

Proof. Based on Theorem 2, we have proved that the OFF-AMS problem can be formulated as finding a maximum-weighted independent subset in a weighted matroid. Therefore, the greedy algorithm can produce the optimal solution for the OFF-AMS problem. In the LARF algorithm, line 7 checks whether the jth transmission of battery-free sensor node  $ v_i $ with maximum age revenue is valid. If so, the wireless channel is assigned to this transmission in time slot  $ \tau $, i.e., transmission  $ a_{i,j} $ is added to the independent set A. Otherwise, this transmission is discarded. Therefore, the independence of set A is always maintained in the while loop (line 5 to line 9 in the LARF algorithm). Therefore, each transmission in the independent set A with maximum sum of age revenues are allowed to occupy the wireless channel in a unique time slot. As a consequence, the LARF algorithm produces an optimal schedule for the OFF-AMS problem.

## 5 THE ONLINE ALGORITHM

In this section, we consider the online version of the AoI Minimization Scheduling (ON-AMS) problem, provided that the network has no knowledge of the energy profiles of battery-free sensor nodes in the following T time slots. Furthermore,

even the battery-free sensor node itself has no knowledge of its own future energy profile. As a consequence, an online data collection scheduling algorithm is required to adjust the data collection scheduling in time adapting to the current energy status of each battery-free sensor node. Each battery-free sensor node has to transmit an update packet containing its current energy status to the sink node at the beginning of a time slot so that the sink node can generate the data collection scheduling in this time slot according to the current energy status of each battery-free sensor node. However, the frequent transmissions of update packets will introduce extra energy consumption and channel occupancy, which will affect the performance of data collection in BF-WSNs. Therefore, we devise an online data collection scheduling algorithm for the ON-AMS problem, which can generate data collection schedules cooperatively by the sink node and all battery-free sensor nodes in a BF-WSN.

### 5.1 The ORR Algorithm

The proposed online algorithm is named as the Opportunistic Round-Robin (ORR) algorithm. As its name indicates, the wireless channel is assigned to battery-free sensor nodes in a round robin manner. Round robin is a common method applied in scheduling of battery-powered wireless sensor networks [18], [38], [39]. Meanwhile, each battery-free sensor node decides whether to generate and transmit its data packet to the sink node in the time slot based on its energy status. The ORR algorithm is presented in Algorithm 2.

Initially, the wireless channel assignment and energy indicators are initialized as  $ s_i(t) = 0 $ and  $ f_i(t) = 0 $ for  $ i = 1, \ldots, n $ and  $ t = 1, \ldots, T $ (line 3). Accordingly, the data collection schedule is initialized as  $ \pi(t) = 0 $, for  $ t = 1, \ldots, T $ (line 4). For any battery-free sensor node  $ v_i \in V $, it will generate and transmit its sensory data packet in time slot  $ t $, if and only if the wireless channel is assigned to  $ v_i $ in time slot  $ t $ and the energy stored in  $ v_i $ at the beginning of time slot  $ t $ is no less than  $ e_{s_i} $, i.e.,  $ s_i(t) = 1 $ and  $ f_i(t) = 1 $. Therefore, the ORR algorithm consists of three steps. In the first step, the sink node decides the wireless channel assignment  $ s_i(t) $ in a round robin manner, where  $ i = 1, \ldots, n $ and  $ t = 1, \ldots, T $. In the second step, each battery-free sensor node  $ v_i \in V $ decides the energy indicator  $ f_i(t) $ according to its stored energy, where  $ t = 1, \ldots, T $. In the third step, the data collection schedule is generated based on  $ s_i(t) $ and  $ f_i(t) $, where  $ i = 1, \ldots, n $ and  $ t = 1, \ldots, T $. In this way, the data collection schedule is cooperatively derived by the sink node and all battery-free sensor nodes.

Step 1. Assign the wireless channel to battery-free sensor nodes in a round robin manner (line 7-8). For all  $ t = 1, \ldots, T $, the wireless channel is assigned to the battery-free sensor node  $ v_i $ in time slot  $ t $, where  $ i = t \pmod{n} $. That is,  $ s_i(t) = 1 $ if  $ i = t \pmod{n} $.

Step 2. Calculate the energy indicator of each battery-free sensor node based on its energy status (line 9-10). In time slot  $ t $, each battery-free sensor node  $ v_i \in V $ checks its stored energy  $ E_i(t) $. According to (4),  $ f_i(t) = 1 $ if  $ E_i(t) \geq e_s $.

Step 3. Generate the online data collection schedule cooperatively by  $ s_i(t) $ and  $ f_i(t) $ (line 11-15). Each battery-free sensor node  $ v_i \in V $ generates and transmits its sensory data packet in time slot  $ t $ if the wireless channel is assigned to  $ v_i $ in time slot  $ t $ and the energy stored in  $ v_i $ at the beginning of time slot  $ t $ is no less than  $ e_s $, i.e.,  $ \pi(t) = i $ if  $ s_i(t) = 1 $ and  $ f_i(t) = 1 $.

After the above three steps, the online data collection schedule for the network in T time slots is generated cooperatively by the sink node and all battery-free sensor nodes.

In the ORR algorithm, the wireless channel is assigned to all battery-free sensor nodes in a round robin manner. That means if battery-free sensor node  $ v_i $ has accumulated enough energy for its  $ j $th transmission in time slot  $ t $, then the  $ j $th transmission of battery-free sensor node  $ v_i $ is scheduled no latter than time slot  $ t + n $, i.e., battery-free sensor node  $ v_i $ is scheduled to transmit its sensory data packet as regular and timely as possible.

Algorithm 2. ORR Algorithm

Input: V, the harvested energy  $ E_i^H(t) $ ( $ i = 1, \ldots, n $,  $ t = 1, \ldots, T $),  $ e_s $.

Output: Data collection schedule,  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $.

1 for t = 1 to T do

2 for i = 1 to n do

3  $ s_i(t) = 0 $;  $ f_i(t) = 0 $;

4  $ \pi(t) = 0 $;

5 for t = 1 to T do

6 for i = 1 to n do

7 if i = t ( $ \text{mod } n $) then

8  $ s_i(t) = 1 $;

9 if  $ E_i(t) \geq e_s $ then

10  $ f_i(t) = 1 $;

11 if  $ s_i(t) = 1 $ and  $ f_i(t) = 1 $ then

12  $ \pi(t) = i $;

13  $ E_i(t + 1) = E_i(t) + E_i^H(t) - e_s $;

14 else

15  $ E_i(t + 1) = E_i(t) + E_i^H(t) $;

16 return  $ \pi = \{\pi(1), \pi(2), \ldots, \pi(T)\} $.

### 5.2 The Competitive Ratio of the ORR Algorithm

In this section, we analyze the competitive ratio of the ORR algorithm. Given a BF-WSN with $n$ battery-free sensor nodes, the energy profiles of them in $T$ time slots are denoted by $\mathcal{P}_1, \ldots, \mathcal{P}_n$, where $\mathcal{P}_i = \{\tau_i(1), \ldots, \tau_i(H_i)\}$ is defined in Definition 2. We use $\pi_{\text{off}} = \{\pi_{\text{off}}(1), \ldots, \pi_{\text{off}}(T)\}$ to denote the optimal schedule for the OFF-AMS problem. Then, the weighted sum of average peak ages of schedule $\pi_{\text{off}}$ is $\Delta_{\text{off}}^P = \sum_{i=1}^n \frac{w_{ij}T}{\sigma_{\text{off}}^2 + 1}$, where $C_i^{off} = \sum_{t=1}^{T-1} \mathbb{1}_{\pi_{\text{off}}(t) = i}$. Due to the energy constraint of battery-free sensor node $v_i$, we have that $C_i^{off} \leq H_i$ for $i = 1, \ldots, n$. We use $\pi_{\text{on}} = \{\pi_{\text{on}}(1), \ldots, \pi_{\text{on}}(T)\}$ to denote the schedule derived by the proposed ORR algorithm. Then, the weighted sum of average peak ages of schedule $\pi_{\text{on}}$ is $\Delta_{\text{on}}^P = \sum_{i=1}^n \frac{w_iT}{C_i^{on} - 1}$, where $C_i^{on} = \sum_{t=1}^{T-1} \mathbb{1}_{\pi_{\text{on}}(t) = i}$. Therefore, the competitive ratio of the ORR algorithm is denoted as $R$, satisfying that

 $$ \overline{{\Delta_{o n}^{P}}}\leq R\cdot\overline{{\Delta_{o f f}^{P}}}. $$ 

Before analyzing the competitive ratio of the ORR algorithm, we first introduce the following definitions.

Definition 5 (Minimum/Maximum Blanking Period). The minimum/maximum blanking period for n battery-free

sensor nodes with energy profiles  $ \mathcal{P}_i = \{\tau_i(1), \ldots, \tau_i(H_i)\} $ ( $ i = 1, \ldots, n $) in  $ T $ time slots is defined as  $ \Delta\tau_{\text{min}} = \min\{\tau_i(j) - \tau_i(j-1) | 1 \leq i \leq n, 1 \leq j \leq H_i + 1\} $ or  $ \Delta\tau_{\text{max}} = \max\{\tau_i(j) - \tau_i(j-1) | 1 \leq i \leq n, 1 \leq j \leq H_i + 1\} $, where  $ \tau_i(j) $ is the earliest time slot for battery-free sensor node  $ v_i $ to transmit its  $ j $th data packet for  $ j = 1, \ldots, H_i $, and we define  $ \tau_i(0) = 0 $ and  $ \tau_i(H_i + 1) = T $.

Based on the definitions of the minimum blanking period  $ \Delta\tau_{min} $ and the maximum blanking period  $ \Delta\tau_{max} $, we analyze the competitive ratio of the ORR algorithm in the following cases.

Theorem 4. When the maximum blanking period for n battery-free sensor nodes in T time slots satisfies that  $ \Delta\tau_{max} \leq n $, the competitive ratio of the ORR algorithm is  $ R = w_{max}(n + (n + 1)/m) $, i.e.,  $ \overline{\Delta}_{on}^P \leq (w_{max}(n + (n + 1)/m)) \overline{\Delta}_{off}^P $, where  $ w_{max} = \max\{w_i | 1 \leq i \leq n\} \leq 1 $ and  $ T = mn + 1 $.

Proof. By Definitions 1 and 2, the energy profile of battery-free sensor node  $ v_i $ is  $ \mathcal{P}_i = \{\tau_i(1), \ldots, \tau_i(H_i)\} $, where  $ \tau_i(j) $ is the earliest time slot that  $ v_i $ can transmit its  $ j $th data packet and  $ H_i $ is the maximum number of transmissions for  $ v_i $. Since  $ \tau_i(j) - \tau_i(j-1) \leq \Delta \tau_{max} \leq n $ for any  $ i = 1, \ldots, n $ and  $ j = 1, \ldots, H_i + 1 $, we have that each battery-free sensor node can harvest at least  $ e_s $ energy every  $ n $ time slots based on Definition 2. Then, by the description of the ORR algorithm, we have that for  $ k = 1, \ldots, m-1 $,  $ s_i(kn + i) = 1 $ and  $ E_i(kn + i) \geq e_s $, i.e.,  $ s_i(kn + i) = 1 $ and  $ f_i(kn + i) = 1 $. Therefore, we have  $ \pi_{on}(kn + i) = i $, for  $ k = 1, \ldots, m-1 $. Therefore, we have that  $ C_i^on \geq m-1 $ and

 $$ \overline{{\Delta_{o n}^{P}}}=\sum_{i=1}^{n}\frac{w_{i}T}{C_{i}^{o n}+1}\leq\sum_{i=1}^{n}\frac{w_{i}T}{(m-1)+1}=\frac{T}{m}. $$ 

Due to the transmission interference, it is known that  $ \sum_{i=1}^{n} C_{i}^{off} \leq T $. Therefore, the following inequation holds

 $$ \begin{align*}\overline{\Delta_{off}^{P}}=&\sum_{i=1}^{n}\frac{w_{i} T}{C_{i}^{off}+1}\stackrel{(a)}{\geq}\frac{T}{\sum_{i=1}^{n} w_{i}(C_{i}^{off}+1)}\\\geq&\frac{T}{w_{max}\sum_{i=1}^{n}(C_{i}^{off}+1)}\geq\frac{T}{w_{max}(T+n)},\end{align*} $$ 

where step (a) follows from the weighted Jensen's inequality and  $ w_{max} = \max\{w_i | 1 \leq i \leq n\} \leq 1 $.

Combine (12) and (13), we have that

 $$ \begin{array}{r}{\frac{\overline{{\Delta_{o n}^{P}}}}{\overline{{\Delta_{o f f}^{P}}}}\leq\frac{w_{m a x}(T+n)}{m}=w_{m a x}(n+(n+1)/m).}\end{array} $$ 

This completes the proof.

Theorem 5. When the minimum blanking period for n battery-free sensor nodes in T time slots satisfies that  $ \Delta\tau_{\min} \geq n $, the competitive ratio of the ORR algorithm is  $ R = 1 $.

Proof. By Definitions 1 and 2, the energy profile of battery-free sensor node  $ v_i $ is  $ \mathcal{P}_i = \{\tau_i(1), \ldots, \tau_i(H_i)\} $, where  $ \tau_i(j) $ is the earliest time slot that  $ v_i $ can transmit its  $ j $th data packet and  $ H_i $ is the maximum number of transmissions for  $ v_i $. Since  $ \tau_i(j) - \tau_i(j-1) \geq \Delta \tau_{\min} \geq n $ for any  $ i = 1, \ldots, n $ and  $ j = 1, \ldots, H_i + 1 $, we have that it consumes at least  $ n $ time slots for each battery-free sensor node to harvest  $ e_s $ energy. According to the description of the ORR algorithm, for any  $ j = 2, \ldots, H_i + 1 $, there must exist a time slot  $ t = z_j n + i $ ( $ z_j \in \{1, \ldots, m-1\} $) in time interval  $ [\tau_i(j-1), \tau_i(j)) $, where  $ E_i(z_j n + i) \geq e_s $ and  $ s_i(z_j n + i) = 1 $, i.e.,  $ f_i(z_j n + i) = 1 $ and  $ s_i(z_j n + i) = 1 $. Therefore, we have  $ \pi_o(z_j n + i) = i $. That is, in the ORR algorithm, each battery-free sensor node  $ v_i $ must be scheduled once in time interval  $ [\tau_i(j-1), \tau_i(j)] $ for  $ j = 2, \ldots, H_i + 1 $. Therefore, we have that  $ C_{on}^n = H_i $.

Since  $ C_i^{off} \leq H_i $ for the energy constraint of each battery-free sensor node  $ v_i $, we have that

 $$ \begin{align*}\overline{\Delta_{on}^P\over\Delta_{off}^P}=\frac{\sum_{i=1}^n\frac{w_iT}{C_i^{on}+1}}{\sum_{i=1}^n\frac{w_iT}{C_i^{off}+1}}\le\frac{\sum_{i=1}^n\frac{w_iT}{H_i+1}}{\sum_{i=1}^n\frac{w_iT}{H_i+1}}=1.\end{align*} $$ 

This finishes our proof.

Theorem 6. When the minimum blanking period and the maximum blanking period for n battery-free sensor nodes in T time slots satisfy that  $ \Delta\tau_{min} < n < \Delta\tau_{max} $ and  $ \frac{n}{k} \leq \Delta\tau_{min} < \frac{n}{k-1} $, the competitive ratio of the ORR algorithm is  $ R = k $, i.e.,  $ \overline{\Delta_on^P} \leq k\overline{\Delta_off^P} $, where  $ k = 2, \ldots, n $.

Proof. By Definitions 1 and 2, the energy profile of battery-free sensor node  $ v_i $ is  $ \mathcal{P}_i = \{\tau_i(1), \ldots, \tau_i(H_i)\} $, where  $ \tau_i(j) $ is the earliest time slot that  $ v_i $ can transmit its  $ j $th data packet and  $ H_i $ is the maximum number of transmissions for  $ v_i $. For any  $ k = 2, \ldots, n $, we prove that the competitive ratio of the ORR algorithm is  $ R = k $ if  $ \frac{n}{k} \leq \Delta \tau_{min} < \frac{n}{k-1} $. There are two cases.

1) If $H_i < k$, there must exist a $1 \leq j \leq H_i + 1$ satisfying that $\tau_i(j) - \tau_i(j-1) > n$. According to the description of the ORR algorithm, there must exist a time slot $t = zn + i$ ($z \in \{1, \ldots, m-1\}$) in time interval [1, T), where $E_i(zn + i) \geq e_s$ and $s_i(zn + i) = 1$, i.e., $f_i(zn + i) = 1$ and $s_i(zn + i) = 1$. Therefore, we have $\pi_{on}(zn + i) = i$. That is, each battery-free sensor node is scheduled at least once in time interval [1, T). Therefore, we have that $C_i^{on} \geq 1$. Since $C_i^{off} \leq H_i < k$ for the energy constraint of each battery-free sensor node $v_i$, we have that

 $$ \frac{\overline{\Delta_{on}^{P}}}{\overline{\Delta_{off}^{P}}}=\frac{\sum_{i=1}^{n}\frac{w_{i}T}{C_{i}^{on}+1}}{\sum_{i=1}^{n}\frac{w_{i}T}{C_{i}^{off}+1}}\leq\frac{\sum_{i=1}^{n}\frac{w_{i}T}{2}}{\sum_{i=1}^{n}\frac{w_{i}T}{k+1}}\leq k $$ 

2) If  $ H_i \geq k $, we have that  $ \lfloor \frac{H_i}{k} \rfloor \geq 1 $. Since  $ \tau_i(j) - \tau_i(j - 1) \geq \Delta \tau_{min} \geq \frac{n}{k} $ for any  $ i = 1, \ldots, n $ and  $ j = 1, \ldots, H_i + 1 $, we have that  $ \tau_i(lk + 1) - \tau_i((l - 1)k + 1) \geq k \cdot \left( \frac{n}{k} \right) = n $ for any  $ l = 1, \ldots, \lfloor \frac{H_i}{k} \rfloor $. According to the description of the ORR algorithm, for any  $ l = 1, \ldots, \lfloor \frac{H_i}{k} \rfloor $, there must exist a time slot  $ t = z_i n + i $ ( $ z_i = \{1, \ldots, m - 1\} $) in time interval  $ [\tau_i((l - 1)k + 1), \tau_i(lk + 1) $), where  $ E_i(z_i n + i) \geq e_s $ and  $ s_i(z_i n + i) = 1 $, i.e.,  $ f_i(z_i n + i) = 1 $ and  $ s_i(z_i n + i) = 1 $. Therefore, we have that  $ \pi_{on}(z_i n + i) = i $. That is, in the ORR algorithm, each battery-free sensor node  $ v_i $ is scheduled at least once in time interval  $ [\tau_i((l - 1)k + 1), \tau_i(lk + 1)] $ for  $ l = 1, \ldots, n $.

 $$ k>2. $$ 

1, ...,  $ \lfloor \frac{H_i}{k} \rfloor $. Therefore, we have that  $ C_i^{on} \geq \lfloor \frac{H_i}{k} \rfloor $. Since  $ C_i^{off} \leq H_i $ for the energy constraint of each battery-free sensor node  $ v_i $, we have that

 $$ \frac{\overline{\Delta_{on}^{P}}}{\Delta_{off}^{P}}=\frac{\sum_{i=1}^{n}\frac{w_{i}T}{C_{i}^{on}+1}}{\sum_{i=1}^{n}\frac{w_{i}T}{C_{i}^{off}+1}}\leq\frac{\sum_{i=1}^{n}\frac{w_{i}T}{\lfloor\frac{H_{i}}{k}\rfloor+1}}{\sum_{i=1}^{n}\frac{w_{i}T}{H_{i}+1}}\leq k $$ 

where the step (c) is true since

 $$ k\Bigg(\Bigg\lfloor\frac{H_{i}}{k}\Bigg\rfloor+1\Bigg)\geq k\Bigg(\frac{H_{i}-(k-1)}{k}+1\Bigg)=H_{i}+1. $$ 

This finishes our proof.

## 6 NUMERICAL RESULTS

In this section, we evaluate the performances of the proposed LARF algorithm and ORR algorithm. In the experiments, the sink node directly collects sensory data packets from all n battery-free sensor nodes in a one-hop BF-WSN, where the network size varies from n = 5 to n = 55 with a step of 5. The total number of time slots for data collection scheduling is set as T = 2101. We compare the proposed LARF algorithm and ORR algorithm with the following two algorithms.

- The MAX_FIRST algorithm: In the MAX_FIRST algorithm, the wireless channel is always assigned to the battery-free sensor node with the maximum AoI in any time slot t, i.e., if  $ a_i(t) \geq a_j(t) $,  $ \forall v_j \in V $, then  $ s_i(t) = 1 $. If more than one battery-free sensor node have the maximum AoI, the algorithm can break the tie with their IDs. The MAX_FIRST algorithm assumes that all battery-free sensor nodes have the knowledge of the maximum AoI of all battery-free sensor nodes. However, the truth is that only the sink node has the knowledge of the maximum AoI of all battery-free sensor nodes. It requires more time consumption for the sink node to broadcast the wireless channel assignment  $ s_i(t) = 1 $ in each time slot t, which is counterproductive to minimize AoI.

- The RANDOM algorithm: In the RANDOM algorithm, each battery-free sensor node  $ v_i $ satisfying  $ E_i(t) \geq e_s $ competes for the wireless channel in time slot  $ t $ with a probability of  $ \frac{1}{n} $. That is, if a battery-free sensor node has accumulated enough energy to transmit its sensory data packet to the sink node, it will transmit its sensory data packet with a probability of  $ \frac{1}{n} $. However, if there are more than one battery-free sensor node competing the wireless channel in the same time slot, all transmissions will fail due to transmission interference.

According to the analysis in Section 5.2, the energy profiles of battery-free sensor nodes will affect the performance of algorithms in minimizing AoI of data collection in BF-WSNs. In the experiments, we consider two general energy harvesting processes for battery-free sensor nodes in BF-WSNs, i.e., the Poisson energy harvesting process [13], [17] and the constant-rate energy harvesting process [32], [40]. It is worth noting that the proposed algorithms also apply to the data collection scheduling in BF-WSNs with other energy harvesting processes. In the experiments, the variation of rate  $ \lambda $ in Poisson energy harvesting process and mean  $ \mu $ and standard deviation  $ \sigma $ in Normal distribution that the constant energy harvesting rate follows in constant-rate energy harvesting process can only affect the average blanking period instead of the minimum/maximum blanking period in Definition 5. Therefore, the numerical results are not segregated into scenarios stated in Theorems 4, 5, and 6. However, both the parameter  $ \lambda $ in Poisson energy harvesting process and the parameters  $ \mu $ and  $ \sigma $ in constant-rate energy harvesting process are chosen according to the well known cases [13], [17], [32], [40]. Therefore, the numerical results presented in this section reveal the results for the well known cases. It is worth noting that the proposed algorithms also apply to other parameters in Poisson energy harvesting process or constant-rate energy harvesting process.

We evaluate the performances of the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm in terms of the weighted sum of average peak ages and the average age of data collection in BF-WSNs, i.e.,  $ \Delta^P $ and  $ \Delta $, where  $ \Delta^P $ is calculated by (8) and  $ \Delta = \sum_{i=1}^n w_i \frac{\sum_{i=1}^{n} a_i(t)}{T} $. The weights of all battery-free sensor nodes are chosen as follows. We randomly divide the battery-free sensor nodes into 5 groups. The battery-free sensor nodes in the same group have the same weight. And the difference of the sum weights of battery-free sensor nodes in two adjacent group is 0.05. It is worth noting that the proposed algorithms also apply to other diverse weights chosen methods.

### 6.1 Algorithm Performance in BF-WSNs With Poisson Energy Harvesting Process

We first evaluate the performances of algorithms in BF-WSNs with Poisson energy harvesting process [13], [17]. That is, the energy harvested by a battery-free senor node in a time slot arrives in units according to a Poisson process with rate  $ \lambda $. The impact of the network size n and the energy profiles of battery-free sensor nodes, represented by  $ \lambda $, on the performances of the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm are evaluated, respectively.

#### 6.1.1 The Impact of Network Size

First, we evaluate the weighted sum of average peak ages and average age of data collection in BF-WSNs as network size n increases from 5 to 55. The energy harvested by a battery-free sensor node in a time slot arrives in units according to a Poisson process with rate  $ \lambda = 0.05 \times e_s $, where  $ e_s $ is the energy consumption for a battery-free sensor node to generate and transmit one sensory data packet. Fig. 2 presents the numerical results, where each data point in the figures is the average result produced by running algorithms on 100 BF-WSNs.

Fig. 2a shows the weighted sum of average peak ages  $ \Delta^{P} $ achieved by the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm, respectively. The numerical results reveal the following facts. First, the weighted sum of average peak ages  $ \Delta^{P} $ increases

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//f7d870f2-fe26-4888-b32d-05f942f6ab87/markdown_4/imgs/img_in_chart_box_51_89_300_285.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A42%3A20Z%2F-1%2F%2F1125816358f1fc04560c17d1306ba98cf329111cbba574cfa6fe8a5ab56cd104" alt="Image" width="22%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) The impact of n on ∆P.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//f7d870f2-fe26-4888-b32d-05f942f6ab87/markdown_4/imgs/img_in_chart_box_306_92_553_284.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A42%3A20Z%2F-1%2F%2F4eeeae3f5818d54914a66941ebb2f79333745c046c6bf9d343f3d76520b3014c" alt="Image" width="21%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) The impact of n on  $ \overline{\Delta} $.</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 2. The impact of n on the performances of algorithms in BF-WSNs with Poisson energy harvesting process.</div> </div>


with the increase of n. Second, the performance of the proposed online ORR algorithm is close to the optimal offline LARF algorithm regardless of the network size. Third, the proposed LARF algorithm and ORR algorithm can significantly increase the freshness of sensory data packets collected by the sink node. Although the MAX_FIRST algorithm has similar performance with the proposed algorithms, the MAX_FIRST algorithm is not feasible in fact since battery-free sensor nodes can not have the knowledge of real-time maximum AoI of the network. Fourth, the weighted sum of average peak ages  $ \Delta^{P} $ produced by the proposed LARF algorithm and ORR algorithm increases sharply after  $ n \geq e_{s}/\lambda = 20 $. The reasons are as follows. When  $ n < e_{s}/\lambda $, the expectation of the energy harvested by a battery-free sensor node in n time slots is  $ n\lambda < e_{s} $. Therefore, the energy constraint is the major constraint for reducing  $ \Delta^{P} $. However, after  $ n \geq e_{s}/\lambda $, the expectation of the energy harvested by a battery-free sensor node in n time slots is larger than  $ e_{s} $. That means the probability of a battery-free sensor node to harvest at least  $ e_{s} $ energy in n time slots increases with the increase of n. Meanwhile, the increase of n leads the increased competitions among battery-free sensor nodes for the common wireless channel and the transmission interference becomes the main constraint in reducing  $ \Delta^{P} $ when  $ n \geq e_{s}/\lambda $. Therefore, when  $ n \geq e_{s}/\lambda $,  $ \Delta^{P} $ increases sharply with the increase of n.

Fig. 2b shows the average age  $ \overline{\Delta} $ achieved by the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm, respectively. Surprisingly, the proposed LARF algorithm and ORR algorithm also have good performance in reducing the average age of data collection in BF-WSNs.

#### 6.1.2 The Impact of Energy Profile

Next, we evaluate the weighted sum of average peak ages and average age of data collection in BF-WSNs as the Poisson parameter  $ \lambda $ increases from  $ 0.01 \times e_s $ to  $ 0.08 \times e_s $, where  $ e_s $ is the energy consumption for a battery-free sensor node to generate and transmit one sensory data packet. We set the network size as n = 20. Fig. 3 shows the numerical results, where each data point in the figures is the average result produced by running algorithms on 100 BF-WSNs.

Fig. 3a shows the weighted sum of average peak ages  $ \Delta^{P} $ achieved by the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm, respectively. It can be observed from the figure that the weighted sum of average peak ages  $ \Delta^{P} $ produced by all algorithms decreases with the increase of  $ \lambda $. It reveals the fact that the

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//f7d870f2-fe26-4888-b32d-05f942f6ab87/markdown_4/imgs/img_in_chart_box_579_89_826_290.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A42%3A20Z%2F-1%2F%2F042e161515e4ee02b7a2b3345157784a965ed6f898fb5be7ee905914105e43d3" alt="Image" width="21%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) The impact of  $ \lambda $ on  $ \overline{\Delta^{P}} $</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//f7d870f2-fe26-4888-b32d-05f942f6ab87/markdown_4/imgs/img_in_chart_box_839_89_1078_290.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A42%3A20Z%2F-1%2F%2Fb5ed2ef7586ae840c61528deeef82906371cf8812872867968076d599f985b2b" alt="Image" width="21%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) The impact of λ on  $ \overline{\Delta} $.</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 3. The impact of  $ \lambda $ on the performances of algorithms in BF-WSNs with Poisson energy harvesting process.</div> </div>


energy harvesting ability of battery-free sensor nodes has a powerful influence on the freshness of sensory data collected by the sink node in BF-WSNs. But the proposed LARF algorithm and ORR algorithm can significantly increase the data freshness of data collection in BF-WSNs no matter what the energy profiles of battery-free sensor nodes are. In the experiments, the MAX_FIRST algorithm has similar performance with the proposed algorithms, but it is not feasible in fact since the assumption that all battery-free sensor nodes have the knowledge of real-time maximum AoI of the network is invalid in BF-WSNs. What's more, the figure presents that the performance of the online ORR algorithm is similar to the offline optimal LARF algorithm, which verifies that the online ORR algorithm has a low competitive ratio. Specifically, the weighted sum of average peak ages  $ \Delta P $ produced by the proposed LARF algorithm and ORR algorithm decreases sharply before  $ \lambda < e_s / n = 0.05 \times e_s $. The reason is that the expectation of the energy harvested by a battery-free sensor node in n time slots is  $ n\lambda < e_s $ before  $ \lambda < e_s / n $. Therefore, the energy constraint is the major constraint for the transmissions of battery-free sensor nodes when  $ \lambda < e_s / n $ while the transmission interference constraint is the major constraint when  $ \lambda \geq e_s / n $.

Fig. 3b presents the average age  $ \overline{\Delta} $ achieved by the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm, respectively. The figure reveals the fact that the proposed LARF algorithm and ORR algorithm can also reduce the average age of data collection in BF-WSNs.

### 6.2 Algorithm Performance in BF-WSNs with Constant-Rate Energy Harvesting Process

We then evaluate the performances of algorithms in BF-WSNs with constant-rate energy harvesting process. Each battery-free sensor node  $ v_i $ has a constant energy harvesting rate  $ r_i $ in  $ T $ time slots. We assume that  $ r_i $ follows the Normal distribution with mean  $ \mu $ and standard deviation  $ \sigma $, i.e.,  $ r_i \sim \mathcal{N}(\mu, \sigma^2) $,  $ \forall v_i \in V $. The impact of network size  $ n $ and energy profiles of battery-free sensor nodes, represented by  $ \mu $ and  $ \sigma $, on the performances of the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm are evaluated, respectively.

#### 6.2.1 The Impact of Network Size

First, we evaluate the weighted sum of average peak ages and average age of data collection in BF-WSNs as the network size n increases from 5 to 40. The energy harvesting rate of each battery-free sensor node follows the Normal

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_0/imgs/img_in_chart_box_52_89_300_285.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A27Z%2F-1%2F%2F8fdfb50a941df9a6d85acb742ad5a2008b7a9fb570ecc712fbb095e9a910a71b" alt="Image" width="21%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) The impact of n on ∆P.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_0/imgs/img_in_chart_box_306_92_551_283.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A28Z%2F-1%2F%2F41898aad463d947d767263cc4983d61ffe81a8aa26dd841ce990c50360abf1fa" alt="Image" width="21%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) The impact of n on ∆.</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 4. The impact of n on the performances of algorithms in BF-WSNs with constant-rate energy harvesting process.</div> </div>


distribution with mean  $ \mu = 0.05 \times e_s $ and standard deviation  $ \sigma = 0.01 \times e_s $, where  $ e_s $ is the energy consumption for a battery-free sensor node to generate and transmit one sensory data packet. Fig. 4 presents the numerical results, where each data point in the figures is the average result produced by running algorithms on 100 BF-WSNs.

Fig. 4a presents the weighted sum of average peak ages  $ \Delta^P $ achieved by the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm, and the RANDOM algorithm, respectively. We can observe from Fig. 4a that the impact of n on the performances of these algorithms running in BF-WSNs with constant-rate energy harvesting process is similar to that in BF-WSNs with Poisson energy harvesting process. First, the weighted sum of average peak ages  $ \Delta^P $ increases with the growth of n. Second, the proposed online ORR algorithm has similar performance with the proposed optimal offline algorithm no matter what the network size is, which verifies that the proposed online ORR algorithm has a low competitive ratio. Third, the proposed ORR algorithm and LARF algorithm can produce lower  $ \Delta^P $ than the RANDOM algorithm and the MAX_FIRST algorithm. Although the MAX_FIRST algorithm has similar performance with the proposed algorithms, it is not feasible in fact since the assumption that all battery-free sensor nodes have the knowledge of real-time maximum AoI of the network fails in BF-WSNs. Finally, the  $ \Delta^P $ produced by the LARF algorithm and the ORR algorithm increases sharply after  $ n \geq e_s / \mu = 20 $. The reasons are as follows. When  $ n < e_s / \mu $, it indicates that the expectation  $ \mathbb{E}(r_i) = \mu < e_s / n $. Therefore, the energy constraint is the major constraint for reducing  $ \Delta^P $ and there is little transmission interference among battery-free sensor nodes. When  $ n \geq e_s / \mu $, however, since the probability of a battery-free sensor node to harvest at least  $ e_s $ energy in n time slots increases with the increase of n, the energy constraint is no longer the major constraint for reducing  $ \Delta^P $. Instead, the transmission interference constraint becomes the major constraint for reducing  $ \Delta^P $ since the increase of n incurs the increased competitions among battery-free sensor nodes for the common wireless channel. Therefore,  $ \Delta^P $ increases sharply after  $ n \geq e_s / \mu = 20 $.

Fig. 4b presents the average age  $ \Delta $ achieved by the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm, respectively. The figure reveals that the proposed LARF algorithm and ORR algorithm can also reduce the average age of data collection in BF-WSNs, which verifies the good performance of the proposed algorithms in increasing data freshness for data collection in BF-WSNs.

#### 6.2.2 The Impact of Energy Profile

Next, we evaluate the impact of energy profiles of battery-free sensor nodes on the weighted sum of average peak ages and average age of data collection in BF-WSNs. We set the network size as n = 20. Since the energy harvesting rates of battery-free sensor nodes follow the Normal distribution with mean  $ \mu $ and standard deviation  $ \sigma $, we evaluate the impact of  $ \mu $ and  $ \sigma $, respectively. Fig. 5 shows the numerical results, where each data point in the figures is the average result produced by running algorithms on 100 BF-WSNs.

We first evaluate the weighted sum of average peak ages and average age of data collection in BF-WSNs as mean $\mu$ increases from $0.03 \times e_s$ to $0.09 \times e_s$, where $e_s$ is the energy consumption for a battery-free sensor node to generate and transmit one sensory data packet. We set standard deviation as $\sigma = 0.01 \times e_s$. The experiment results are presented in Figs. 5a and 5b. Fig. 5a shows that the weighted sum of average peak ages $\Delta^P$ produced by all algorithms decreases with the increase of $\mu$. It can also be observed from the figure that the proposed LARF algorithm and ORR algorithm has better performance than the other two algorithms. Besides, the performance of the proposed online ORR algorithm is close to the performance of the optimal offline LARF algorithm. Specifically, the weighted sum of average peak ages $\Delta^P$ produced by the proposed algorithms decreases sharply after $\mu < e_s/n = 0.05 \times e_s$. As mentioned before, energy is the major constraint for reducing $\Delta^P$ when $\mu < e_s/n$. Therefore, the increase of the expectation $\mathbb{E}(r_i) = \mu$ will reduce $\Delta^P$ sharply when $\mu < e_s/n$. Fig. 5b presents the average age $\Delta$ achieved by the LARF algorithm, the ORR algorithm, the MAX_FIRST algorithm and the RANDOM algorithm, respectively. It reveals the fact that the proposed LARF algorithm and ORR algorithm can also reduce the average age of data collection in BF-WSNs.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_0/imgs/img_in_chart_box_55_1230_306_1428.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A28Z%2F-1%2F%2Fdcebaffefda71d730abbd85b35619ee9cbb322adc11f3f8db39f317bc4a25b63" alt="Image" width="22%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a) The impact of  $ \mu $ on  $ \overline{\Delta^{P}} $</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_0/imgs/img_in_chart_box_315_1230_563_1426.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A28Z%2F-1%2F%2Fa7af3fb6b6bba56565539b13fe6681e720418267d83aefb0d153381fca44d7c7" alt="Image" width="21%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b) The impact of  $ \mu $ on  $ \overline{\Delta} $</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_0/imgs/img_in_chart_box_568_1230_820_1427.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A28Z%2F-1%2F%2F02342e0e4b8d9f7b3ef122ef7affec714ba8066304a25f71d80c90b9230ccc9e" alt="Image" width="22%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c) The impact of σ on ∆P.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_0/imgs/img_in_chart_box_825_1232_1076_1425.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A28Z%2F-1%2F%2F395032bb9825cf8705497562a672f2409d6bb539bccd36e84ab1d3db340a8a27" alt="Image" width="22%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(d) The impact of σ on ∆.</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 5. The impact of energy profile on the performances of algorithms in BF-WSNs with constant-rate energy harvesting process.</div> </div>


We also evaluate the weighted sum of average peak ages and average age of data collection in BF-WSNs as standard deviation  $ \sigma $ increases from  $ 0.005 \times e_s $ to  $ 0.025 \times e_s $, where  $ e_s $ is the energy consumption for a battery-free sensor node to generate and transmit one sensory data packet. We set mean as  $ \mu = 0.05 \times e_s $. The experiment results are presented in Figs. 5c and 5d. Intuitively, both the weighted sum of average peak ages  $ \Delta^P $ and the average age  $ \Delta $ increase with the increase of  $ \sigma $. The standard deviation  $ \sigma $ represents the differences among the energy harvesting rates of battery-free sensor nodes in a BF-WSN. Therefore, the figures reveal that the larger differences among energy harvesting rates of battery-free sensor nodes in a BF-WSN will reduce the data freshness of data collection in the network. Similar to the above experiment results, the proposed LARF algorithm and ORR algorithm can always increase the data freshness of data collection in BF-WSNs.

## 7 CONCLUSION

In this paper, we investigate the AoI minimization data collection scheduling problem in one-hop BF-WSNs with multiple battery-free sensor nodes having non-specific energy harvesting processes. We propose the optimal offline LAEF algorithm and the online ORR algorithm, where the optimality of the offline algorithm and the competitive ratio of the online algorithm are theoretically proved and analyzed. Finally, numerical results are provided to verify the performances of the proposed algorithms. The numerical results reveal that the proposed LARF algorithm and ORR algorithm can significantly improve the data freshness of data collection in BF-WSNs.

## ACKNOWLEDGMENTS

This work was partly supported by the National Natural Science Foundation of China under Grants 61632010 and 61832003.

## REFERENCES

[1] S. Kaul, M. Gruteser, V. Rai, and J. Kenney, "Minimizing age of information in vehicular networks," in Proc. 8th Annu. IEEE Commun. Soc. Conf. Sensor Mesh Ad Hoc Commun. Netw., 2011, pp. 350–358.

[2] S. Kaul, R. Yates, and M. Gruteser, "Real-time status: How often should one update?," in Proc. IEEE INFOCOM, 2012, pp. 2731–2735.

[3] P. Dutta et al. "Trio: enabling sustainable and scalable outdoor wireless sensor network deployments," in Proc. Int. Conf. Inf. Process. Sensor Netw., 2006, pp. 407–415.

[4] Y. Yang, L. Su, Y. Gao, and T. F. Abdelzaher, "Solarcode: Utilizing erasure codes for reliable data delivery in solar-powered wireless sensor networks," Proc. IEEE INFOCOM, 2010, pp. 1–5.

[5] C. Park and P. H. Chou, "Ambimax: Autonomous energy harvesting platform for multi-supply wireless sensor nodes," in Proc. 3rd Annu. IEEE Commun. Soc. Sensor Ad Hoc Commun. Netw., 2007, pp. 168–177.

[6] J. A. Hagerty, F. B. Helmbrecht, W. H. Mccalpin, and R. Zane, "Recycling ambient microwave energy with broad-band rectenna arrays," IEEE Trans. Microw. Theory Techn., vol. 52, no. 3, pp. 1014–1024, Mar. 2004.

[7] K. Kaushik et al., "Experimental demonstration of multi-hop RF energy transfer," in Proc. IEEE Int. Symp. Pers. Indoor Mobile Radio Commun., 2013, pp. 538–542.

[8] A. Baknina and S. Ulukus, "Coded status updates in an energy harvesting erasure channel," in Proc. 52nd Annu. Conf. Inf. Sci. Syst., 2018, pp. 1–6.

[9] Z. Chen, N. Pappas, E. Björnson, and E. G. Larsson, “Age of information in a multiple access channel with heterogeneous traffic and an energy harvesting node,” in Proc. IEEE Conf. Comput. Commun. Workshops, 2019, pp. 662–667.

[11] S. Feng and J. Yang, "Optimal status updating for an energy harvesting sensor with a noisy channel," in Proc. Conf. Comput. Commun. Workshops, 2018, pp. 348–353.

[12] S. Feng and J. Yang, "Minimizing age of information for an energy harvesting source with updating failures," in Proc. IEEE Int. Symp. Inf. Theory, 2018, pp. 2431–2435.

[13] S. Farazi, A. G. Klein, and D. R. Brown, "Average age of information for status update systems with an energy harvesting server," in Proc. Conf. Comput. Commun. Workshops, 2018, pp. 112–117.

[14] E. T. Ceran, D. Gündüz, and A. György, "Reinforcement learning to minimize age of information with an energy harvesting sensor with HARQ and sensing cost," in Proc. Conf. Comput. Commun. Workshops, 2019, pp. 656–661.

[15] B. T. Bacinoglu, E. T. Ceran, and E. Uysal-Biyikoglu, “Age of information under energy replenishment constraints,” in Proc. Inf. Theory Appl. Workshop, 2015, pp. 25–31.

[16] A. Arafa and S. Ulukus, "Age-minimal transmission in energy harvesting two-hop networks," in Proc. IEEE Global Commun. Conf., 2017, pp. 1–6.

[17] X. Wu, J. Yang, and J. Wu, "Optimal status update for age of information minimization with an energy harvesting source," IEEE Trans. Green Commun. Netw., vol. 2, no. 1, pp. 193–204, Mar. 2018.

[18] I. Kadota, A. Sinha, E. Uysal-Biyikoglu, R. Singh, and E. H. Modiano, "Scheduling policies for minimizing age of information in broadcast wireless networks," IEEE/ACM Trans. Netw., vol. 26, no. 6, pp. 2637–2650, Dec. 2018.

[19] A. M. Bedewy, Y. Sun, and N. B. Shroff, “Age-optimal information updates in multihop networks,” in Proc. IEEE Int. Symp. Inf. Theory, 2017, pp. 576–580.

[20] L. Corneo, C. Rohner, and P. Gunningberg, "Age of information-aware scheduling for timely and scalable internet of things applications," in Proc. IEEE Conf. Comput. Commun., 2019, pp. 2476–2484.

[21] Y. Sun, E. Uysal-Biyikoglu, R. D. Yates, C. E. Koksal, and N. B. Shroff, "Update or wait: How to keep your data fresh," in Proc. 35th Annu. IEEE Int. Conf. Comput. Commun., 2016, pp. 1–9.

[22] I. Kadota, A. Sinha, and E. H. Modiano, "Optimizing age of information in wireless networks with throughput constraints," in Proc. IEEE Conf. Comput. Commun., 2018, pp. 1844–1852.

[23] A. M. Bedewy, Y. Sun, S. Kompella, and N. B. Shroff, “Age-optimal sampling and transmission scheduling in multi-source systems,” in Proc. 20th ACM Int. Symp. Mobile Ad Hoc Netw. Comput., 2019, pp. 121–130.

[24] V. Tripathi, R. Talak, and E. H. Modiano, "Age optimal information gathering and dissemination on graphs," in Proc. IEEE Conf. Comput. Commun., 2019, pp. 2422–2430.

[25] T. Kuo, "Minimum age TDMA scheduling," in Proc. IEEE Conf. Comput. Commun., 2019, pp. 2296–2304.

[26] R. Talak, S. Karaman, and E. H. Modiano, "Optimizing information freshness in wireless networks under general interference constraints," IEEE/ACM Trans. Netw., vol. 28, no. 1, pp. 15–28, Feb. 2020.

[27] J. R. Piorno, C. Bergonzini, D. Atienza, and T. S. Rosing, "Prediction and management in energy harvested wireless sensor nodes," in Proc. 1st Int. Conf. Wireless Commun. Veh. Technol. Inf. Theory Aerosp. Electron. Syst. Technol., 2009, pp. 6–10.

[28] A. Kansal, J. Hsu, S. Zahedi, and M. B. Srivastava, "Power management in energy harvesting sensor networks," ACM Trans. Embedded Comput. Syst., vol. 6, no. 4, 2007, Art. no. 32.

[29] C. Bergonzini, D. Brunelli, and L. Benini, "Algorithms for harvested energy prediction in batteryless wireless sensor networks," in Proc. 3rd Int. Workshop Advances Sensors Interfaces, 2009, pp. 144–149.

[30] A. M. Foley, P. G. Leahy, A. Marvuglia, and E. J. McKeogh, "Current methods and advances in forecasting of wind power generation," Renewable Energy, vol. 37, no. 1, pp. 1–8, 2012.

[31] A. Cammarano, C. Petrioli, and D. Spenza, "Pro-energy: A novel energy prediction model for solar and wind energy-harvesting wireless sensor networks," in Proc. IEEE 9th Int. Conf. Mobile Ad-Hoc Sensor Syst., 2012, pp. 75–83.

[32] P. Nintanavongsa, U. Muncuk, D. R. Lewis, and K. R. Chowdhury, "Design optimization and implementation for RF energy harvesting circuits," IEEE J. Emerg. Sel. Topics Circuits Syst., vol. 2, no. 1, pp. 24–33, Mar. 2012.

[33] H. Nishimoto, Y. Kawahara, and T. Asami, "Prototype implementation of ambient RF energy harvesting wireless sensor networks," in Proc. IEEE SENSORS, 2010, pp. 1282–1287.

[34] X. Lu, P. Wang, D. Niyato, D. I. Kim, and Z. Han, "Wireless networks with RF energy harvesting: A contemporary survey," IEEE Commun. Surveys Tuts., vol. 17, no. 2, pp. 757–789, Second Quarter 2015.

[35] G. M. de Araújo, A. R. Pinto, J. Kaiser, and L. B. Becker, "Genetic machine learning approach for link quality prediction in mobile wireless sensor networks," in Cooperative Robots and Sensor Networks. Berlin, Germany: Springer, 2014, pp. 1–18.

[36] R. Talak, S. Karaman, and E. H. Modiano, "Optimizing age of information in wireless networks with perfect channel state information," in Proc. 16th Int. Symp. Model. Optim. Mobile Ad Hoc Wireless Netw., 2018, pp. 1–8.

[37] J. Edmonds, "Matroids and the greedy algorithm," Math. Program., vol. 1, no. 1, pp. 127–136, 1971.

[38] Z. Jiang, B. Krishnamachari, X. Zheng, S. Zhou, and Z. Niu, "Timely status update in massive IoT systems: Decentralized scheduling for wireless uplinks," CoRR, vol. abs/1801.03975, 2018.

[39] Z. Jiang, B. Krishnamachari, X. Zheng, S. Zhou, and Z. Niu, "Decentralized status update for age-of-information optimization in wireless multiaccess channels," in Proc. IEEE Int. Symp. Inf. Theory, 2018, pp. 2276–2280.

[40] X. Lu, P. Wang, D. Niyato, D. I. Kim, and Z. Han, "Wireless networks with RF energy harvesting: A contemporary survey," IEEE Commun. Surveys Tuts., vol. 17, no. 2, pp. 757–789, Second Quarter 2014.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_2/imgs/img_in_image_box_52_754_194_933.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A31Z%2F-1%2F%2F97699d8e8bd32fc0b39accf902e42d52f0242197d0ecb99d08953f3b70f8b66e" alt="Image" width="12%" /></div>


Tongxin Zhu received the BS and PhD degrees in computer science from the Harbin Institute of Technology, China. She is currently a lecturer with the School of Computer Science and Engineering, Southeast University, Nanjing, China. Her research interests include sensor networks, Internet of Things, mobile edge computing.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_2/imgs/img_in_image_box_52_990_196_1170.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A31Z%2F-1%2F%2Fdd53db6ecb5aa50b318843b68a44a977f394ea6894813ffdab345523cedc9d9f" alt="Image" width="12%" /></div>


Jianzhong Li is currently a professor with the Shenzhen Institute of Advanced Technology, Chinese Academy of Sciences China, and the School of Computer Science and Technology, Harbin Institute of Technology. In the past, he worked as a visiting scholar with the University of California, Berkeley, as a staff scientist with the Information Research Group, Lawrence Berkeley National Laboratory, and as a visiting professor with the University of Minnesota. His research interests include data management systems, sensor networks, and

data intensive computing. He has published more than 150 papers in refereed journals and conferences, and has been involved in the program committees of major computer science and technology conferences, including SIGMOD, VLDB, ICDE, INFOCOM, ICDCS, and WWW. He has also served on the editorial boards for distinguished journals, including the IEEE Transactions on Knowledge and Data Engineering.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_2/imgs/img_in_image_box_577_89_722_270.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A31Z%2F-1%2F%2Ffbae2a034681f04472efafd40a1a8174a06932ae215fc2fa15d290a8f4ca88ef" alt="Image" width="12%" /></div>


Hong Gao received the BS degree in computer science from Heilongjiang University, the MS degree in computer science from Harbin Engineering University, and the PhD degree in computer science from the Harbin Institute of Technology. She is currently a professor with the School of Computer Science and Technology, Harbin Institute of Technology. Her research interests include graph data management, sensor network, and massive data management. She received the National Science and Technology Progress Award.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_2/imgs/img_in_image_box_577_349_722_529.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A32Z%2F-1%2F%2F7cba2f6dedad31c06f79330cd32982f0147cda4a6ee125af8543f3e0df5317a0" alt="Image" width="12%" /></div>


Yingshu Li (Member, IEEE) received the BS degree from the Department of Computer Science and Engineering, Beijing Institute of Technology, China, and the MS and PhD degrees from the Department of Computer Science and Engineering, University of Minnesota-Twin Cities. She is currently a professor with the Department of Computer Science, Georgia State University. Her research interests include wireless networking, sensor networks, sensory data management, social networks, and optimization. She is a recipient of the U.S. National Science Foundation CAREER Award.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//7a88cd61-7d35-4712-8330-52cd433b7fd0/markdown_2/imgs/img_in_image_box_577_644_723_828.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A32Z%2F-1%2F%2Fe96d4b3a53434c884a1a52167734e05df4770fe040b5a0bf13b8132ce2889f44" alt="Image" width="12%" /></div>


Zhipeng Cai (Member, IEEE) received the BS degree from the Department of Computer Science and Engineering, Beijing Institute of Technology, and the MS and PhD degrees from the Department of Computing Science, University of Alberta. He is currently an assistant professor with the Department of Computer Science, Georgia State University. Prior to joining GSU, he was a research faculty with the School of Electrical and Computer Engineering, Georgia Institute of Technology. His research interests include networking and big data.

He is the steering committee chair of International Conference on Wireless Algorithms, Systems, and Applications (WASA). He served/is serving on the editorial boards of several technical journals IEEE Internet of Things Journal, IEEE Transactions on Knowledge and Data Engineering (TKDE), IEEE Transactions on Vehicular Technology (TVT). He also chaired several international conferences IEEE ICDCS 2019, IEEE IPCCC18. He is the recipient of NSF CAREER Award.

For more information on this or any other computing topic, please visit our Digital Library at www.computer.org/csdl.

