# Ultra-Low AoI Digital Twin-Assisted Resource Allocation for Multi-Mode Power IoT in Distribution Grid Energy Management

Haijun Liao $ ^{ID} $, Student Member, IEEE, Zhenyu Zhou $ ^{ID} $, Senior Member, IEEE, Zehan Jia, Student Member, IEEE, Yiling Shu, Muhammad Tariq $ ^{ID} $, Senior Member, IEEE, Jonathan Rodriguez $ ^{ID} $, Senior Member, IEEE, and Valerio Frascolla $ ^{ID} $, Member, IEEE

Abstract—Age of information (AoI) is an important metric of information timeliness, which determines digital twin (DT) consistency and energy management precision. However, AoI guarantee in the time-averaged sense is unreliable to avoid the occurrence of extreme event. In this paper, we propose a novel information timeliness metric named ultra-low AoI (ULAoI). Compared with AoI, ULAoI further considers the occurrence of extreme event and higher-order statistical characteristics of excess AoI value. Multi-dimensional resources of power internet of things (PIoT) are jointly allocated to achieve ULAoI guarantee from the perspective of sensing-communication-control integration. ULAoI-DT-Prioritized deep Q network (DQN) is proposed to achieve coordinated resource allocation by approximating unobservable information with the assistance of ULAoI-DT, and preventing DQN training from using samples with large AoI based on ULAoI-induced priority. Simulation results demonstrate the superior performance of the proposed algorithm in global loss function, ULAoI guarantee, and energy management optimality.

Index Terms—Distribution grid energy management, digital twin, ultra-low AoI (ULAoI) guarantee, sensing-communication-control integration, multi-mode PIoT, resource allocation.

## I. INTRODUCTION

ENERGY management is a key pillar to realize large-scale integration of intermittent and fluctuating renewable energy sources into the distribution power grid [1]. The core is to mine the nonlinear relationships between various input data, e.g., renewable output, load variation, grid state, and the optimal energy management strategy through model training. The training process consists of three stages. First, power internet of things (PIoT) devices are scheduled to sense data, select training batch size, and train local energy management models [2]. Then, local models are uploaded to edge servers via scheduled multi-mode communication channels such as 5G and power line communication (PLC) [3], [4]. Finally, the local models are aggregated to train a global model for energy management. Due to the coupling among sensing (device and training batch size scheduling), communication (channel scheduling), and control (model training), the model precision evaluated in terms of global loss function [5], [6] is greatly influenced by resource allocation of PIoT [7]. Network resources such as device, training batch size, and heterogeneous channel should be jointly scheduled to improve model training precision.

Digital twin (DT) can provide accurate estimation of state information to assist coordinated resource allocation. DT improves estimation accuracy by establishing a digital representation of physical infrastructures based on constant data synchronization [8], [9]. Age of information (AoI) [10] defined as the elapsed delay since the last DT synchronization is an important metric to measure DT consistency and determine state estimation accuracy. Different from delay as a measurement of single packet transmission duration, AoI measures information timeliness which spans the entire life cycle of information generation, transmission, processing, and utilization. Energy management imposes stringent AoI guarantee requirements. However, AoI guarantee in the time-averaged sense is unreliable. The occurrence of extreme event that AoI significantly exceeds a predefined bound, leads to large DT inconsistency, inaccurate state estimation, and low model training precision. Therefore, we develop a novel information timeliness metric named ultra-low AoI (ULAoI). Compared with AoI, ULAoI is more suitable for distribution grid energy management by further considering the occurrence of extreme event and higher-order statistical characteristics of excess AoI value. However, how to realize DT-assisted resource allocation for grid energy management from the perspective of ULAoI guarantee remains an open issue. Major technical challenges are summarized as follows.

First, the further examination of ULAoI on extreme event occurrence probability, high-order statistical characterization, and bound violation extremely complicates resource allocation optimization and energy management model training. The vast majority of existing AoI literature is not directly applicable to ULAoI guarantee. Second, ULAoI guarantee is intertwined with DT-assisted resource allocation. Large deviation from ULAoI requirement reduces resource allocation optimality. On the other hand, incoordinated resource allocation further increases model training delay and the probability of ULAoI constraint violation. Last but not least, it is necessary to reconsider ULAoI guarantee from the perspective of system science, i.e., to realize ULAoI guarantee by closed-loop coordinated integration of sensing, communication, and control. However, current studies treat sensing, communication, and control as separate systems, which weakens the role of communication as a bridge connecting sensing and control. This inevitably leads to the propagation of AoI degradation to energy control system through the communication bridge, generating cascading disturbance and system failure. How to guarantee ULAoI based on sensing-communication-control integration remains a key challenge.

Deep reinforcement learning (DRL) [11] has been widely used for DT-assisted resource allocation optimization. In [5], Zhou et al. initially proposed a low-latency, accurate, and secure DT to assist resource scheduling in 5G edge computing-empowered distribution grid. He creatively solved the integration problem of sensing, communication, and computing by leveraging DT to improve learning capability of deep Q network (DQN) [12]. In [13], Dai et al. proposed a DRL-based resource allocation scheme for DT-empowered vehicular edge computing network to minimize the total offloading latency by jointly optimizing offloading and computation resource allocation. However, these works ignore the adverse impact of ULAoI constraint violation on learning performance of DRL and resource allocation coordination. There exist some researches on AoI guarantee in time-averaged sense. In [14], Hu et al. proposed a dynamic programming and ant colony-based heuristic method to minimize time-averaged AoI. In [15], Jiang et al. designed a round-robin policy with one-packet implementation scheme to jointly minimize the time-averaged AoI and terminal overhead. However, the aforementioned works mainly focus on AoI through the lens of average, and are not suitable for ULAoI guarantee. Moreover, ULAoI guarantee from the perspective of sensing-communication-control integration is not addressed.

Motivated by these challenges, we firstly propose a framework of ULAoI-DT-assisted resource allocation for multimode PIoT in distribution grid energy management. Then, we formulate a resource allocation problem to minimize the global loss function by jointly optimizing scheduling of device, training batch size, and channel under the long-term energy consumption and ULAoI constraints. Afterwards, the joint optimization problem is transformed into a series of short-term problems based on virtual queue. Finally, a joint scheduling algorithm of device, training batch size, and channel based on ULAoI-DT-prioritized DQN is proposed to solve the

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//bdc82129-cdf5-415e-b486-2b9c1087ab7b/markdown_1/imgs/img_in_image_box_646_112_1104_532.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A07Z%2F-1%2F%2F2a4b8e08b012c2bda78f43eb138bfa214534f5b3fbdfcb8e1fa4449ef7b10ef3" alt="Image" width="37%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 1. The framework of ULAoI-DT-assisted resource allocation for multi-mode PIoT in distribution grid energy management.</div> </div>


transformed short-term problems. The main contributions are summarized as follows.

- Novel Information Timeliness Metric: We propose a novel ULAoI metric based on extreme value theory. ULAoI consists of three higher-order statistical characteristic constraints of AoI, i.e., occurrence probability constraint of extreme events, the long-term conditional mean and second moment of the excess AoI value to reduce the long-tail distribution of AoI.

• ULAoI Guarantee based on Sensing-Communication-Control Integration: ULAoI guarantee is realized by integrating sensing, communication, and control. ULAoI constraints are transformed into virtual ULAoI deficit queues, which are integrated into global loss function minimization. Large ULAoI deficit enforces closed-loop adjustment of resource allocation to avoid ULAoI constraint violation while simultaneously minimizing loss function.

- Coordinated Resource Allocation based on ULAoI-DT-Prioritized DQN: ULAoI-DT-Prioritized DQN is proposed to achieve coordinated resource allocation from two aspects. First, it improves resource allocation optimality by approximating unobservable information in state space. Second, it leverages ULAoI-induced priority to prevent DQN training from using samples with large AoI, thereby achieving coordinated resource allocation.

The rest of this paper is organized as follows. Section II introduces the system model. The problem formulation and transformation are provided in Section III. Section IV elaborates the proposed algorithm. Simulation results are presented in Section V. Finally, Section VI concludes the paper.

## II. SYSTEM MODEL

The considered framework of ULAoI-DT-assisted resource allocation for multi-mode PIoT in distribution grid energy management is shown in Fig. 1. It is composed of device

layer, edge layer, and DT layer. The objective is to train an energy management model based on federated learning. In the device layer, PIoT devices deployed in charging piles, photovoltaic (PV) panels, and distributed wind turbines collect data samples to train local models. There exist  $ M $ PIoT devices and the set is  $ \mathcal{U} = \{1, \cdots, u_m, \cdots, u_M\} $. The edge layer consists of PLC gateway, 5G base station (BS), and edge server. The PLC gateway and 5G BS support data interaction between devices and edge server, which are owned by grid company and telecommunications operator, respectively. The edge server aggregates local models uploaded by devices to train a global model. The DT layer is maintained by the edge server, where a ULAoI-DT  $ DT_m $ is constructed for each device  $ u_m \in \mathcal{U} $.  $ DT_m $ is continuously synchronized with  $ u_m $ through data interaction under the ULAoI constraints to ensure DT consistency. With the assistance of ULAoI-DT, the edge server dynamically optimizes resource allocation including the scheduling of device, training batch size, and channel to improve model training precision and convergence.

We partition the total duration of model training into  $ T $ iterations. The set is  $ \mathcal{T} = \{1, \cdots, t, \cdots, T\} $. Each iteration consists of five periods: ①ULAol-DT-assisted resource allocation strategy generation; ②global model and resource allocation strategy distribution; ③local model training; ④multimode channel-based local model and state data uploading; ⑤global model aggregation. First, the edge server generates resource allocation strategy based on estimated channel gain and electromagnetic interference (EMI) power provided by ULAoI-DT. Then, the edge server distributes the latest global model and resource allocation strategy to devices. Afterwards, the scheduled devices train the local models and then upload the trained local models and current state data to the edge server through multi-mode PIoT channels. Finally, global model aggregation is performed by the edge server to train the global model based on the uploaded local models.

### A. ULAol-DT Model of Device

The ULAol-DT model of  $ u_{m} $ is given by

 $$ D T_{m}=\Gamma(\mathcal{Y}_{m},\mathcal{F}_{m}(t),\zeta_{m}(t),\zeta_{m a x}^{A o I},P_{m}(t),\bar{K}_{m}(t),\bar{Z}_{m}(t)), $$ 

where  $ \mathcal{Y}_m $ and  $ \mathcal{F}_m(t) $ are static running data and dynamic state data, respectively.  $ \mathcal{Y}_m $ contains device type, ID, information model, and other time-invariant data.  $ \mathcal{F}_m(t) $ includes time-varying data such as EMI, channel gain, voltage, current, and sun light intensity. Since  $ \mathcal{Y}_m $ remains static, only  $ \mathcal{F}_m(t) $ is required for updating ULAoI-DT.  $ \zeta_m(t) $ represents the AoI of  $ DT_m $, which indicates the state deviation between  $ DT_m $ and  $ u_m $, i.e., inconsistency. AoI is defined as the elapsed delay since the last DT synchronization, which is an important indicator determining the precision of energy management.  $ \zeta_{max}^{AoI} $ is the predefined bound of  $ \zeta_m(t) $.

The ULAoI metric consists of a series of constraints including extreme event occurrence probability, long-term conditional mean and second moment of the excess AoI value. Denoting the extreme event of AoI exceeding the predefined bound as  $ \zeta_m(t) > \zeta_{max}^{AoI} $, the occurrence probability constraint of extreme event is given by

 $$ \begin{aligned}P_{m}(t)&=\mathbb{I}\left\{\zeta_{m}(t)>\zeta_{max}^{AoI}\right\},\\\bar{P}_{m}&=\lim_{T\rightarrow\infty}\frac{1}{T}\sum_{t=1}^{T}P_{m}(t)\leqslant\alpha,\end{aligned} $$ 

where  $ \mathbb{I}\{x\} = 1 $ if  $ x $ is true, and  $ \mathbb{I}\{x\} = 0 $ otherwise.  $ \alpha \ll 1 $ is the tolerable probability of bound violation.

Denote the excess AoI value of  $ DT_{m} $ in the t-th iteration as

 $$ K_{m}(t)\big|_{\zeta_{m}(t)>\zeta_{m a x}^{A o I}}=\zeta_{m}(t)-\zeta_{m a x}^{A o I}>0. $$ 

Based on Pickands-Balkema-deHaan theorem [16], [17], the CCDF of the excess AoI value can be approximated by a generalized Pareto distribution (GPD)  $ G(k_{m}(t);\sigma,\xi) $, i.e.,

 $$ \begin{align*}&\bar{F}_{K_{m}(t)|_{\zeta_{m}(t)>\zeta_{max}^{AoI}}^{AoI}}(k_{m}(t))\\&=\Pr\Big(\zeta_{m}(t)-\zeta_{max}^{AoI}>k_{m}(t)|_{\zeta_{m}(t)>\zeta_{max}^{AoI}}^{AoI}\Big)\approx G(k_{m}(t);\sigma,\xi),\end{align*} $$ 

where  $ \sigma $ and  $ \xi $ represent the corresponding scale parameter and shape parameter. Based on the relationship between two parameters and statistical properties of GPD, the long-term conditional mean and second moment of the excess AoI value, i.e.,  $ \bar{K}_{m} $ and  $ \bar{Z}_{m} $, are constrained as

 $$ \begin{align*}\bar{K}_{m}&=\lim_{T\to\infty}\frac{1}{T}\sum_{t=1}^{T}\mathbb{E}\Big(K_{m}(t)|_{\zeta_{m}(t)>\zeta_{max}^{AoI}}\Big)\leq\frac{\sigma^{th}}{1-\xi^{th}},\\\bar{Z}_{m}&=\lim_{T\to\infty}\frac{1}{T}\sum_{t=1}^{T}\mathbb{E}\Big(Z_{m}(t)|_{\zeta_{m}(t)>\zeta_{max}^{AoI}}\Big)\\&\leq\frac{2(\sigma^{th})^{2}}{(1-\xi^{th})(1-2\xi^{th})},\end{align*} $$ 

where  $  Z_m(t) = [K_m(t)]^2  $. The units of  $  K_m(t)  $ and  $  Z_m(t)  $ are second and second squared, respectively.  $  \sigma^{th}  $ and  $  \xi^{th}  $ are upper bounds of  $  \sigma  $ and  $  \xi  $.

### B. Local Model Training of Distribution Grid Energy Management

At the beginning of the $t$-th iteration, the edge server firstly generates resource allocation strategy. The edge server estimates the device availability based on the information predicted by ULAoI-DT, such as location and remained energy. Then, the edge server distributes the global model of the $(t-1)$-th iteration, i.e., $\omega(t-1)$, and resource allocation strategy to the scheduled devices. Afterwards, $u_m$ sets its local model as $\omega_m(t) = \omega(t-1)$. For the sake of simplicity, the downlink delay of global model distribution is neglected similarly as [5]. Nevertheless, the proposed algorithm has great adaptability and scalability. It can also be applied to the scenario where the delay of global model distribution is not ignorable.

Define the device availability indicator as  $ v_{m}(t) = \{0,1\} $, where  $ v_{m}(t) = 1 $ indicates that  $ u_{m} $ is available, and  $ v_{m}(t) = 0 $ otherwise. Denote the device scheduling variable as  $ a_{m}(t) $, where  $ a_{m}(t) = 1 $ indicates that  $ u_{m} $ is scheduled to perform

local model training in the $t$-th iteration, and $a_{m}(t) = 0$ otherwise. When $v_{m}(t) \cap a_{m}(t) = 1$, $u_{m}$ uses partial data samples in the local data set to train local model. Denote the number of data samples used by $u_{m}$ for local model training in the $t$-th iteration as the training batch size $b_{m}(t)$. The loss function $L_{m}(\boldsymbol{\omega}_{m}(t), t)$ that measures model precision is derived as

 $$ L_{m}(\pmb{\omega}_{m}(t),t)=\frac{1}{b_{m}(t)}\sum_{k=1}^{b_{m}(t)}l(\pmb{\omega}_{m}(t),\pmb{\alpha}_{m,k},D T_{m}), $$ 

where  $ l(\boldsymbol{\omega}_{m}(t), \boldsymbol{\alpha}_{m,k}, DT_{m}) $ is the loss function of  $ \alpha_{m,k} $, i.e., the k-th data sample of  $ u_{m} $. Based on the gradient descent method, the local model is updated as

 $$ \omega_{m}(t)=\omega_{m}(t)-\eta\triangledown L_{m}(\omega_{m}(t),t), $$ 

where  $ \eta $ is the learning rate. Denoting the number of CPU cycles required for training one data sample as  $ \xi_{m} $, the delay and energy consumption of  $ u_{m} $ for local model training in the t-th iteration are given by

 $$ \begin{align*}\tau_{m}^{L}(t)&=v_{m}(t)a_{m}(t)\frac{\xi_{m}b_{m}(t)}{f_{m}(t)},\\E_{m}^{L}(t)&=v_{m}(t)a_{m}(t)\beta_{m}\xi_{m}b_{m}(t)f_{m}^{2}(t),\end{align*} $$ 

where  $ f_{m}(t) $ is the computation resources of  $ u_{m} $.  $ \beta_{m} $ represents the effective switched capacitance of  $ u_{m} $'s CPU [18].

### C. Multi-Mode PIoT-Based Local Model and Dynamic State Data Uploading

Multi-mode PIoT combines the complementary advantages of various communication media including 5G and PLC. 5G has attracted great attention due to its massive connectivity, low latency, and large capacity, while PLC has the advantages of low cost, on-demand deployment, wide coverage and good scalability. There exist  $ N_1 $ PLC channels and  $ N_2 $ 5G channels, i.e.,  $ N_1 + N_2 = N $. The set of multi-mode PIoT channels is denoted as  $ C = \{c_1 \cdots c_{N_1}, c_{N_1+1}, \cdots, c_N\} $, where  $ c_n \in \{c_1 \cdots c_n, \cdots, c_{N_1}\} $ are PLC channels and  $ c_n \in \{c_{N_1+1} \cdots c_n, \cdots, c_N\} $ are 5G channels. The channel scheduling variable is defined as  $ x_{m,n}(t) $, where  $ x_{m,n}(t) = 1 $ represents that the edge server schedules  $ c_n $ to  $ u_m $ for local model and dynamic state data uploading, and  $ x_{m,n}(t) = 0 $ otherwise. Denoting the transmission power of  $ u_m $ as  $ p_m(t) $, the transmission rate of  $ u_m $ on  $ c_n $ is given by

 $$ R_{m,n}(t)=B_{m,n}\mathrm{l o g}\Big(1+\frac{p_{m}(t)h_{m,n}(t)}{I_{m,n}(t)+N_{0}}\Big), $$ 

where  $ B_{m,n} $,  $ h_{m,n}(t) $,  $ I_{m,n}(t) $, and  $ N_{0} $ are the bandwidth, channel gain, EMI power, and noise power, respectively. Denoting the sizes of dynamic state data and local model as  $ |\mathcal{F}_{m}(t)| $ and  $ |\omega_{m}(t)| $, the delay and energy consumption of  $ u_{m} $ for local model and state data uploading are calculated as

 $$ \begin{align*}\tau_{m}^{U}(t)&=v_{m}(t)a_{m}(t)\sum_{n=1}^{N}\frac{x_{m,n}(t)(|\mathcal{F}_{m}(t)|+|\boldsymbol{\omega}_{m}(t)|)}{R_{m,n}(t)},\\E_{m}^{U}(t)&=p_{m}(t)\tau_{m}^{U}(t).\end{align*} $$ 

Packet error occurs due to sudden and strong EMI generated by electrical equipment operation during the local model and dynamic state data uploading process. The packet error rate (PER) of  $ u_{m} $ is given by

 $$ \gamma_{m}(t)=\sum_{n=1}^{N}x_{m,n}(t)\left(1-\exp\Big(-\frac{\iota(I_{m,n}(t)+N_{0})}{p_{m}(t)h_{m,n}(t)}\;\Big)\right), $$ 

where  $ \iota $ is the waterfall threshold. In order to mitigate the adverse impacts of packet errors on model precision, the edge server utilizes ULAoI-DT to estimate PER of multimode channels. The set of available multi-mode PIoT channels  $ \mathcal{C}_{m}^{\prime}(t) $ is dynamically determined by removing bad channels whose estimated PER falls below the tolerable threshold.

Therefore, the total delay and energy consumption of  $ u_{m} $ for local model training and data uploading in the t-th iteration are given by

 $$ \tau_{m}(t)=\tau_{m}^{L}(t)+\tau_{m}^{U}(t), $$ 

 $$ E_{m}(t)=E_{m}^{L}(t)+E_{m}^{U}(t). $$ 

### D. Global Model Aggregation of Distribution Grid Energy Management

The edge server executes global model aggregation after all the scheduled devices have uploaded local models. Therefore, the delay experienced until global model aggregation in the t-th iteration depends on the device with the largest total delay, i.e.,

 $$ \tau(t)=\max_{m}\{\tau_{m}(t)\},\quad\forall u_{m}\in\mathcal{U}. $$ 

Denote  $ \omega(t) $ as the global model of the t-th iteration, which is aggregated as

 $$ \omega(t)=\sum_{m=1}^{M}\frac{v_{m}(t)a_{m}(t)b_{m}(t)}{\sum_{m=1}^{M}v_{m}(t)a_{m}(t)b_{m}(t)}\omega_{m}(t). $$ 

Then, the global loss function is calculated as

 $$ L(\boldsymbol{\omega}(t),t)=\sum_{m=1}^{M}\frac{v_{m}(t)a_{m}(t)b_{m}(t)}{\sum_{m=1}^{M}v_{m}(t)a_{m}(t)b_{m}(t)}L_{m}(\boldsymbol{\omega}_{m}(t),t). $$ 

E. AoI Updating

The AoI of  $ DT_m $, i.e.,  $ \zeta_m(t), \forall u_m \in \mathcal{U} $, is updated as

 $$ \zeta_{m}(t)=\left\{\begin{aligned}&\tau(t)-\tau_{m}(t)+\tau_{g},&v_{m}(t)a_{m}(t)=1,\\&\zeta_{m}(t-1)+\tau(t)+\tau_{g},&v_{m}(t)a_{m}(t)=0,\end{aligned}\right. $$ 

where  $ \tau(t) - \tau_{m}(t) $ represents the waiting delay of  $ u_{m} $ after state data uploading.  $ \tau_{g} $ is the global model aggregation delay. Specifically, a lower AoI indicates more precise information estimation provided by ULAoI-DT, resulting in smaller performance gap between generated resource allocation strategy and the optimal one.

## III. PROBLEM FORMULATION AND TRANSFORMATION

This section introduces problem formulation and transformation.

### A. Problem Formulation

In this paper, we address the problem of DT-assisted resource allocation for grid energy management from the perspective of ULAoI guarantee. The objective is to minimize the global loss function of energy management model training by jointly optimizing scheduling of device, training batch size, and channel under the long-term energy consumption and ULAoI constraints. Denote  $ \boldsymbol{a}(t) = \{a_m(t) | u_m \in \mathcal{U}\} $,  $ \boldsymbol{b}(t) = \{b_m(t) | u_m \in \mathcal{U}\} $, and  $ \boldsymbol{x}(t) = \{x_{m,n}(t) | u_m \in \mathcal{U}, c_n \in \mathcal{C}\} $ as the scheduling vectors of device, training batch size, and channel, respectively. The optimization problem is formulated as

P1:

 $$ \min_{\{\boldsymbol{a}(t),\boldsymbol{b}(t),\boldsymbol{x}(t)\}}L(\boldsymbol{\omega}(T),T), $$ 

 $$ \mathbf{s.t.}C_{1}:a_{m}(t)\in\{0,1\},\quad\forall u_{m}\in\mathcal{U},\forall t\in\mathcal{T}, $$ 

 $$ C_{2}:\sum_{m=1}^{M}a_{m}(t)\leq M_{q},M_{q}<M,\quad\forall t\in\mathcal{T}, $$ 

 $$ C_{3}:b_{m}(t)\leq D_{m},\quad\forall u_{m}\in\mathcal{U},\;\forall t\in\mathcal{T}, $$ 

 $$ C_{5}:\sum_{m=1}^{M}x_{m,n}(t)\leq1,\quad\forall c_{n}\in\mathcal{C},\forall t\in\mathcal{T}, $$ 

 $$ C_{4}:x_{m,n}(t)\in\{0,1\},\forall u_{m}\in\mathcal{U},\forall c_{n}\in\mathcal{C},\forall t\in\mathcal{T}, $$ 

 $$ C_{6}:\sum_{c_{n}\in\mathcal{C}_{m}^{\prime}(t)}x_{m,n}(t)\leq1,\quad\forall u_{m}\in\mathcal{U},\forall t\in\mathcal{T}, $$ 

 $$ C_{7}:\lim_{T\to\infty}\sum_{t=1}^{T}\mathbb{E}\Big[E_{m}(t)\Big]\leqslant E_{m,max},\quad\forall u_{m}\in\mathcal{U}, $$ 

 $$ C_{8}:(2),(5),\mathrm{a n d}(6),\quad\forall u_{m}\in\mathcal{U}. $$ 

 $ C_{1} $ and  $ C_{2} $ represent device scheduling constraint.  $ C_{3} $ is the training batch size scheduling constraint, where  $ D_{m} $ represents the size of local data set of  $ u_{m} $.  $ C_{4} $,  $ C_{5} $ and  $ C_{6} $ are the channel scheduling constraints, which indicate that each PIoT device can be allocated with at most one available channel, and each available channel can be scheduled to at most one PIoT device.  $ C_{7} $ is the long-term energy consumption constraint, where  $ E_{m,max} $ is the energy budget of  $ u_{m} $ for local model training and data uploading [19].  $ C_{8} $ is the long-term ULAoI constraints.

### B. Problem Transformation Based on Virtual Queue

Based on the derivation in [20], when the transmission power is fixed, the global loss function of distribution grid energy management model depends on PER, device scheduling decision, and training batch size of scheduled devices. P1 is rewritten as

P2 :

 $$ \min_{\{\boldsymbol{a}(t),\boldsymbol{b}(t),\boldsymbol{x}(t)\}}\sum_{m=1}^{M}a_{m}(t)b_{m}(t)\Big(1-a_{m}(t)+a_{m}(t)\gamma_{m}(t)\Big), $$ 

 $$  s.t.\;C_{1}\sim C_{8}, $$ 

Algorithm 1 Joint Scheduling Algorithm of Device, Training Batch Size, and Channel Based on ULAoI-DT-Prioritized DQN

1: Input: T, U, C,  $ E_{max} $.

2: Output:  $ a(t) $,  $ b(t) $,  $ x(t) $.

3: Initialization:

4: Initialize Set  $ v_m(1) = 1 $,  $ a_m(t) = 0 $,  $ b_m(t) = 0 $, and  $ x_{m,n}(t) = 0 $. Initialize  $ F_m(0) $,  $ Q_{m}^{AoI}(0) $,  $ Q_m^K(0) $, and  $ Q_m^Z(0) $ as zero,  $ \forall u_m \in \mathcal{U}, \forall c_n \in \mathcal{C}, \forall t \in T $.

5: For  $ t = 1, \cdots, T $ do

6: ULAoI-DT-assisted action drawing and execution:

7: Edge server determines the set of available multi-mode PIoT channels with the assistance of ULAoI-DT.

8: Edge server draws an action  $ \widetilde{A}(t) $ based on  $ Q(S(t), A(t), \nu^{main}) $ and distributes it to the devices.

9: The scheduled device  $ u_m $ executes local model training as (8).

10:  $ u_m $ uploads the trained local model and current state data to the edge server through the scheduled channel.

11: Edge server performs global model aggregation as (16).

12: ULAoI-prioritized learning:

13: Update AoI  $ \zeta_m(t) $ of  $ DT_m $ as (18), and update  $ F_m(t+1) $,  $ Q_m^{AoI}(t+1) $,  $ Q_m^K(t+1) $ and  $ Q_m^Z(t+1) $ as (21), (22), (23) and (24).

14: Calculate  $ \Gamma(t) $ and transfer to  $ S_m(t+1) $.

15: Generate a sample  $ \vartheta(t) $ and store it into the experience replay pool  $ \mathcal{R}(t) $.

16: Update  $ \kappa^{t-e} $ as (26).

17: Update  $ p^e(t) $ as (27) based on  $ \kappa^{t-e} $.

18: Extract a mini-batch  $ \widetilde{R}(t) $.

19: Calculate  $ \theta(t) $ as (28) and update  $ \varpi_{main} $ as (29).

20: Update  $ \varpi_{target} = \varpi_{main} $ every  $ T_0 $ iterations.

21: end for

Virtual queue [21] is adopted to decouple the long-term constraints from the short-term resource allocation optimization. Specifically, a virtual energy deficit queue  $ F_{m}(t) $ corresponding to  $ C_{7} $ is introduced, which evolves as

 $$ F_{m}(t+1)=\max\left\{F_{m}(t)+E_{m}(t)-\frac{E_{m,max}}{T},0\right\}, $$ 

where  $ \frac{E_{m,max}}{T} $ is the single-iteration energy budget of  $ u_{m} $.

For the long-term ULAoI constraints, we introduce the virtual ULAoI deficit queues  $ Q_{m}^{AoI}(t) $,  $ Q_{m}^{K}(t) $, and  $ Q_{m}^{Z}(t) $ corresponding to (2), (5), and (6), which evolve as

 $$ Q_{m}^{A o I}(t+1)=\max\Big\{Q_{m}^{A o I}(t)+\mathbb{I}\big\{\zeta_{m}(t)>\zeta_{m a x}^{A o I}\big\}-\alpha,0\Big\}, $$ 

 $$ \begin{align*}Q_{m}^{K}(t+1)=&\max\left\{Q_{m}^{K}(t)+\left(K_{m}(t)-\frac{\sigma^{th}}{1-\xi^{th}}\right)\right.\\&\left.\times\mathbb{I}\{\zeta_{m}(t)>\zeta_{max}^{AoI}\},0\right\},\end{align*} $$ 

 $$ \begin{align*}Q_{m}^{Z}(t+1)=&\max\Biggl\{Q_{m}^{Z}(t)+\Biggl(Z_{m}(t)-\frac{2(\sigma^{th})^{2}}{(1-\xi^{th})(1-2\xi^{th})}\Biggr)\\&\times\mathbb{I}\{\zeta_{m}(t)>\zeta_{max}^{AoI}\},0\Biggr\}.\\&\quad(24)\end{align*} $$ 

If  $ F_m(t) $,  $ Q_m^{AoI}(t) $,  $ Q_m^K(t) $, and  $ Q_m^Z(t) $ are mean rate stable,  $ C_7 $ and  $ C_8 $ hold automatically [22]. In order to minimize the global loss function while ensuring the long-term energy consumption and ULAoI constraints in a best-effort way, P2 can be transformed into

 $$ \begin{aligned}\mathbf{P3}:\min_{\{\boldsymbol{a}(t),\boldsymbol{b}(t),\boldsymbol{x}(t)\}}&\Gamma(t)\\&=\sum_{m=1}^{M}\Bigg[a_{m}(t)b_{m}(t)\Big(1-a_{m}(t)+a_{m}(t)\gamma_{m}(t)\Big)\\&+V_{m}^{E}F_{m}(t)E_{m}(t)\\&+V_{m}^{A o I}\mathbb{I}\Big\{\zeta_{m}(t)>\zeta_{m a x}^{A o I}\Big\}\Bigg\{Q_{m}^{A o I}(t)\\&+V_{m}^{K}Q_{m}^{K}(t)\Big(K_{m}(t)-\frac{\sigma^{t h}}{1-\xi^{t h}}\Big)\\&+V_{m}^{Z}Q_{m}^{Z}(t)\Big(Z_{m}(t)-\frac{2(\sigma^{t h})^{2}}{(1-\xi^{t h})(1-2\xi^{t h})}\Big)\Bigg]\Bigg\},\end{aligned} $$ 

 $$  s.t.\ C_{1}\sim C_{6}, $$ 

where  $ V_{m}^{AoI} $ and  $ V_{m}^{E} $ are the corresponding positive weights of ULAoI and energy deficits.  $ V_{m}^{K} $ and  $ V_{m}^{Z} $ are employed to unify the order of magnitudes.

## IV. JOINT SCHEDULING ALGORITHM OF DEVICE, TRAINING BATCH SIZE, AND CHANNEL BASED ON ULAOI-DT-PRIORITIZED DQN

In this section, the joint scheduling algorithm of device, training batch size, and channel based on ULAoI-DT-prioritized DQN is elaborated.

### A. Markov Decision Process Model

P3 is modeled as a Markov decision process (MDP) [23]. The state space, action space, and reward function are introduced as follows.

1) State Space: The state space is denoted as  $ \mathcal{S}(t) = \{v(t), \mathbf{F}(t), \mathbf{Q}^{AoI}(t), \mathbf{Q}^{K}(t), \mathbf{Q}^{Z}(t), \mathbf{E}_{max}, \mathbf{h}(t), \mathbf{I}(t)\} $, which is separated into observable and unobservable parts. Device availability  $ \boldsymbol{v}(t) = \{v_m(t) | u_m \in \mathcal{U}\} $, energy deficit  $ \mathbf{F}(t) = \{F_m(t) | u_m \in \mathcal{U}\} $, virtual ULAoI deficits  $ \mathbf{Q}^{AoI}(t) = \{Q_m^{AoI}(t) | u_m \in \mathcal{U}\}, \mathbf{Q}^{K}(t) = \{Q_m^{K}(t) | u_m \in \mathcal{U}\}, \mathbf{Q}^{Z}(t) = \{Q_m^{Z}(t) | u_m \in \mathcal{U}\} $, and energy budget  $ \mathbf{E}_{max} = \{E_{m,max} | u_m \in \mathcal{U}\} $ are the observable part. Channel gain  $ \boldsymbol{h}(t) = \{h_{m,n}(t) | u_m \in \mathcal{U}, c_n \in \mathcal{C}\} $ and EMI power  $ \mathbf{I}(t) = \{I_{m,n}(t) | u_m \in \mathcal{U}, c_n \in \mathcal{C}\} $ are unobservable due to limited processing capacity of device and signaling overhead issues.  $ \boldsymbol{h}(t) $ and  $ \mathbf{I}(t) $ are approximated by ULAoI-DT-assisted estimates.

2) Action Space: Define the action space as  $ \boldsymbol{A}(t)=\boldsymbol{a}(t)\otimes\boldsymbol{b}(t)\otimes\boldsymbol{x}(t) $, where  $ \otimes $ is the Cartesian product.

<div style="text-align: center;"><div style="text-align: center;">TABLE I</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Simulation Parameters</div> </div>




<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Parameter</td><td style='text-align: center; word-wrap: break-word;'>Value</td><td style='text-align: center; word-wrap: break-word;'>Parameter</td><td style='text-align: center; word-wrap: break-word;'>Value</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>T</td><td style='text-align: center; word-wrap: break-word;'>200</td><td style='text-align: center; word-wrap: break-word;'>M</td><td style='text-align: center; word-wrap: break-word;'>20</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ N_{1}, N_{2} $</td><td style='text-align: center; word-wrap: break-word;'>3, 2</td><td style='text-align: center; word-wrap: break-word;'>$ \tau_{g} $</td><td style='text-align: center; word-wrap: break-word;'>10 ms</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ \xi_{0} $</td><td style='text-align: center; word-wrap: break-word;'>$ 10^{6} $ cycles</td><td style='text-align: center; word-wrap: break-word;'>$ N_{0} $</td><td style='text-align: center; word-wrap: break-word;'>-114 dBm</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ B_{m,n} $</td><td style='text-align: center; word-wrap: break-word;'>0.2 MHz</td><td style='text-align: center; word-wrap: break-word;'>$ \alpha, \sigma^{th}, \xi^{th} $</td><td style='text-align: center; word-wrap: break-word;'>0.15, 0.4, 0.2</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ \psi $</td><td style='text-align: center; word-wrap: break-word;'>0.001</td><td style='text-align: center; word-wrap: break-word;'>$ \rho $</td><td style='text-align: center; word-wrap: break-word;'>0.99</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ V_{m}^{AoI}, V_{m}^{E} $</td><td style='text-align: center; word-wrap: break-word;'>3, 3</td><td style='text-align: center; word-wrap: break-word;'>$ V_{m}^{K}, V_{m}^{Z} $</td><td style='text-align: center; word-wrap: break-word;'>10, 20</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>$ |\mathcal{F}_{m}(t)| $</td><td style='text-align: center; word-wrap: break-word;'>100 kbits</td><td style='text-align: center; word-wrap: break-word;'>$ |\omega_{m}(t)| $</td><td style='text-align: center; word-wrap: break-word;'>200 kbits</td></tr></table>

3) Reward Function: The reward function is defined as the optimization objective of P3, i.e.,  $ \Gamma(t) $.

### B. Algorithm Implementation

The detailed framework of the proposed algorithm is shown in Fig. 2. It is executed on the edge server, which consists of a main DQN network  $ \varpi_{main} $ and a target DQN network  $ \varpi_{target} $ with the same structure as  $ \varpi_{main} $. The main network is used to estimate the value of state-action pairs, i.e., Q value, and the target network is employed to assist main network training and improve learning stability. In addition, the experience replay mechanism is utilized to reuse historical experience data to train DQN networks, improve learning optimality and overcome data correlation. In particular, compared with conventional DQN [24], the proposed algorithm further considers the adverse effects of large AoI of DT on learning performance. It imposes a ULAoI-induced priority on each DQN sample in the experience replay pool to reduce the extracting probability of DQN samples with large AoI for DQN training and improve learning performance. The implementation is composed of three phases, i.e., initialization (line 4), ULAoI-DT-assisted action drawing and execution (line 7~11), and ULAoI-prioritized learning (line 13~20). The detailed procedures are summarized in Algorithm 1.

1) Initialization: Initialize all the virtual queue backlogs and scheduling variables of device, training batch size, and channel as zero.

2) ULAoI-DT-Assisted Action Drawing and Execution: First, the edge server determines the set of available multimode PIoT channels with the assistance of ULAoI-DT. Then, based on the Q value  $ Q(S(t), A(t), \varpi_{\text{main}}) $, the edge server draws an action  $ \tilde{A}(t) $, which includes the scheduling strategy of device, training batch size, and channel, and distributes it to devices. The scheduled device, e.g.,  $ u_{m} $, executes local model training based on the training batch size as (8), and uploads the trained local model and dynamic state data to the edge server through the scheduled channel. Then, the edge server performs global model aggregation as (16).

3) ULAoI-Prioritized Learning: The edge server updates AoI  $ \zeta_{m}(t) $ of  $ DT_{m} $ as (18), and updates the energy deficit queue  $ F_{m}(t+1) $ as well as the virtual ULAoI deficit queues  $ Q_{m}^{AoI}(t+1) $,  $ Q_{m}^{K}(t+1) $, and  $ Q_{m}^{Z}(t+1) $

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_1/imgs/img_in_image_box_147_113_1074_795.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A05Z%2F-1%2F%2Fbbd21b88e1ae8b68e05b3dbd70ec4cef628c71184019128147172327fbe4f874" alt="Image" width="75%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 2. The detailed framework of the proposed algorithm.</div> </div>


as (21), (22), (23), and (24). Then, the edge server calculates  $ \Gamma(t) $ as (25) and transfers to  $ S(t+1) $. A DQN sample  $ \vartheta(t) = \{S(t), \tilde{A}(t), \Gamma(t), S(t+1), Q(t)\} $ is generated where  $ Q(t) = \{Q^{AoI}(t), Q^{K}(t), Q^{Z}(t)\} $.  $ \vartheta(t) $ is stored into the experience replay pool  $ \mathcal{R}(t) $ and overwrites the most stale DQN sample  $ \vartheta(t-E) $, where E is the size of  $ \mathcal{R}(t) $. Denote the ULAoI-induced priority of the e-th sample in the experience replay pool as

 $$ \begin{align*}\kappa^{t-e}(t)=&\left[\frac{1}{M}\sum_{m=1}^{M}\Big(Q_{m}^{AoI}(t-e)+V_{m}^{K}Q_{m}^{K}(t-e)\right.\\&\left.+V_{m}^{Z}Q_{m}^{Z}(t-e)\Big)^{2}\right]^{-1}.\end{align*} $$ 

Specifically, a higher priority will be endowed for the sample with smaller ULAoI deficit.

The probability of extracting the e-th sample is calculated based on ULAoI-induced priority as

 $$ p^{e}(t)=\frac{\kappa^{t-e}(t)}{\sum_{i=1}^{E}\kappa^{t-i}(t)}. $$ 

Then, according to the probability distribution  $ \boldsymbol{p}(t) = \{p^e(t)\} $, the edge server extracts I samples from the experience replay pool and forms a mini-batch  $ \tilde{\mathcal{R}}(t) $,  $ I < E $. The DQN loss function is calculated as

 $$ \begin{aligned}\theta(t)&=\frac{1}{I}\sum_{\vartheta(t-e)\in\tilde{\mathcal{R}}(t)}p^{e}(t)\Big(\Gamma^{t-e}(t)\\&+\rho\boldsymbol{Q}(\boldsymbol{S}^{t-e}(t+1),\tilde{\boldsymbol{A}}^{t-e}(t+1),\varpi_{target})\\&-\boldsymbol{Q}(\boldsymbol{S}^{t-e}(t),\tilde{\boldsymbol{A}}^{t-e}(t),\varpi_{main})\Big)^{2},\end{aligned} $$ 

where  $ \rho $ is the discount factor.

Finally, the edge server updates  $ \varpi_{main} $ based on the gradient descent method as

 $$ \begin{array}{r}{\varpi_{m a i n}=\varpi_{m a i n}-\psi\nabla_{\varpi_{m a i n}}\theta(t),}\end{array} $$ 

where  $ \psi $ is the learning step of DQN. The target network is updated as  $ \varpi_{target} = \varpi_{main} $ every  $ T_0 $ iterations.

The proposed algorithm achieves ULAoI guarantee through two aspects. First, the proposed algorithm perceives AoI deviation through virtual ULAoI deficit queues. Large virtual ULAoI deficits enforce resource allocation adjustment to reduce AoI and avoid ULAoI constraint violation. Second, it achieves more reliable ULAoI guarantee by alleviating the adverse effects of large AoI on resource allocation optimization. ULAoI-induced priority is leveraged to prevent DQN training from using samples with large AoI.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_110_119_415_358.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A06Z%2F-1%2F%2F06006820ecc26dfb740d2eabebec461e32c57d61a20ab79d7318ffb092fa3cdc" alt="Image" width="24%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_446_119_759_359.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A07Z%2F-1%2F%2Fb5fadc388829bab6d7e305f3b942dd7aa4c8bd2d021a861a7368a1bfe32f3460" alt="Image" width="25%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_765_120_1086_358.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A07Z%2F-1%2F%2Fbfd885fdfd7c909d99010d4d7644581f9a0dce304b731267d4cb0682c504824b" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c)</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 3. Distribution grid energy management scenario: (a) Original daily load curve; (b) Time-of-use (TOU) price and PV power in industrial, commercial, and residential areas; (c) Typical load curves of 5G BS in industrial, commercial, and residential areas.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_122_459_437_694.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A07Z%2F-1%2F%2F5771849372453586d44e39a73de6121836c2f47bb445a3baa1354dea28690226" alt="Image" width="25%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_458_459_763_693.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A07Z%2F-1%2F%2Fd0dc8eb5d22513bf1a7f192434a6bf2761817be88d5fe52e1d85562e920bfbce" alt="Image" width="24%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_793_457_1098_694.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A07Z%2F-1%2F%2Fd80420d97329aeb247756b05201df250826008b5c545524ea304ca50677bad98" alt="Image" width="24%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c)</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 4. System performance: (a) Global loss function versus iterations; (b) Global loss function versus  $ \zeta_{max}^{AoI} $; (c) Global loss function versus  $ E_{m,max} $.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_128_781_429_1018.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A08Z%2F-1%2F%2F06f90aac90442a7aa3d94d77eff0d523242c06a77d6ab6b7071429e4af55c565" alt="Image" width="24%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_463_782_759_1016.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A08Z%2F-1%2F%2F441ba265b1b477c1c31f9d7be522c4710b338296989104d9376b9b382d562cbd" alt="Image" width="24%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_2/imgs/img_in_chart_box_798_783_1094_1016.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A08Z%2F-1%2F%2Fd4c310fc4a4deeae86cebc4ceed32930f4b1d8c6467f14d94f04b1d3a1dc4fb4" alt="Image" width="24%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c)</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 5. ULAoI guarantee capability ( $ \sigma^{th} = 0.4 $,  $ \xi^{th} = 0.2 $): (a) AoI bound violation probability  $ \Pr\Big(\zeta_{m}(t) > \zeta_{max}^{AoI}\Big) $; (b) CCDF of  $ K_{m}(t) $; (c) CCDF of  $ Z_{m}(t) $.</div> </div>


## V. SIMULATION RESULTS

We consider a scenario of distribution grid energy management. A total of 200 5G BSs provide ancillary services of peak shaving and valley filling by charging and discharging energy storage units. Similar to [25], the objective of energy management is to minimize the BS operation cost and load fluctuation by jointly optimizing the purchased energy and sold energy. Three different kinds of areas, i.e., industrial, commercial, and residential areas, are considered. Fig. 3(a) presents the original daily load curve [26]. Fig. 3(b) and (c) show the time-of-use (TOU) price, average PV power, and typical load curves of 5G BS in three areas. 2400 training samples of energy management are constructed for each area by collecting data every five minutes. Each training sample includes grid load, TOU price, PV power, 5G BS load, and timestamp. The loss function is defined as the difference between the optimal performance achieved by CPLEX and that achieved by the energy management model. The other detailed simulation parameters are summarized in Table I [27], [28].

Two existing algorithms are utilized for comparison. The first one is the multi-agent DRL-based resource allocation algorithm (MDRL) [29], which aims to minimize the global loss function by optimizing the scheduling of training batch size and channel with DT assistance. The second one is the AoI-aware FL-based communication resource allocation algorithm (AoI-FLC) [30] which minimizes global loss function by optimizing the scheduling of device and channel with AoI awareness. Neither MDRL nor AoI-FLC is endowed with ULAoI awareness. Besides, AoI-FLC lacks DT assistance.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_3/imgs/img_in_chart_box_106_104_435_343.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A09Z%2F-1%2F%2F9c37544812df121d5e0ff0140179330bf68b7b354ee5c7c4111c8e9e09642aaf" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_3/imgs/img_in_chart_box_449_105_769_344.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A09Z%2F-1%2F%2Fa0cf822074b7f067202dfb42a824e0f8016ad07e1a0bb02b5aad6e9340d33bfd" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_3/imgs/img_in_chart_box_785_105_1117_344.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A09Z%2F-1%2F%2F3dc781c0b55f4aabf3d5bab24f79b32b52fe96e3c54c84ea9a06acb4e331b0fa" alt="Image" width="27%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c)</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 6. Energy management results of 5G BS energy storage in industrial area: (a) The proposed algorithm; (b) MDRL; (c) AoI-FLC.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_3/imgs/img_in_chart_box_108_427_437_667.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A09Z%2F-1%2F%2F8037edb4f67f79865c121a9a5642a47eb0fab577f387ca1733650be591a48d3b" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_3/imgs/img_in_chart_box_439_427_764_670.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A10Z%2F-1%2F%2Fdef61dc61ae1b376fac4cc6c92432babc6a02f12003b1ff8eca31310f29ba962" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_3/imgs/img_in_chart_box_777_426_1113_668.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A10Z%2F-1%2F%2Ff833959bec62be351fb4fda04f47f3d1f815edc64568ed5d107a855099700293" alt="Image" width="27%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c)</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 7. Energy management results of 5G BS energy storage in commercial area: (a) The proposed algorithm; (b) MDRL; (c) AoI-FLC.</div> </div>


Fig. 4(a) shows the global loss function versus iterations. When t = 200, compared with MDRL and AoI-FLC, the proposed algorithm reduces the global loss function by 36.01% and 11.16%. The reason is that the proposed algorithm can increase training batch size and eliminate PER with the assistance of precious empirical estimates of channel gain and EMI power provided by ULAoI-DT.

Fig. 4(b) shows global loss function versus  $ \zeta_{max}^{AoI} $. As  $ \zeta_{max}^{AoI} $ increases, the global loss functions of the proposed algorithm and AoI-FLC decrease firstly and then increase. The reason is that with the increase of  $ \zeta_{max}^{AoI} $, the proposed algorithm and AoI-FLC put more emphasis on reducing the global loss function. However, an excessive large AoI will lead to large DT inconsistency and information estimation deviation, thereby resulting in global loss function increasing. The global loss function achieved by MDRL remains unchanged versus  $ \zeta_{max}^{AoI} $ since MDRL does not take ULAoI constraint into consideration and merely focuses on minimizing global loss function.

Fig. 4(c) shows global loss function versus  $ E_{m,max} $. As  $ E_{m,max} $ increases, the global loss functions achieved by the proposed algorithm, MDRL, and AoI-FLC decrease and then reach floors. The reason is that as  $ E_{m,max} $ increases, devices have more energy budget to reduce local loss function by increasing training batch size. When  $ E_{m,max} $ increases to a certain extent, channel quality and ULAoI constraints will become the new bottleneck of global loss function reduction.

Figs. 5(a)-(c) demonstrate extreme event occurrence probability  $ \operatorname{Pr}\left(\zeta_m(t) > \zeta_{max}^{AoI}\right) $ as well as CCDFs of  $ K_m(t) $ and  $ Z_m(t) $. The CCDFs of  $ K_m(t) $ and  $ Z_m(t) $ describe the probabilities that  $ K_m(t) $ and  $ Z_m(t) $ exceed predefined threshold values, which reflect the ULAoI guarantee capability. When  $ t = 200 $, compared with AoI-FLC and MDRL, the proposed algorithm satisfies the extreme event occurrence probability constraint and reduces the probability by 73.91% and 84.54%, respectively. When CCDF equals to 0.01, the proposed algorithm outperforms MDRL and AoI-FLC by 82.11% and 54.85% in  $ K_m(t) $, and 97.34% and 84.52% in  $ Z_m(t) $. Numerical results verify that the proposed algorithm can efficiently eliminate extreme event occurrence and relieve long-tail distribution of AoI due to the ULAoI guarantee.

Figs. 6-8 show the energy management results of 5G BS energy storage in industrial, commercial, and residential areas, respectively. It can be seen that 5G BSs in each area purchase energy from 0:00 to 8:00 to save power purchase cost through valley load tariff and provide valley filling auxiliary service simultaneously. However, 5G BSs in industrial area sell energy mainly from 18:00-21:00 while those in residential area sell energy from 9:00-11:00. The reason comes from the different peak load time in these two areas. The complementarity of peak load time can be further reaped to optimize distribution grid energy management, relieve daily load fluctuation, and reduce cumulative operation cost of 5G BSs.

Numerical results in Figs. 6-8 verify that ULAol-DT can achieve superior performances in peak cutting and valley filling as well as cumulative operation cost saving. Taking residential area as an example, compared with MDRL and AoI-FLC, ULAol-DT reduces load curve fluctuation by 20% and 46.66%, and reduces cumulative operation cost by 1.7% and 5.7%, respectively. The reason is that the proposed algorithm learns the optimal scheduling strategy of device,

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_4/imgs/img_in_chart_box_110_104_434_342.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A11Z%2F-1%2F%2Fe916d99bb08aea5c07406a678c60c70ba4d2924b9524de7c982961bedc892cae" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(a)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_4/imgs/img_in_chart_box_445_105_767_343.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A11Z%2F-1%2F%2F38de400fcecada589473fffd80576f3bd5c160312b5c91a2c7c70ad319381ce5" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(b)</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//e7c8b45a-cd91-48e3-9cd3-65dbfbbb505f/markdown_4/imgs/img_in_chart_box_781_105_1111_342.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A11Z%2F-1%2F%2Feaf662ee8b022f151159b70b3aff640055e65fa92cdc7da9062a13b4521ee410" alt="Image" width="26%" /></div>


<div style="text-align: center;"><div style="text-align: center;">(c)</div> </div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 8. Energy management results of 5G BS energy storage in residential area: (a) The proposed algorithm; (b) MDRL; (c) AoI-FLC.</div> </div>


training batching size and channel with DT assistance and ULAoI awareness, which facilitates global loss function reduction and energy management precision improvement.

In this paper, we addressed the problem of ULAoI-DT-assisted resource allocation for distribution grid energy management. We realize reliable ULAoI guarantee through sensing-communication-control integration. Simulation results demonstrate that the consideration of ULAoI constraints achieves better performances on extreme event occurrence avoidance and model training precision. Compared with MDRL and AoI-FLC, the proposed algorithm reduces AoI bound violation probability by 84.54% and 73.91%, and reduces global loss function by 36.01% and 11.16%. We further validate our work in an energy management case of 200 5G BSs located at industrial, commercial, and residential areas. Under fluctuating load, PV output, and TOU price, the proposed algorithm outperforms MDRL and AoI-FLC by 1.7% and 5.7% in load curve fluctuation reduction, and 20% and 46.66% in cumulative operation cost saving. In the future, we will investigate ULAoI-DT-assisted resource allocation for electricity-carbon integrated grid energy management.

## VI. Conclusion

## REFERENCES

[1] X. Li, L. Wang, N. Yan, and R. Ma, “Cooperative dispatch of distributed energy storage in distribution network with PV generation systems,” IEEE Trans. Appl. Supercond., vol. 31, no. 8, pp. 1–4, Nov. 2021.

[2] H. Liao et al., “Adaptive learning-based delay-sensitive and secure edge-end collaboration for multi-mode low-carbon power IoT,” China Commun., vol. 19, no. 7, pp. 324–336, Jul. 2022.

[3] X. Wang, M. Umehira, M. Akimoto, B. Han, and H. Zhou, “Green spectrum sharing framework in B5G era by exploiting crowdsensing,” IEEE Trans. Green Commun. Netw., vol. 7, no. 2, pp. 916–927, Jun. 2023.

[4] Z. Yang, Y. Fang, G. Han, and K. M. S. Huq, “Spatially coupled protopgraph LDPC-coded hierarchical modulated BICM-ID systems: A promising transmission technique for 6G-enabled Internet of Things,” IEEE Internet Things J., vol. 8, no. 7, pp. 5149–5163, Apr. 2021.

[5] Z. Zhou et al., “Secure and latency-aware digital twin assisted resource scheduling for 5G edge computing-empowered distribution grids,” IEEE Trans. Ind. Informat., vol. 18, no. 7, pp. 4933–4943, Jul. 2022.

[6] H. Yang, J. Zhao, Z. Xiong, K.-Y. Lam, S. Sun, and L. Xiao, “Privacy-preserving federated learning for UAV-enabled networks: Learning-based joint scheduling and resource management,” IEEE J. Sel. Areas Commun., vol. 39, no. 10, pp. 3144–3159, Oct. 2021.

[7] W. Zhou, H. Zhou, X. Cui, X. Wang, X. Wang, and Z. Liu, "Roland: Robust in-band parallel communication for magnetic MIMO wireless power transfer system," in Proc. IEEE Conf. Comput. Commun. (IEEE INFOCOM), May 2023, pp. 17–20.

[8] W. Sun, N. Xu, L. Wang, H. Zhang, and Y. Zhang, "Dynamic digital twin and federated learning with incentives for air-ground networks," IEEE Trans. Netw. Sci. Eng., vol. 9, no. 1, pp. 321–333, Jan. 2022.

[9] F. Arraño-Vargas and G. Konstantinou, "Modular design and real-time simulators toward power system digital twins implementation," IEEE Trans. Ind. Informat., vol. 19, no. 1, pp. 52–61, Jan. 2023.

[10] R. Talak, S. Karaman, and E. Modiano, “Improving age of information in wireless networks with perfect channel state information,” IEEE/ACM Trans. Netw., vol. 28, no. 4, pp. 1765–1778, Aug. 2020.

[11] Y. Xiao et al., “Reinforcement learning based energy-efficient collaborative inference for mobile edge computing,” IEEE Trans. Commun., vol. 71, no. 2, pp. 864–876, Feb. 2023.

[12] Y. Gao, X. Liu, J. Li, Z. Fang, X. Jiang, and K. M. S. Huq, "LFT-Net: Local feature transformer network for point clouds analysis," IEEE Trans. Intell. Transp. Syst., vol. 24, no. 2, pp. 2158–2168, Feb. 2023.

[13] Y. Dai and Y. Zhang, “Adaptive digital twin for vehicular edge computing and networks,” J. Commun. Inf. Netw., vol. 7, no. 1, pp. 48–59, Mar. 2022.

[14] H. Hu, K. Xiong, G. Qu, Q. Ni, P. Fan, and K. B. Letaief, "AoI-minimal trajectory planning and data collection in UAV-assisted wireless powered IoT networks," IEEE Internet Things J., vol. 8, no. 2, pp. 1211–1223, Jan. 2021.

[15] Z. Jiang, B. Krishnamachari, X. Zheng, S. Zhou, and Z. Niu, “Timely status update in wireless uplinks: Analytical solutions with asymptotic optimality,” IEEE Internet Things J., vol. 6, no. 2, pp. 3885–3898, Apr. 2019.

[16] C. Pan et al., “Asynchronous federated deep reinforcement learning-based URLLC-aware computation offloading in space-assisted vehicular networks,” IEEE Trans. Intell. Transp. Syst., vol. 24, no. 7, pp. 7377–7389, Jul. 2023.

[17] S. Kurma, P. K. Sharma, K. Singh, S. Mumtaz, and C.-P. Li, "URLLC-based cooperative industrial IoT networks with nonlinear energy harvesting," IEEE Trans. Ind. Informat., vol. 19, no. 2, pp. 2078–2088, Feb. 2023.

[18] Z. Zhou et al., “Learning-based URLLC-aware task offloading for Internet of Health Things,” IEEE J. Sel. Areas Commun., vol. 39, no. 2, pp. 396–410, Feb. 2021.

[19] C. Wang, X. Yu, L. Xu, and W. Wang, “Energy efficient task scheduling based on traffic mapping in heterogeneous mobile edge computing: A green IoT perspective,” IEEE Trans. Green Commun. Netw., vol. 7, no. 2, pp. 972–982, Jun. 2023.

[20] Y. Zhang et al., “Robust resource allocation for lightweight secure transmission in multicarrier NOMA-assisted full duplex IoT networks,” IEEE Internet Things J., vol. 9, no. 9, pp. 6443–6457, May 2022.

[21] H. Liao et al., “Learning-based context-aware resource allocation for edge-computing-empowered industrial IoT,” IEEE Internet Things J., vol. 7, no. 5, pp. 4260–4277, May 2020.

[22] M. J. Neely, Stochastic Network Optimization With Application to Communication and Queueing Systems. San Rafael, CA, USA: Morgan and Claypool, 2010.

[23] C. Wang, X. Yu, L. Xu, Z. Wang, and W. Wang, “Multimodal semantic communication accelerated bidirectional caching for 6G MEC,” Future Gener. Comput. Syst., vol. 140, pp. 225–237, Mar. 2023.

[24] B. Zhu, K. Chi, J. Liu, K. Yu, and S. Mumtaz, “Efficient offloading for minimizing task computation delay of NOMA-based multiaccess edge computing,” IEEE Trans. Commun., vol. 70, no. 5, pp. 3186–3203, May 2022.

[25] L. Jia et al., “Social-aware learning-based online energy scheduling for 5G integrated smart distribution power grid,” IEEE Trans. Computat. Social Syst., early access, Sep. 8, 2022, doi: 10.1109/TCSS.2022.3198684.

[26] Y. Wang, Y. Zheng, H. Xue, and Y. Mi, “Optimal dispatch of mobile energy storage for peak load shifting based on enhanced firework algorithm,” Automat. Electr. Power Syst., vol. 45, no. 5, pp. 48–56, Mar. 2021.

[27] A. Mahmood, Y. Hong, M. K. Ehsan, and S. Mumtaz, “Optimal resource allocation and task segmentation in IoT enabled mobile edge cloud,” IEEE Trans. Veh. Technol., vol. 70, no. 12, pp. 13294–13303, Dec. 2021.

[28] X. Ma, Z. Liu, Y. Wang, and X. Feng, “Research on photovoltaic absorption capacity of 5G base station considering communication load migration and energy storage dynamic backup,” Trans. Electr. Technol., vol. 99, pp. 1–15, Sep. 2022.

[29] Y. Lu, X. Huang, K. Zhang, S. Maharjan, and Y. Zhang, “Low-latency federated learning and blockchain for edge association in digital twin empowered 6G networks,” IEEE Trans. Ind. Informat., vol. 17, no. 7, pp. 5098–5107, Jul. 2021.

[30] X. Liu, X. Qin, H. Chen, Y. Liu, B. Liu, and P. Zhang, "Age-aware communication strategy in federated learning with energy harvesting devices," in Proc. IEEE/CIC Int. Conf. Commun. China (ICCC), Jul. 2021, pp. 358–363.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//692096fb-1e6b-415f-802c-6f4511e8b444/markdown_0/imgs/img_in_image_box_96_591_241_772.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A25Z%2F-1%2F%2F63b9f583d2c20be0997790d0ca033317622246acdf5f5fda46b6668731bfc00b" alt="Image" width="11%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Haijun Liao (Student Member, IEEE) received the B.Eng. degree in smart grid information engineering from North China Electric Power University, Beijing, China, in 2019, where she is currently pursuing the Ph.D. degree in electrical engineering with the School of Electrical and Electronic Engineering. Her research interests include cloud-edge-end collaboration in smart grid communications and the Internet of Things. She was a recipient of the IEEE IWCMC 2019 Best Paper Award, IEEE VTC-2020 Spring Best Student Paper Award, and IEEE CAMAD 2021 Best Paper Award.</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//692096fb-1e6b-415f-802c-6f4511e8b444/markdown_0/imgs/img_in_image_box_97_854_241_1039.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A25Z%2F-1%2F%2F40057a244c43185f55d762ec44967287e3dc67dfd225d29a61bbb6cf77b37c87" alt="Image" width="11%" /></div>


Zhenyu Zhou (Senior Member, IEEE) received the M.E. and Ph.D. degrees in international information and communication studies from Waseda University, Tokyo, Japan, in 2008 and 2011, respectively. From September 2012 to April 2019, he was an Associate Professor with the School of Electrical and Electronic Engineering, North China Electric Power University, Beijing, China, where he has been a Full Professor since April 2019. His research interests include resource allocation in device-to-device communications, machine-to-machine communications, smart grid communications, and the Internet of Things. He is a Senior Member of the Chinese Institute of Electronics and the China Institute of Communications. He was a recipient of the IET Premium Award in 2017, IEEE Globecom 2018 Best Paper Award, IEEE International Wireless Communications and Mobile Computing Conference 2019 Best Paper Award, and IEEE Communications Society Asia-Pacific Board Outstanding Young Researcher. He was an Associate Editor of IEEE INTERNET OF THINGS JOURNAL, IET Quantum Communication, IEEE ACCESS, and EURASIP Journal on Wireless Communications and Networking, and a Guest Editor of IEEE Communications Magazine, IEEE TRANSACTIONS ON INDUSTRIAL INFORMATICS, and Transactions on Emerging Telecommunications Technologies.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//692096fb-1e6b-415f-802c-6f4511e8b444/markdown_0/imgs/img_in_image_box_98_1317_241_1497.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A25Z%2F-1%2F%2Fdd1b538b4463c1344b70455ca3bcfb64b871a3352b0587544e12a5b00287fa81" alt="Image" width="11%" /></div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//692096fb-1e6b-415f-802c-6f4511e8b444/markdown_0/imgs/img_in_image_box_623_120_768_302.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A25Z%2F-1%2F%2F13bf91042416abac17c66b8176ee934d5fecee954789b40222437052f3ba76e8" alt="Image" width="11%" /></div>


Zehan Jia (Student Member, IEEE) received the B.Eng. and M.E. degrees in communication engineering from North China Electric Power University, Beijing, China, in 2020 and 2023, respectively. His research interests include smart grid communications, massive machine-type communications, and the power Internet of Things.

Yiling Shu received the B.Eng. degree in communication engineering from North China Electric Power University, Beijing, China, in 2022, where he is currently pursuing the M.E. degree in information and communication engineering.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//692096fb-1e6b-415f-802c-6f4511e8b444/markdown_0/imgs/img_in_image_box_624_334_768_516.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A25Z%2F-1%2F%2Ffca908c3aae37caa1c8616c7b6ae74dcf9b979e8b17a786de0e1df82115c2e55" alt="Image" width="11%" /></div>


Muhammad Tariq (Senior Member, IEEE) received the M.S. degree from Hanyang University, South Korea, through the HEC Scholar, and the Ph.D. degree from Waseda University, Japan, in 2012, through the Japanese Government (MEXT) Scholar. He completed his post-doctoral research with Princeton University as a Fulbright Scholar under the supervision of Prof. H. V. Poor in 2016. He was the Head of the Department of Electrical Engineering, FAST National University of Computer and Emerging Sciences (NUCES), Peshawar Campus, where he remained the Campus Director from 2018 to 2021. He is currently an Associate Professor with FAST NUCES, Islamabad Campus. He has authored/coauthored over 60 research articles having combined impact factor of more than 210. He received many awards for his work. He has coauthored a book on smart grids with leading researchers from Europe, China, Japan, and USA, which was published by John Wiley and Sons in 2015. He has presented his research work in various IEEE flagship conferences held around the world. He rendered his technical committee services in various IEEE flagship conferences and transactions. In 2017 and 2019, Chinese Government selected him twice as a High-End Foreign Expert through the International Cooperation Project funded by the State Administration of Foreign Experts Affairs China. He has delivered research talks as a guest/invited/keynote speaker at various forums and universities in Pakistan, China, Saudi Arabia, and USA.

Jonathan Rodriguez (Senior Member, IEEE) received the Ph.D. degree from the University of Surrey, U.K., in 2004. In 2005, he became a Researcher with Instituto de Telecomunicações, Portugal, and a Senior Researcher in 2008. Since 2017, he has been a Full Professor in mobile communications with The University of South Wales, U.K. He has served as a Project Coordinator for major international research projects (Eureka LOOP, FP7 C2POWER, and H2020-MSCA-SECRET), whilst acting as the Technical Manager for FP7 COGEU and FP7 SALUS. He is currently the Project Director of the PHYSEC Project funded under the NATO Science for PEACE and Security Program. He is the author of more than 600 published works on mobile communications and also serving as an Associate Editor for IEEE Access and IET Communications journal. His professional affiliations include C.Eng. (2013), FIET (2015), and FRSA (2022).

Valerio Frascolla (Member, IEEE) received the M.Sc. and Ph.D. degrees in electronic engineering. He is currently the Director of Research and Innovation with Intel, Munich. He has expertise in wireless systems architecture and protocols design, requirements management, standards bodies attendance, and project/program management. He is a mentor and a coach. He has been working in different roles with Ancona University, Comneon, Infineon, as a reviewer for the European Commission and an Evaluator of the Portuguese and the Romanian Science Foundations. He is in the advisory board of six research projects and contributed to other 17. He is the author of more than 70 publications. His main research interests include 5G and beyond system design, with a focus on spectrum management, AI, and edge technologies. He is a member of the Board of Directors of the BCVA Association. He serves as a reviewer for more than 30 journals. He has participated in the TPC of more than 80 conferences and has a track record as an organizer of special sessions, workshops, and panels at main international venues. He serves as the chair for several workgroups in European associations.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//692096fb-1e6b-415f-802c-6f4511e8b444/markdown_0/imgs/img_in_image_box_622_812_769_994.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A26Z%2F-1%2F%2F712bebac15af819f6afb80a13966e542e29bbea2a4f0a570db92c73abcf1f54a" alt="Image" width="12%" /></div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//692096fb-1e6b-415f-802c-6f4511e8b444/markdown_0/imgs/img_in_image_box_623_1148_768_1330.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A44%3A26Z%2F-1%2F%2Ff1bb1fcfd5ff089dddef40c6bbd0dd6a31e328df5f898174f5aa853b65f5f1eb" alt="Image" width="11%" /></div>


