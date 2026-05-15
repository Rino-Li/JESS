# Monitoring Correlated Sources: AoI-Based Scheduling is Nearly Optimal

Rudrapatna Vallabh Ramakanth $ ^{ID} $, Vishrant Tripathi $ ^{ID} $, Member, IEEE, and Eytan Modiano $ ^{ID} $, Fellow, IEEE

Abstract—We study the design of scheduling policies to minimize the monitoring error of a collection of correlated sources, where only one source can be observed at any given time. We model correlated sources as a discrete-time Wiener process, where the increments are multivariate normal random variables, with a general covariance matrix that captures the correlation structure between the sources. Under a Kalman filter-based optimal estimation framework, we show that the performance of all scheduling policies oblivious to instantaneous error can be lower and upper bounded by the weighted sum of Age of Information (AoI) across the sources for appropriately chosen weights. We use this insight to design scheduling policies that are only a constant factor away from optimality, and make the rather surprising observation that AoI-based scheduling that ignores correlation is sufficient to obtain performance guarantees. We also derive scaling results showing that the optimal error scales roughly as the square of the system's dimensionality, even with correlation. Finally, we provide simulation results to verify our claims.

Index Terms—Age-of-Information, monitoring, remote estimation, scheduling, wireless networks.

## I. INTRODUCTION

### A. Motivation

R EMOTE monitoring and estimation of physical processes have been receiving growing interest in the field of wireless networks. Timely estimation of physical processes and up-to-date knowledge of system state over capacity-limited communication channels is crucial in many applications such as sensing in IoT, control of robot swarms, communication between autonomous vehicles, environmental monitoring, search-and-rescue, and real-time surveillance. Fresh and up-to-date information regarding the system state is necessary for good monitoring and control performance in such tasks.

A common, yet powerful, way to model many physical processes is to use the linear time-invariant (LTI) system framework. A simplified version of the discrete LTI system is the Wiener process in discrete time. We primarily focus on multi-dimensional discrete-time Wiener process in this work. Let us denote the state of this physical process at time  $ t $ as  $ \mathbf{x}_t \in \mathbb{R}^M $, where  $ M $ is the number of sources (sensors) being monitored.

Most physical processes exhibit some form of correlation in their dynamics. For example, in the context of environment monitoring, the data collected by sensors measuring the temperature or humidity of a geographical location would be correlated. Hence, we assume that the M dimensional Wiener process evolves in a correlated manner. In particular, the increments of the Wiener process are assumed to be multi-variate normal random vectors with a general covariance matrix, that captures the correlation structure between the different sensors.

A common model for many processes is the discrete-time linear time-invariant (LTI) system model, where the system state  $ \mathbf{x}_t \in \mathbb{R}^M $ at time  $ t $ evolves as

Here, A denotes the system matrix that describes the time evolution of the system and  $ w_t $ denotes the random innovations in the process at time t, usually modeled as multivariate normal random variables that are i.i.d. across time. Note that an optimal scheduling and estimation strategy for the above model would provide insights on how to probe real-time information from complex systems in the real world. For example, consider monitoring a swarm of UAVs. The positions of UAVs in the swarm can be modeled as in (1). Due to wireless channel interference constraints, we can only probe information from one UAV at a time. It is of interest to understand how to optimally collect information from this complex system.

 $$ \mathbf{x}_{t+1}=A\mathbf{x}_{t}+\mathbf{w}_{t}. $$ 

However, in this work, we first look at a simplified version of this model where the system matrix A is set to the identity matrix I (Sections II–VI). This means that the processes of our interest evolve as Gaussian random walks

 $$ \mathbf{x}_{t+1}=\mathbf{x}_{t}+\mathbf{w}_{t}. $$ 

Most importantly, we assume that  $ \mathbf{w}_t \in \mathbb{R}^M $ is an i.i.d. multivariate normal random variable across time, i.e.  $ \mathbf{w}_t \sim \mathcal{N}(0, Q) $. Here  $ Q $ is the covariance matrix for the noise innovations. Choosing a non-diagonal  $ Q $ matrix allows us to model the correlation between the random walks. We extend our results (in Section VII) to processes where the system matrix  $ A $ is a general (non-identity) diagonal matrix.

In this work, we study a remote monitoring setting, where a monitor located at the base station is interested in tracking

the state of this M dimensional correlated Wiener process as accurately as possible; i.e., our goal is to minimize the time-average monitoring error. Due to bandwidth and interference constraints of the wireless channel, we assume that only one dimension of the state  $ x_t $ can be observed in any given time-slot. In other words, while there are M available sensors, one for each dimension of the process, the monitor can only observe one at any give time.

Solving this problem involves two tasks - estimation and scheduling. Estimation involves reconstructing an estimate  $ \hat{x}_{t} $ for the current state of the system based on all previously received status updates at the base station. Scheduling involves choosing the sensor that gets to transmit its state to the base station in each time-slot. Throughout this work, we will focus on the problem of designing centralized scheduling policies, where the base station decides which sensor to schedule at the beginning of each time slot. Thus, the base station makes the scheduling decision without knowledge to the instantaneous error or the current state of the process. We call this the oblivious scheduling setting.

The general problem of minimizing monitoring error requires the solution to a complicated joint optimization problem over the space of estimators and scheduling policies. However, we show in Section III that within the class of oblivious scheduling policies, the overall problem is separable, and estimation and scheduling can be solved independently of one another. Further, the optimal estimator design problem in this setting is well-studied in control literature. It involves the application of the Kalman filter approach for time-varying LTI systems. The more interesting problem, and the focus of our work, is the problem of designing an optimal scheduling policy given the optimal estimator.

Intuitively, a scheduling policy that prioritizes the collection of the "freshest" information from the sensors should work well for minimizing error. One way to characterize the information freshness of sensors is using the well-known Age of Information (AoI) metric [1]. In fact, we show that for correlated Gaussian sources, the monitoring error of any oblivious scheduling policy can be lower and upper bounded by the weighted sum of AoI of all the sensors, with appropriately chosen weights. These bounds hold on a per time slot and sample path basis, establishing a direct relationship between minimizing weighted-sum AoI and monitoring error, similar to the uncorrelated case. Using this insight, we design Max-Weight style policies based on AoI that have provable constant factor performance guarantees in terms of monitoring error performance for infinite time horizons. This is a surprising result since it suggests that at least for scheduling design, one can effectively ignore correlation and still get near-optimal performance.

### B. Prior Works

The connection between remote estimation and AoI has been well documented in prior works [2], [3], [4]. In fact, for a one-dimensional Wiener process, minimization of estimation error is equivalent to minimization of AoI, for policies which are oblivious to instantaneous error [5]. The same equivalence between monitoring error and weighted-sum AoI minimization appears for uncorrelated linear Gaussian random processes in [6]. In [7], [8], these ideas are extended to the monitoring of single and multiple uncorrelated Ornstein-Uhlenbeck processes respectively.

There has also been work on distributed scheduling algorithms for minimizing monitoring error. In [9], the authors develop an ALOHA-like scheduling strategy for monitoring uncorrelated discrete-time Wiener processes in both the oblivious and non-oblivious setting. They show that their proposed policies are asymptotically constant-factor optimal.

Works on wireless scheduling for timely estimation typically study only independent processes. The performance of monitoring correlated sources has not been explored thoroughly. Intuitively, correlation between sources can potentially allow us to get information about the system state by only measuring a few sources. This intuition motivates us to find scheduling policies that make the best use of bandwidth resources in order to minimize monitoring error by exploiting correlation. A toy example would be the monitoring of a discrete-time Wiener process with 10 sources. Let these sources be numbered from 1 to 10. If we assume pairs of sources  $ \{(1,2),(3,4),(5,6),(7,8),(9,10)\} $ to be perfectly correlated, then we get perfect system knowledge by only scheduling sensors 1,3,5,7 and 9. However, if the sources were only partially correlated, then intuitively, we would need to schedule each source as we cannot get away with sampling only a subset of these sources. In this work, we formalize this intuition via performance bounds.

Nevertheless, there has been some preliminary work on the remote monitoring of correlated sources. In particular, a simple probabilistic correlation model is considered in [10]. This simple model allows the authors to design scheduling policies with performance guarantees and provide scaling results that take correlation into account. In [11] and [12], the authors consider a network of cameras with overlapping fields-of-view and formulate an optimization problem based on AoI to study processing and scheduling in this correlated setting.

There has also been some preliminary work on remote monitoring of LTI systems in the control theory literature [13], [14], [15], [16], [17]. Scheduling of sensors for optimal error finite time horizon has been studied in [18], wherein the authors exploit the structure of the problem to reduce the search space of schedules without loss in optimality. In [13], the sensor scheduling problem for the infinite time horizon is shown to be computationally infeasible to solve exactly due its combinatorial nature. However, when there are only two sources, the authors of [14] find an explicit periodic scheduling policy which is optimal in the infinite time horizon. In [13], [19], the authors also show that periodic schedules can approximate the performance of any other schedule to arbitrary precision for the case of infinite time horizons, and hence the method developed in [18] can be used to produce a schedule arbitrarily close to optimal. Though the results of [18] help in reducing the space of schedules that needs to be searched, it is still computationally expensive to carry it out for a large sensor network.

To the best of our knowledge, this is the first work to establish the connection between AoI optimization and monitoring

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//d5fe1ec8-0fdc-4681-8552-4582a5db1440/markdown_2/imgs/img_in_image_box_81_130_567_432.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A55Z%2F-1%2F%2Fa5f3b900221bb5a2597541181b1282c5eeadc75e2395a87778a0b58c72e4754b" alt="Image" width="40%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 1. M sensors tracking M processes which are correlated. The central monitor can communicate with sensors one at a time, due to interference constraints.</div> </div>


error for the case of correlated sources - leading to insightful and low complexity scheduling policies with error performance guarantees.

### C. Outline

The rest of the paper is organized as follows. In Section II, we describe the system model and explicitly formulate the problem. In Section III, we discuss the optimality of the Kalman filter estimator when the scheduler is confined to oblivious policies. In Section IV, we develop upper and lower bounds for the estimation error of any oblivious scheduling policy in terms of a weighted sum of AoIs across all sensors. Using these bounds, we develop Max-Weight style policies in Section VI and provide constant factor performance guarantees. We further use these bounds to show that correlation does not lead to any order improvement in performance when compared to the non-correlated case in Section V. In Section VII, we extend our results to processes where the system matrix A is a general (non-identity) diagonal matrix. Finally, Section VIII provides simulation results that support our theoretical results.

## II. PROBLEM FORMULATION

### A. System Model

Consider M sensors communicating over a wireless channel to a central base station (Fig. 1). The base station is interested in keeping track of the state of the process at each sensor, with as little monitoring error as possible. Due to interference and bandwidth constraints, we assume that only one of these M sensors can communicate with the base station at any given time.

We assume that the dynamics of the process being monitored at each sensor are linear and time-invariant discrete time random walks with Gaussian increments (i.e., discrete-time Wiener process). More, specifically, the state of the ith process evolves as follows

 $$ x_{t+1}^{i}=x_{t}^{i}+w_{t}^{i}, $$ 

where,  $ i \in \{1, \ldots, M\} $ and  $ w_t^i $ is the zero mean Gaussian increment at time  $ t $ for the  $ i $th process.

The most important aspect in our model is the assumption that the increments across different sources are correlated. To model this correlation, we assume that the vector of increments  $ w_t $ is a zero-mean multivariate normal random variable with a covariance matrix that is possibly non-diagonal. If we aggregate the state evolution equations for all sources together in vector form, we obtain

 $$ \mathbf{x}_{t+1}=\mathbf{x}_{t}+\mathbf{w}_{t}, $$ 

where  $ w_t $ is a correlated multivariate normal random vector for any given time-slot, but independent and identically distributed across  $ t $. In other words,  $ \mathbf{w}_t \sim \mathcal{N}(0, Q) $,  $ \forall t \in \mathbb{N} $, and  $ \mathbf{w}_t \perp \mathbf{w}_s $,  $ \forall t \neq s $, where  $ Q $ is the covariance matrix of  $ \mathbf{w}_t $.

As discussed earlier, only one of the $M$ sensors can be requested to transmit state information in any given time-slot. Let $y_t \in \mathbb{R}$ denote the received sample at the monitor at time $t$. Suppose sensor $j$ transmitted its state information at time $t$. Then, we can write $y_t$ as follows

 $$ \boldsymbol{y}_{t}=\mathbf{c}_{t}^{T}\mathbf{x}_{t}, $$ 

where  $ \mathbf{c}_t = \mathbf{e}_j = [0, \ldots, 1, 0, \ldots, 0]^T $ and  $ \mathbf{e}_j $ is the  $ j $th standard basis vector in  $ \mathbb{R}^M $.

At each time-slot, the monitor uses an estimator  $ \eta_t(\cdot) $ to map all previously received information, i.e.  $ y_t, y_{t-1}, \ldots, y_0 $ to an estimate of the state  $ \mathbf{x}_t $, denoted by  $ \hat{\mathbf{x}}_t $.

 $$ \hat{\mathbf{x}}_{t}=\eta_{t}(y_{t},y_{t-1},\ldots,y_{0}). $$ 

We assume that the estimate  $ \hat{\mathbf{x}}_0 $ at time  $ t = 0 $ is known, with an error covariance matrix  $ P_0 = \mathbb{E}[(\mathbf{x}_0 - \hat{\mathbf{x}}_0)(\mathbf{x}_0 - \hat{\mathbf{x}}_0)^T] $. For example, if the state  $ \hat{\mathbf{x}}_0 = \mathbf{x}_0 $ is known exactly at time  $ t = 0 $, then  $ P_0 $ is the matrix with all zeroes.

### B. Setting up the Optimization Problem

In this work, our objective is to design a scheduling and estimation policy that minimizes the long-term time-average of the estimation error at the monitor. More formally, we want to solve the following optimization problem

 $$ \begin{aligned}\min_{\mathbf{c}_{t},\eta_{t},t\in\mathbb{N}}\quad&\lim_{T\rightarrow\infty}\frac{1}{T}\mathbb{E}\left[\sum_{t=1}^{T}||\mathbf{x}_{t}-\hat{\mathbf{x}}_{t}||_{2}^{2}\right.\\ s.t.\quad&\mathbf{x}_{t+1}=\mathbf{x}_{t}+\mathbf{w}_{t},\forall t\\&y_{t}=\mathbf{c}_{t}^{T}\mathbf{x}_{t},\forall t\\&\mathbf{c}_{t}\in\{\mathbf{e}_{1},\ldots,\mathbf{e}_{M}\},\forall t\\&\hat{\mathbf{x}}_{t}=\eta_{t}(y_{t},\ldots,y_{0}),\forall t.\end{aligned} $$ 

Here, the sequence  $ \{\mathbf{c}_t\}_{t=0}^\infty $ controls which sensor gets to transmit in each time slot and hence describes the scheduling policy. The sequence  $ \{\eta_t\}_{t=0}^\infty $ describes the estimation policy for  $ \hat{\mathbf{x}}_t $.

Let  $ \pi(t) \in \{1, \ldots, M\} $ denote the index of the sensor scheduled at time  $ t $. For a given scheduling  $ \pi $, it is well established $ ^{1} $

that the optimal estimator for (7) is the Minimum Mean Square Error (MMSE) estimator, which is given as

 $$ \hat{\mathbf{x}}_{t}=\mathbb{E}[\mathbf{x}_{t}|y_{t},y_{t-1},\ldots,y_{0}]=\mathbb{E}[\mathbf{x}_{t}|x_{t}^{\pi(t)},x_{t-1}^{\pi(t-1)},\ldots,x_{0}^{\pi(0)}]. $$ 

## III. Kalman Filter: The Optimal Estimator

In general, (7) requires searching over the joint space of all causal scheduling and estimation policies, which suggests that an exact solution to the problem is intractable [21]. However, we will establish that for a reasonable class of scheduling policies, the joint optimization problem is separable into estimation and scheduling problems. Further, the optimal estimator in (8) can be obtained using the well-known Kalman filter algorithm.

To start, we note that causal scheduling policies can be categorized into two classes:

1) Oblivious policies: The scheduling decision at time t can only be a function of previous scheduling decisions  $ \mathbf{c}_{0}, \ldots, \mathbf{c}_{t-1} $ and previously received updates  $ y_{0}, \ldots, y_{t-1} $.

2) Non-oblivious policies: The scheduling decision at time t can also be a function of the current state  $ \mathbf{x}_{t} $.

We are interested in the problem of centralized scheduling, where the base station decides which sensor to schedule at the beginning of each time slot. Since the base station makes the scheduling decision without access to the current state  $ x_{t} $ or the instantaneous errors at the sensors, throughout this work we will only consider oblivious and causal scheduling policies.

Next, we describe the optimal MMSE estimator for our problem. Note that our problem can be viewed as a linear dynamical system (with a system matrix equaling the identity matrix) and time-varying observation matrices  $ \mathbf{c}_{t} $. Given the sequence of observation matrices for a discrete time linear dynamical system with Gaussian noise, the MMSE can be obtained by running the Kalman filter algorithm [22], [23].

### A. Kalman Recursion

The Kalman filter computes the estimate of the state at time t in a recursive manner using the estimate at time t - 1 and the measurement at t. We describe the Kalman filter algorithm for our problem below.

For a sequence of scheduling decisions  $ c_{0}, \ldots, c_{t} $ and corresponding observations  $ y_{0}, \ldots, y_{t} $ the optimal MMSE estimate  $ \hat{x}_{t} $ at time t for problem (7) is given by

 $$ \hat{\mathbf{x}}_{t}=(I-K_{t}\mathbf{c}_{t}^{T})\hat{\mathbf{x}}_{t-1}+K_{t}y_{t}, $$ 

where  $ K_{t} $ is the Kalman gain matrix given by

 $$ K_{t}=\frac{P_{t}\mathbf{c}_{t}}{\mathbf{c}_{t}^{T}P_{t}\mathbf{c}_{t}}, $$ 

and the matrix  $ P_{t} $ satisfies the following recursion

 $$ P_{t+1}=P_{t}-\frac{P_{t}\mathbf{c}_{t}\mathbf{c}_{t}^{T}P_{t}}{\mathbf{c}_{t}^{T}P_{t}\mathbf{c}_{t}}+Q,\forall t. $$ 

The initial estimate  $ \hat{x}_{0} $ and the matrix  $ P_{0} $ are assumed to be known.

Given the MMSE estimate of the state at $t-1$, the probability distribution of the state at $t$ is known: it is a Gaussian distribution. This is because of the Gaussian nature of $\mathbf{w}_t$ and the linearity of the process. In other words, $\mathbf{x}_t$ conditioned on all the measurements until $t-1$ is a multivariate normal random variable of the form $\mathbf{x}_t \sim \mathcal{N}(\hat{\mathbf{x}}_{t-1}, P_{t-1})$. Intuitively, the next best MMSE estimate would be a weighted average of the current best MMSE estimate and the new measurement at time $t$. The Kalman filter algorithm gives us the optimal way to construct these weights.

Refer to Appendix A, available online for the detailed derivation of the recursions for problem (7).

Observe that the estimate at $t$ is a linear function of the estimate at time $t - 1$ and the observation made at time $t$. Further, note that the matrix $P_t$ in the Kalman recursion has a special property - it is the covariance matrix of the state estimate at time $t$ before the measurement at time $t$. Moreover, it is related to the covariance matrix of the random vector $\mathbf{x}_t - \hat{\mathbf{x}}_t$ as follows:

 $$ P_{t+1}=\mathbb{E}\left[\left(\mathbf{x}_{t}-\hat{\mathbf{x}}_{t}\right)\left(\mathbf{x}_{t}-\hat{\mathbf{x}}_{t}\right)^{T}\right]+Q. $$ 

From the above equation, we observe that the diagonal elements of the matrix  $ P_{t+1} - Q $ represent the expected squared error between the actual state and the estimate of the ith process at time t, i.e.

 $$ \mathbb{E}[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}]=(P_{t+1}-Q)_{i i}. $$ 

Thus, the expected monitoring error at time $t$, under a scheduling policy $\pi \in \Pi$, can be obtained by running the Kalman filter recursion for the same policy, i.e.

 $$ \begin{align*}\mathbb{E}_{\pi}\left[||\mathbf{x}_{t}-\hat{\mathbf{x}}_{t}||_{2}^{2}\right]&=\sum_{i=1}^{M}\mathbb{E}_{\pi}\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]\\&=\mathbb{E}_{\pi}[\mathbf{tr}\left(P_{t+1}\right)]-\mathbf{tr}(Q),\end{align*} $$ 

where  $ \Pi $ is the class of all oblivious scheduling policies. The expectation on the right-hand side indicates expectation over stochastic policies which allow randomness in scheduling.

### B. Decoupling of Estimation and Scheduling

From the discussions in the previous subsection, we can establish a helpful result that lets us decouple the estimation and scheduling problem.

Lemma 1: When restricted to oblivious policies, the estimation and scheduling problem in (7) can be decoupled.

Note that Lemma 1 requires the policy to be oblivious. This is because (8) depends on  $ \pi(t) $, and if  $ \pi(t) $ depended on instantaneous error (non-oblivious policy), the scheduling and estimation problems could be coupled. For example, consider a scheduling policy which schedules the sensor which has maximum instantaneous error, i.e.,  $ \pi(t) = \arg\max_i |x_t^i - \hat{x}_t^i| $ at time t. Then, at time t, we know that the instantaneous errors of all the other sensors is bounded, i.e.,  $ |x_t^i - \hat{x}_t^i| \leq |x_t^{\pi(t)} - \hat{x}_t^{\pi(t)}| $ for all i. The conditional expectation in (8) would exploit this information, hence coupling the scheduling decisions and the estimate  $ \hat{x}_t $. We now provide a simple proof for Lemma 1.

Proof: Considering only oblivious policies, the scheduling policy at t is independent of  $ \mathbf{x}_t - \hat{\mathbf{x}}_t $. It depends on the scheduling decisions and observations until  $ t - 1 $. In other words, the

scheduling decision  $ \pi(t) $ is fully determined at time t - 1. We know that the optimal estimate at time t is

 $$ \hat{\mathbf{x}}_{t}=\mathbb{E}[\mathbf{x}_{t}|x_{t}^{\pi(t)},x_{t-1}^{\pi(t-1)},x_{t-2}^{\pi(t-2)},\ldots,x_{0}^{\pi(0)}]. $$ 

Since $\pi(t)$ is decided before time $t$, the sequence $\{c_k\}_{k=0}^t$ becomes known before time $t$, at time $t-1$. Once the measurement sequence is known $a$ priori, the MMSE takes the form of the Kalman Filter. Since this is true for any time $t$, the optimal estimator for oblivious policies is the Kalman Filter.

Observe that from the orthogonality principle of the MMSE estimator, all the information that can be extracted about the process at time k = t from earlier measurements has been extracted by the MMSE estimator and encoded in  $ \hat{x}_{t-1} $ and  $ P_{t-1} $. So, even though oblivious policies can consider measurements until t - 1 to make the scheduling decision at t, there is no loss in optimality in not doing so. Observe that the recursion of  $ P_t $ as described in (11) does not depend on the realization of the measurements, but only the scheduling decisions  $ c_t $. From the decoupling argument in Lemma 1 and the discussion above, we obtain the following equivalent optimization problem. For the class of oblivious scheduling policies  $ \Pi $, the optimization problem (7) is equivalent to

 $$ \begin{aligned}\min_{\pi\in\Pi}\quad&\lim_{T\rightarrow\infty}\frac{1}{T}\sum_{t=1}^{T}\mathbb{E}[\mathbf{r}\left(P_{t}\right)]\\ s.t.\quad&P_{t+1}=P_{t}-\frac{P_{t}\mathbf{c}_{t}\mathbf{c}_{t}^{T}P_{t}}{\mathbf{c}_{t}^{T}P_{t}\mathbf{c}_{t}}+Q,\forall t,\\&\mathbf{c}_{t}\in\{\mathbf{e}_{1},\ldots,\mathbf{e}_{M}\},\forall t,\end{aligned} $$ 

where  $ \pi $ denotes a scheduling policy, that involves choosing  $ \mathbf{c}_t, \forall t \in \mathbb{N} $.

### B. Remarks on Scheduling Policies

The Kalman recursion causes the mean estimation error at t, i.e.,  $ \mathrm{tr}(P_t) $, to depend on the entire history of scheduling decisions until time  $ t^2 $ for the finite horizon (i.e., finite T) version of (16), the optimal schedule would be obtained from a dynamic program. However, this approach suffers from the curse of dimensionality, making it intractable to solve exactly for large T.

One would naturally think of a greedy policy, i.e., scheduling the sensor that minimizes  $ \mathrm{tr}(P_{t+1}) $ at each time step would be sufficiently close to optimal. However, we show via simulations in Section VIII that such a greedy policy is highly suboptimal due to its myopic nature.

It is also interesting to note that  $ P_{t} $ does not converge when t goes to infinity. This is because of the dynamics of  $ P_{t} $, or, the quantity  $ P_{t+1} - P_{t} $, does not converge in a normed sense over time.

Considering all the above factors, we tackle the problem in the next section by designing lower and upper bounds on the monitoring error under any oblivious scheduling policy using the AoIs of the sensors. This allows us to gain insight into the structure of the problem and propose efficient approximate solutions.

## IV. MONITORING ERROR AND AGE-OF-INFORMATION

In this section, we derive lower and upper bounds for the monitoring error of each sensor using its age-of-information (AoI). Throughout, we assume that the covariance matrix Q is invertible. This implies that Q must also be strictly positive definite, i.e.  $ Q \succ 0 $. The assumption is fairly general - it says that no sensor measurement can be viewed as a linear combination of other processes in the system. In other words, each of the M processes has some noise innovation that is novel to itself. We will study the special case when Q is non-invertible separately in Section V.

Let the age of information (AoI) of sensor i be denoted by  $ h_{i}(t) $. Then, the AoI of source i is defined as the time elapsed since the sensor i was last scheduled. It evolves as follows

 $$ h_{i}(t)=\begin{cases}h_{i}(t-1)+1,if\mathbf{c}_{t}\neq\mathbf{e}_{i}\\0,otherwise.\end{cases} $$ 

Further, let us denote the  $ ij^{th} $ element of the error covariance matrix  $ P_{t} $ as  $ p_{ij}(t) $, and the  $ ij^{th} $ element of the noise increment covariance matrix Q as  $ q_{ij} $. Recall from our discussion in Section III-A that the expected error in monitoring the ith process is related to the ith diagonal element of  $ P_{t+1} $, i.e.

 $$ \begin{array}{r}{\mathbb{E}\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]=p_{i i}(t+1)-q_{i i}.}\end{array} $$ 

We will use this relationship between the monitoring error and elements of  $ P_t $ to upper bound the estimation error for each process with its weighted AoI. If we can successfully bound  $ p_{ii}(t) $, then we can bound the estimation error of the  $ i^{th} $ process.

### A. Bounds on Monitoring Error

Theorem 1: The estimation error for process i under a scheduling policy  $ \pi $, can be upper bounded using the AoI of the same process under the same scheduling policy as follows

 $$ \mathbb{E}_{\pi}\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]\leq q_{i i}\mathbb{E}_{\pi}[h_{i}^{\pi}(t)]. $$ 

Here  $ q_{ii} $ is the ith diagonal element of the matrix Q, and hence the noise variance of the  $ i^{th} $ process.

Proof: When sensor i is scheduled, its error goes down to zero. For every subsequent time slot in which it is not scheduled, its expected error can grow by at most  $ q_{ii} $, which is the variance of the noise increment to process i. If there were other processes correlated with the ith process, then its expected error would have grown by something smaller than  $ q_{ii} $, since the base station would have received partial information about process i when it received an update from a correlated sensor. Ignoring this reduction due to correlation, the expected error just grows as the AoI of the ith process (multiplied by the noise variance). The details are provided in Appendix B, available online.

Note that we derived our upper bound by comparing the correlated case to the uncorrelated setting. Essentially, this upper bound tells us that the monitoring error of the  $ i^{th} $ source with

correlation is no worse than when there is no correlation, a rather intuitive result.

We next establish Theorem 2, which states that the monitoring error of the  $ i^{th} $ sensor under any scheduling policy can be lower bounded by the product of the age of the  $ i^{th} $ sensor and an appropriate weight.

Theorem 2: The estimation error for process i under a scheduling policy  $ \pi $, can be lower bounded using the AoI of the same process under the same scheduling policy as follows

 $$ \begin{array}{r}{\mathbb{E}_{\pi}\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]\geq(q_{i i}-\mathbf{q}_{i}^{T}Q_{-i}^{-1}\mathbf{q}_{i})\mathbb{E}_{\pi}[h_{i}^{\pi}(t)]\triangleq\tilde{q}_{i i}\mathbb{E}_{\pi}[h_{i}^{\pi}(t)].}\end{array} $$ 

Here  $ q_{ii} $ is ith diagonal element of the matrix Q i.e. the noise variance of the  $ i^{th} $ process,  $ q_{i} $ is the covariance of the noise of the  $ i^{th} $ process with the other processes, and  $ Q_{-i} $ is the noise covariance submatrix of the other processes.

Proof: To prove the lower bound, we calculate an upper bound for the maximum possible reduction in expected error due to an update being received from sources other than i, in time-slots when i is not scheduled. We do this by optimizing over the space of linear combinations of all sources other than i and finding a linear combination that provides the maximum information regarding i. Of course, such a linear combination cannot actually be scheduled since we can only observe one dimension at a time. However, this leads to a lower bound since it overestimates the benefit due to correlation. The detailed proof of theorem 2 can be found in Appendix C, available online.

Since $Q$ is positive definite, we know that $q_{ii} > 0$, $\forall i$ and $\bar{q}_{ii} = q_{ii} - \mathbf{q}_{i}^{T} Q^{-1} \mathbf{q}_{i} > 0$ from the properties of positive definite matrices and their Schur complements [24]. Thus, the lower bound derived above leads to a meaningful and non-trivial bound. It says that despite the presence of correlation, the expected error for any sensor under any oblivious policy is lower bounded by its corresponding weighted AoI. Thus, the expected error always lies between two weighted AoIs. In Section VI, we will use this insight to design scheduling policies with constant factor optimality guarantees.

### A. Discussion on Developed Bounds

Note that in (19), the upper bound for source i is the one-step variance of process i times the age of sensor i. Whereas in (20), the weighting factor of the AoI of sensor i is the maximum reduction in variance due to the correlation of source i with the other sources subtracted from one-step variance of process i itself. At a high level, while the upper bound is overly pessimistic regarding the benefits of correlation, the lower bound is overly optimistic. Moreover, in the special case when Q is diagonal, i.e. the processes are uncorrelated, the two bounds match.

Fig. 2 demonstrates how the upper and lower bounds look for a setting with highly correlated sensors. Observe that the expected error process is fairly close to the lower bound obtained from Theorem 2. But the lower bound is not achievable in general, because the “maximum correlation” in a one-step update is overly optimistic given our communication constraints. Further, note that the true monitoring error is random, and oscillates

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa4c4a73-f64b-4bf8-966a-e02210293436/markdown_0/imgs/img_in_chart_box_614_138_1104_381.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A53Z%2F-1%2F%2F7ce98aae1cd0262501b6b319112a2e13626cdbfbb349e5a592cda0fb79597f51" alt="Image" width="41%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 2. Upper and lower bounds demonstrated for M = 20 sensors. The scheduling process is the optimal stationary randomized schedule [25]. The Q matrix represents a highly correlated setting, where the diagonal elements are  $ q_{ii} = 1 $, and the non-diagonal elements are  $ q_{ij} = 0.8 $.</div> </div>


around the expected error process. Throughout this work, we will focus on minimizing the expected error.

It is easy to verify that both the bounds are tight when Q is diagonal. If sensor i is uncorrelated with other sensors, then  $ \mathbf{q}_i = 0 $, and  $ q_{ii}' = q_{ii} $. Consequently, we have

 $$ \mathbb{E}_{\pi}[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}]=q_{i i}\mathbb{E}_{\pi}[h_{i}^{\pi}(t)]. $$ 

## V. Scaling of Optimal Monitoring Error

In this section, we show that the estimation error of the optimal scheduling scheme for correlated sources is of the order of the square of the number of linearly independent processes being monitored.

### A. The Invertible Case

Theorem 3: For an invertible covariance matrix Q, the monitoring error achieved by the optimal scheduling policy  $ \pi^{*} $ which minimizes (16) satisfies

 $$ \frac{1}{2}\left(\sum_{i=1}^{M}\sqrt{\tilde{q}_{ii}}\right)^{2}-\frac{1}{2}\sum_{i=1}^{M}\tilde{q}_{ii}\leq P_{OPT}\leq\left(\sum_{i=1}^{M}\sqrt{q_{ii}}\right)^{2}-\sum_{i=1}^{M}q_{ii}. $$ 

Here  $ P_{OPT} $ is the monitoring error under the policy  $ \pi^{*} $.

Theorem 3 tells us that the monitoring error of the optimal schedule for the case of invertible Q matrices roughly scales as  $ M^{2} $ (whenever  $ q_{ii} $ and  $ \tilde{q}_{ii} $ are independent of M). When  $ \text{rank}(Q) = M $, we can use the results of Theorems 1 and 2 to bound performance of the optimal scheduling policy.

Proof: The proof involves putting together the upper and lower bounds derived in Section IV and utilizing bounds on weighted-sum AoI developed in [25]. The detailed analysis can be found in Appendix D, available online.

### B. The Non-Invertible Case

Now, we bound the performance of optimal policies when some sources are linearly dependent on other sources. We prove a rather intuitive result: the monitoring error of the optimal schedule roughly scales as the square of the dimensionality of the random processes.

Theorem 4: Given a covariance matrix Q with rank L < M, the optimal scheduling policy  $ \pi^{*} $ which minimizes (16) achieves

 $$ \begin{aligned}&\frac{L(L+1)}{2}\lambda_{L}(Q^{\prime})-\mathrm{tr}(Q)\leq P_{OPT}\\&\leq c\left(\left(\sum_{i=1}^{L}\sqrt{q_{ii}^{\prime}}\right)^{2}-\sum_{i=1}^{L}q_{ii}^{\prime}\right)\\ \end{aligned} $$ 

where  $ Q' $ is a rank  $ L $ submatrix contained in  $ Q $,  $ P_{OPT} $ is the estimation error of the policy  $ \pi^* $, and  $ \lambda_L(Q') $ is the  $ L^{th} $-largest eigenvalue of the matrix  $ Q' $, i.e. the smallest eigenvalue of  $ Q' $.

Proof: The proof for this result involves three key steps. First, we lower bound the optimal monitoring error under a given co-variance matrix Q by considering a relaxation of the scheduling problem, in which the scheduler is allowed to schedule using  $ \mathbf{c}_t \in \mathbb{R}^M $ instead of  $ \mathbf{c}_t \in \{\mathbf{e}_1, \ldots, \mathbf{e}_M\} $. Second, we show that the relaxed problem can then be converted to an equivalent full-rank relaxed problem involving the monitoring of only L sensors, instead of the original M. Finally, we show that the monitoring error for the full-rank relaxed problem involving L sensors scales as  $ O(L^2) $. The detailed proof can be found in the Appendix E, available online.

Even though the inequality (22) looks rather complicated, it is intuitive for most low-rank covariance matrices. Consider a family of covariance matrices where the non-zero eigenvalues are not too skewed, i.e., they are close to each other in magnitude. In this case, Theorem 4 states that the optimal time average monitoring error scales roughly as  $ L^{2} $. Essentially, access to  $ L \leq M $ sensors (of which M - L are linear combinations of the other sensors) will not give any order improvement in error performance. This scaling is similar to the result we obtained for the invertible case.

## VI. DESIGN OF SCHEDULING POLICIES

In this section, we use the bounds derived in Section IV to propose Max-Weight style scheduling policies to minimize error with performance guarantees. We also establish that AoI is a reasonable metric for error minimization even in correlated settings. Max-Weight style policies arise from the greedy one-step minimization of a well-chosen Lyapunov function. In the following subsections, we propose two Lyapunov functions and derive policies from the greedy minimization of their one-time-slot drift.

### A. Maximum Expected Error (MEE) Policy

In this section, we develop a scheduling policy that loosely schedules the sensor that has accumulated the maximum expected error until time t. Recall from Section III that our original optimization problem (7) is equivalent to the reformulated problem (16). The objective function in (16) is the time average of the quantity  $ \mathrm{tr}(P_t) $. To optimize this quantity, we consider the following Lyapunov function

 $$ L(t)\triangleq\sum_{i=1}^{M}\frac{p_{ii}(t)}{\sqrt{q_{ii}}}. $$ 

Note that the above Lyapunov function is a weighted sum of the expected errors of each process (before measurement).

Intuitively, in order to minimize the time average of  $ \mathrm{tr}(P_t) $, we would want  $ L(t) $ to be “small” at all times. We define the Lyapunov drift under a policy  $ \pi $ as  $ \Delta_{\pi}(t) := L(t + 1) - L(t) $. We define the state of the network at time  $ t $ to be the covariance matrix  $ P_t $. Notice that the expected Lyapunov drift, given the network state at time  $ t $, is

 $$ \begin{align*}\mathbb{E}[\Delta_{\pi}|P_{t}]&=\mathbb{E}[L(t+1)-L(t)|P_{t}]\\&=\sum_{i=1}^{M}\frac{\mathbb{E}\left[p_{ii}(t+1)-p_{ii}(t)|P_{t}\right]}{\sqrt{q_{ii}}}.\end{align*} $$ 

Using the Kalman recursion, we can upper bound the drift in each time-slot as follows

 $$ \begin{align*}&\mathbb{E}[\Delta_{\pi}(t)|P_{t}]\\&=\sum_{i=1}^{M}\frac{1}{\sqrt{q_{ii}}}\mathbb{E}\left[q_{ii}-\sum_{l=1}^{M}\frac{p_{il}^{2}(t)}{p_{ll}(t)}u_{l}^{\pi}(t)\bigg|P_{t}\right]\\&=\sum_{i=1}^{M}\sqrt{q_{ii}}-\sum_{i=1}^{M}\sum_{l=1}^{M}\frac{1}{\sqrt{q_{ii}}}\mathbb{E}\left[\frac{p_{il}^{2}(t)}{p_{ll}(t)}u_{l}^{\pi}(t)\bigg|P_{t}\right]\\&\leq\sum_{i=1}^{M}\sqrt{q_{ii}}-\sum_{i=1}^{M}\frac{p_{ii}(t)}{\sqrt{q_{ii}}}\mathbb{E}[u_{i}^{\pi}(t)|P_{t}],\end{align*} $$ 

where the last inequality is obtained by only considering the terms when $l = i$ in the summation, as $p_{il}^{2}(t)/p_{ll}(t)$ is always non-negative. It turns out that the policy that greedily minimizes the upper bound of the above Lyapunov drift achieves certain performance guarantees. The upper bound (24) is minimized when

 $$ \boxed{\pi^{M E E}(t)=\underset{i}{\mathrm{a r g m a x}}\left(\frac{p_{i i}}{\sqrt{q_{i i}}}\right).} $$ 

We define this policy to be the Maximum Expected Error (MEE) Policy. We further define  $ P_{MEE} $ as the time average expected error when the MEE policy is employed, i.e.,

 $$ P_{MEE}\triangleq\lim_{T\rightarrow\infty}\frac{1}{T}\sum_{t=1}^{T}\mathbb{E}\left[\left|\left|\mathbf{x}_{t}-\hat{\mathbf{x}}_{t}\right|\right|_{2}^{2}\right] $$ 

for the MEE policy. We now provide the performance guarantee for this policy.

Theorem 5 (Performance guarantee for the MEE Policy): The maximum expected error (MEE) scheduling policy is a constant factor away from optimality. In particular,

 $$ \frac{P_{MEE}}{P_{OPT}}\leq2\frac{\left(\sum_{i=1}^{M}\sqrt{q_{ii}}\right)^{2}-\sum_{i=1}^{M}q_{ii}}{\left(\sum_{i=1}^{M}\sqrt{\tilde{q}_{ii}}\right)^{2}-\sum_{i=1}^{M}\tilde{q}_{ii}} $$ 

where  $ P_{OPT} $ is the optimal time average expected error over all oblivious scheduling policies, and  $ \tilde{q}_{ii} = q_{ii} - \mathbf{q}_i^T Q_{-i}^{-1} \mathbf{q}_i $ as described in the previous section.

Proof: The proof involves two parts. First, we upper bound  $ P_{MEE} $ by upper bounding the drift in every time-slot using the

stationary randomized policy proposed in [25]. To do so, we set the weights in the corresponding weighted-AoI problem to be the variances, i.e.  $ q_{ii} $. Second, we develop a lower bound for  $ P_{OPT} $ in Section V-A. Putting the two bounds together we get the result above. The detailed proof is deferred to Appendix F, available online for brevity.

### B. Maximum Weighted Age (MWA) Policy

In this section, we develop a scheduling policy that schedules the sensor that has accumulated the maximum weighted age until time t, and prove its performance guarantees. This policy ignores the effects of correlation for scheduling. Consider the Lyapunov function

 $$ L(t)\triangleq\sum_{i=1}^{M}\sqrt{q_{ii}}h_{i}(t-1). $$ 

The above Lyapunov function is a weighted sum of the ages of each process at time  $ t - 1 $, before the scheduling decision is made at time  $ t $. Intuitively, from the discussion in Chapter IV, in order to minimize the time average error, we would want the average age of all sources to be small and hence,  $ L(t) $ to be “small” at all times. The Lyapunov drift for policy  $ \pi $ is given as  $ \Delta_{\pi}(t) \triangleq L(t + 1) - L(t) $. We define the state of the network at time  $ t $ to be the age vector  $ \mathbf{h}_t = [h_1(t - 1), h_2(t - 1), \ldots, h_M(t - 1)] $. Using the evolution of AoI (17), we can calculate the expected drift as follows.

 $$ \begin{align*}\mathbb{E}[\Delta_{\pi}(t)|\mathbf{h}_{t}]&=\mathbb{E}[L(t+1)-L(t)|\mathbf{h}_{t}]\\&=\sum_{i=1}^{M}\sqrt{q_{ii}}\ \mathbb{E}\left[h_{i}(t)-h_{i}(t-1)|\mathbf{h}_{t}\right]\\&=\sum_{i=1}^{M}\sqrt{q_{ii}}\left(1-(h_{i}(t-1)+1)\mathbb{E}\left[u_{i}^{\pi}(t)|\mathbf{h}_{t}\right]\right).\end{align*} $$ 

where the last equality is obtained from the dynamics of the age of information with the scheduling constraint in place. Recall that  $ u_i(t) = 1 $ for only one value  $ i \in \{1, \ldots, M\} $, and  $ u_j(t) = 0 $ for  $ i \neq j $. Equation (29) is minimized when

 $$ \boxed{\pi^{M W A}(t)=\underset{i}{\operatorname{a r g m a x}}\left(\sqrt{q_{i i}}~h_{i}(t-1)\right).} $$ 

We define this policy to be the Maximum Weighted Age (MWA) Policy. We further define  $ P_{MWA} $ as the time average expected error when the MWA policy is employed, i.e.,

 $$ P_{M W A}\triangleq\lim_{T\rightarrow\infty}\frac{1}{T}\sum_{t=1}^{T}\mathbb{E}\left[||\mathbf{x}_{t}-\hat{\mathbf{x}}_{t}||_{2}^{2}\right]. $$ 

We now provide performance guarantees for the MWA policy.

Theorem 6 (Performance guarantee for the MWA Policy): The Maximum Weighted Age (MWA) scheduling policy is a constant factor away from optimality. In particular,

 $$ \frac{P_{MWA}}{P_{OPT}}\leq2\frac{\left(\sum_{i=1}^{M}\sqrt{q_{ii}}\right)^{2}-\sum_{i=1}^{M}q_{ii}}{\left(\sum_{i=1}^{M}\sqrt{\tilde{q}_{ii}}\right)^{2}-\sum_{i=1}^{M}\tilde{q}_{ii}} $$ 

where  $ P_{OPT} $ is the optimal time average expected error over all oblivious scheduling policies, and  $ \tilde{q}_{ii} = q_{ii} - \mathbf{q}_i^T Q_{-i}^{-1} \mathbf{q}_i $ as described in the previous section.

Proof: The proof is similar to that of Theorem 5. We create an upper bound using the stationary randomized policy for a corresponding weighted-AoI setting and use the lower bound derived in Section V-A. The detailed proof is deferred to Appendix G, available online for brevity.

The MWA policy ignores the off-diagonal elements of Q and only uses the diagonal elements, which is the variance of each process i. Thus, the MWA policy also ignores the correlation and treats the processes as uncorrelated for the purposes of scheduling. Despite this, it obtains the same performance guarantee as the MEE policy, which requires the scheduler to know the Kalman covariance matrices.

Note, however, that the performance guarantees for the MWA policy rely on running the Kalman filter recursion for estimation, which exploits the correlation between the processes to get the best quality estimates. While correlation does not play a critical role in scheduling, it does play a crucial role in improving the quality of estimation. In Section VIII, we study the performance of these algorithms empirically.

Another interesting observation is that when all the sensors are uncorrelated, then  $ \tilde{q}_{ii} = q_{ii} $ and both the MEE and MWA policy become factor 2 optimal. This is expected from the results of [26], as for the uncorrelated case, the problem defined in (16) becomes a weighted-sum of AoI minimization problem, for which the MWA policy is known to be a factor of 2 optimal [26].

## VII. EXTENSION TO ARBITRARY DIAGONAL A MATRICES

Finally, we extend the results developed in Sections IV, V, and VI to a more relaxed system model. Until now, we restricted ourselves to a discrete Wiener process with correlated noise. Henceforth, we generalize by letting A be any diagonal matrix in equation (1). General diagonal A (non-identity) matrices help us model exponential growth in  $ x_{t} $, with respect to time. In particular, we will deal with systems of the form

 $$ \begin{aligned}&\mathbf{x}_{t+1}=\begin{bmatrix}\\ &a_{11}&&&\\&&\ddots&\\&&&a_{MM}\\ &\end{bmatrix}\mathbf{x}_{t}+\mathbf{w}_{t},\\ \end{aligned} $$ 

where  $ w_t $ is an iid zero mean Gaussian random vector such that  $ \mathbb{E}[\mathbf{w}_t \mathbf{w}_t^T] = Q $. Like in the previous setting, only one of the  $ M $ sensors can be requested to transmit state information in any given time-slot. Let  $ y_t \in \mathbb{R} $ denote the received sample at the monitor at time  $ t $. Then,

 $$ \boldsymbol{y}_{t}=\mathbf{c}_{t}^{T}\mathbf{x}_{t}, $$ 

where  $ \mathbf{c}_t = \mathbf{e}_j = [0, \ldots, 1, 0, \ldots, 0]^T $ and  $ \mathbf{e}_j $ is the  $ j^{th} $ standard basis vector in  $ \mathbb{R}^M $.

### A. Monitoring Error and Age-of-Information

In this section, we perform analyses similar to that in Section IV to upper and lower bound the monitoring error in systems with diagonal A matrices with the respective AoI of each sensor. We will then use these bounds to develop heuristics for scheduling sensors. The intuition behind the developed bounds is straightforward and is very similar to the monitoring of a discrete Wiener process.

Theorem 7 (Extension of Theorem 1): The estimation error for process i, as described in (33), under a scheduling policy  $ \pi $, can be upper bounded using the AoI of the same process under the same scheduling policy as follows

 $$ \begin{array}{r}{\mathbb{E}_{\pi}\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]\leq\begin{cases}{q_{i i}\mathbb{E}_{\pi}[h_{i}^{\pi}(t)]}&{a_{i i}=1}\\ {q_{i i}\mathbb{E}_{\pi}\left[\frac{a_{i i}^{2h_{i}^{\pi}(t)}-1}{a_{i i}^{2}-1}\right]}&{a_{i i}>1}\\ \end{cases}.}\end{array} $$ 

Here  $ q_{ii} $ is the ith diagonal element of the matrix Q, and hence the noise variance of the  $ i^{th} $ process.

The proof can be found in Appendix H, available online.

Theorem 8 (Extension of Theorem 2): The estimation error for process i, as described in (33), under a scheduling policy  $ \pi $, can be lower bounded using the AoI of the same process under the same scheduling policy as follows

 $$ \begin{array}{r}{\mathbb{E}_{\pi}\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]\geq\begin{cases}{\tilde{q}_{i i}\mathbb{E}_{\pi}[h_{i}^{\pi}(t)]}&{a_{i i}=1}\\ {\tilde{q}_{i i}\mathbb{E}_{\pi}\left[\frac{a_{i i}^{2h_{i}^{\pi}(t)}-1}{a_{i i}^{2}-1}\right]}&{a_{i i}>1}\\ \end{cases}.}\end{array} $$ 

Here  $ q_{ii} $ is ith diagonal element of the matrix Q i.e. the noise variance of the  $ i^{th} $ process,  $ \mathbf{q}_i $ is the covariance of the noise of the  $ i^{th} $ process with the other processes, and  $ Q_{-i} $ is the noise covariance submatrix of the other processes, and  $ \tilde{q}_{ii} \triangleq q_{ii} - \mathbf{q}_i^T Q_{-i}^{-1} \mathbf{q}_i $.

The proof can be found in Appendix I, available online.

### B. Scheduling Policy Design

In this section, we develop a Whittle-Index-like policy for monitoring systems with diagonal A matrices. From the result of Theorem 7 (equation (35)), we have the following relation for the monitoring error and age of information (for  $ a_{ii} > 1 $).

 $$ \mathbb{E}_{\pi}\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]\leq\mathbb{E}_{\pi}\left[q_{i i}\frac{a_{i i}^{2h_{i}^{\pi}(t)}-1}{a_{i i}^{2}-1}\right]. $$ 

Summing over all sensors and over time, we get

 $$ \frac{1}{T}\sum_{t=1}^{T}\sum_{i=1}^{M}\mathbb{E}_{\pi}\left[\left(x_{t}^{i}-\hat{x}_{t}^{i}\right)^{2}\right]\leq\frac{1}{T}\sum_{t=1}^{T}\sum_{i=1}^{M}\mathbb{E}_{\pi}\left[q_{i i}\frac{a_{i i}^{2h_{i}^{\pi}(t)}-1}{a_{i i}^{2}-1}\right]. $$ 

Let us define  $ f_i(\cdot) : \mathbb{N} \cup \{0\} \to [0, \infty) $ as follows:

 $$ f_{i}(x)=q_{ii}\frac{a_{ii}^{2x}-1}{a_{ii}^{2}-1}. $$ 

Note that  $ f_{i}(x) $ is a non-decreasing function of x. Using this definition, we use (38), as  $ T \to \infty $ as

 $$ \begin{align*}&\lim_{T\to\infty}\frac{1}{T}\sum_{t=1}^{T}\sum_{i=1}^{M}\mathbb{E}_\pi\left[(x_{t}^{i}-\hat{x}_{t}^{i})^{2}\right]\\&\quad\leq\lim_{T\to\infty}\frac{1}{T}\sum_{t=1}^{T}\sum_{i=1}^{M}\mathbb{E}_\pi\left[f_{i}(h_{i}^\pi(t))\right].\end{align*} $$ 

In [6], [27], the authors develop a Whittle-Index policy to minimize the time average sum of general functions of AoI. Note that in equation (40), we have a time average sum of non-decreasing functions of age on the right-hand side. If we minimize the time average of the function of age, we get a policy that upper bounds the expected monitoring error. According to [6], the Whittle index policy for the RHS of the equation (40) is

 $$ \begin{aligned}&\pi(t)=\underset{i}{\arg\max}\\ &\left\{(h_{i}(t-1)+1)f_{i}(h_{i}(t-1)+1)-\sum_{k=0}^{h_{i}(t-1)}f_{i}(k)\right\}.\\ \end{aligned} $$ 

Hence, we propose the Whittle Index for Expected Error (WI-EE) policy as follows:

 $$ \begin{aligned}\pi^{WI-EE}(t)&=\underset{i}{\arg\max}\left\{(h_{i}(t-1)+1)q_{ii}\frac{a_{ii}^{2h_{i}(t-1)+2}-1}{a_{ii}^{2}-1}\right.\\&\left.\quad-\frac{q_{ii}}{a_{ii}^{2}-1}\sum_{k=0}^{h_{i}(t-1)}(a_{ii}^{2k}-1)\right\}\quad(42)\end{aligned} $$ 

Note that when  $ a_{ii} = 1 $ for all i, then we get back the Max-Weight for Age (MWA) policy (as defined in Section VI-B) from the WI-EE policy.

### C. Lower Bound on Optimal Monitoring Error

For any A matrix, we lower-bound the estimation independent of the scheduling policy using Weyl's inequalities.

Theorem 9: The time average estimation error for system in (1) (with  $ a_{ii} > 1 $,  $ \forall i $) for any scheduling policy is universally lower bounded as

 $$ \begin{align*}\lim_{T\to\infty}&\frac{1}{T}\sum_{t=1}^{T}\sum_{i=1}^{M}\mathbb{E}[(\mathbf{x}_{t}^{i}-\hat{\mathbf{x}}_{t}^{i})^{2}]\\ \geq&\frac{\lambda_{M}(AA^{T})^{M+1}-(M+1)\lambda_{M}(AA^{T})+M}{\lambda_{1}(AA^{T})(\lambda_{M}(AA^{T})-1)^{2}}\lambda_{M}(Q)\\ &-\frac{\mathrm{tr}(Q)}{\lambda_{1}(AA^{T})},\end{align*} $$ 

where  $ \lambda_{M}(\cdot) $ denotes the smallest eigenvalue and  $ \lambda_{1}(\cdot) $ denotes the largest eigenvalue, and  $ \mathrm{tr}(\cdot) $ denotes the trace of the matrix.

The proof of this theorem can be found in Appendix J, available online. The established lower bound tells us that no

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa4c4a73-f64b-4bf8-966a-e02210293436/markdown_4/imgs/img_in_chart_box_124_132_544_471.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A58Z%2F-1%2F%2Fe506d82918a5eefebaad4bb88c08a31eef0087ede423d62df9a149c5198ce026" alt="Image" width="35%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 3. Comparison of long term average expected error of scheduling policies for the correlation structure defined in subsection VIII-A1.</div> </div>


scheduling policy can give us a better scaling result than ex-

ponential in M (if the smallest and largest eigenvalues of A

and the smallest eigenvalue of Q do not scale with M, and the

smallest eigenvalue of A is strictly larger than 1). However, this

lower bound may be far from achievable, since there are a lot of

relaxations for deriving the bound.

## VIII. SIMULATIONS

In this section, we provide numerical results comparing the long-term average normalized estimation error of different scheduling policies, and study the effect of correlation, and asymmetry in the covariance matrix Q in the monitoring error. For our simulations, we vary the number of sensors M from 10 to 150. We consider both symmetric and asymmetric correlation structures. In subsection VIII-A2, all the sensors have identical variances and degrees of correlation, whereas in subsection VIII-A3, we let the sensors have different variances and degrees of correlation. In subsection VIII-B, we also see some numerical results of our algorithms on general diagonal A matrices.

### A. Simulations With Discrete Wiener Process

1) Performance Versus Degree of Correlation: We first explore how the lower bound and upper bounds behave when the degree of correlation varies. We look at covariance matrices Q where  $ q_{ii} = 1 $, and  $ q_{ij} = \rho, \forall i \neq j $. This is a scenario where every sensor is  $ \rho $-correlated with every other sensor, which occurs in highly correlated systems. We fix the size of Q to be  $ 100 \times 100 $ and vary  $ \rho $ from 0 to 0.9.

The simulation for this comparison is plotted in Fig. 3. In this figure, we see that the lower bound and upper bound are a factor of 2 apart, as expected from [26]. As  $ \rho $ increases, the lower bound decreases but the upper bound does not change. This is because  $ q_{ii} $ is unaffected as  $ \rho $ increases, where as  $ \tilde{q}_{ii} $ (as defined in Section IV) decreases. As  $ \rho $ gets closer to 1, the lower bound approaches 0. Also, we see that both MWA and MEE policies have identical performance, and are very close to the lower bound for  $ \rho = 0 $. We see that MWA and MEE

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//aa4c4a73-f64b-4bf8-966a-e02210293436/markdown_4/imgs/img_in_chart_box_661_132_1058_459.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A58Z%2F-1%2F%2Fafe5917ab92359859e483296287e1624635029f8cc64ccae9f23efaede7f1483" alt="Image" width="33%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 4. Comparison of long-term average expected error of scheduling policies for the correlation structure defined in Section VIII-A2 with  $ \rho = 0.8 $.</div> </div>


perform equally well for fairly low degrees of correlation. The separation in performance between MWA and MEE can only be observed at high degrees of correlation, i.e.,  $ \rho = 0.8 $ and  $ \rho = 0.9 $.

We observe that the performance of the stationary randomized policy is very close to the upper bound for zero correlation. This is to be expected, as we derive the upper bound using the SR policy applied to a zero correlation setting. As  $ \rho $ increases, the error performance of the SR policy also improves because the Kalman estimator exploits the correlation to get better estimates.

2) Identical Variances: We look at a system with identical variances for all sensors. The covariance matrices  $ Q $ are given as  $ q_{ii} = 1 $, and  $ q_{ij} = \rho = 0.8 $,  $ i \neq j $. This is a scenario where every sensor is  $ \rho $-correlated with every other sensor, which occurs in highly correlated systems. We set  $ \rho = 0.8 $ because the MEE and MWA policies start differing in performance from that point on, as seen in the previous subsection. Fig. 4 compares the empirical time average expected error of our proposed scheduling policies. We run the simulation for 20000 time steps and plot normalized error, i.e.,  $ P_{\pi/M} $ for each scheduling policy  $ \pi $. We see that the MWA and MEE policies are close to the lower bound in (21) and significantly outperform the greedy and the stationary randomized policy (as described in [25, Section IV C]) with process variances  $ q_{ii} $ as weights.

3) Non-Identical Variances: Next we consider a system with asymmetric variances. To highlight the effect of asymmetry, we consider covariance matrices Q that have the following structure:

 $$ Q=\begin{bmatrix}1&\cdots&\rho&10\rho&\cdots&10\rho\\ \vdots&\ddots&\vdots&1&\vdots&\ddots&\vdots\\ \frac{\rho}{10\rho}-\frac{\cdots}{10\rho}&-\frac{1}{10\rho}&+\frac{10\rho}{100}&-\frac{\cdots}{10\overline{0}\rho}\\ \vdots&\ddots&\vdots&1&\vdots&\ddots&\vdots\\ 10\rho&\cdots&10\rho&100\rho&\cdots&100\end{bmatrix} $$ 

where M/2 sensors have their variance as 1 and the other M/2 sensors have variance as 100. The correlation coefficient between any two sensors is still fixed to  $ \rho = 0.8 $.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//974264f5-6f29-4bfd-84c3-2a7e04df41a8/markdown_0/imgs/img_in_chart_box_120_132_531_459.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A50Z%2F-1%2F%2Fec788fddda7763d53ee876504fe3981bb0520a00cb5397aa4b95cf21c94c500b" alt="Image" width="34%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 5. Comparison of long term average expected error of scheduling policies for the correlation structure defined in section VIII-A3 with  $ \rho = 0.8 $.</div> </div>


Note that we get a family of “well-behaved” asymmetric positive definite covariance matrices  $ Q $ as we vary the parameter  $ M $. Further, the largest diagonal element of  $ Q $ is bounded by 100, i.e., For any  $ M $,  $ \max_{i \in \{1, \ldots, M\}} q_{ii} = 100 $. The above correlation structure helps us study the performance of the proposed algorithms in the case of high correlation with vastly different variances.

Fig. 5 compares the time average expected error of our proposed scheduling policies. We run the simulation for 20000 time steps and plot the normalized error, i.e.,  $ P_{\pi}/M $ for each scheduling policy  $ \pi $.

From Figs. 4 and 5, we see that MEE and MWA significantly outperform the stationary randomized (SR) policy with process variances  $ q_{ii} $ as weights (see [25] for more details on the SR policy). Second, we see that MWA and MEE are consistently better than the greedy scheduling policy, which involves greedily minimizing  $ \mathrm{tr}(P_t) $ at every time step. Moreover, the greedy policy displays inconsistent behavior. It performs even worse than the stationary randomized policy.

Finally, we see that the MWA policy and MEE policies have approximately the same empirical performance. This further strengthens our argument about AoI being a good heuristic for scheduling, even for correlated sensors. Nevertheless, we do observe that the MEE policy is marginally better than the MWA policy. This is because the policy uses  $ p_{ii}(t) $ for scheduling, which exploits correlation in scheduling. However, the benefit of using correlation information in scheduling is marginal.

### B. Simulations With General Diagonal A Matrices

In this section, we compare the Whittle Index for Expected Error (WI-EE) policy from Section VII-B with the lower bound developed in Section VII-C. A use case of the WI-EE policy is to monitor slightly unstable systems, i.e.,  $ \lambda_i(A) > 1 $. To that end, we consider  $ A = (1 + \delta)I $. We choose  $ 0 < \delta \ll 1 $ so that the smallest eigenvalue of  $ A $ is bounded away from 1 to show the efficacy of our lower bound. For these simulations, we choose  $ \delta = 0.1 $. With this system matrix, the error of any sensor grows exponentially ( $ \sim (1 + \delta)^{h_i(t)} $) with the age of the sensor. This

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//974264f5-6f29-4bfd-84c3-2a7e04df41a8/markdown_0/imgs/img_in_chart_box_640_134_1062_470.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A51Z%2F-1%2F%2Fb4c4e09d5aa0de498af9626cd484bbde6d57d23c8032f2d31f4f21c14f9782a5" alt="Image" width="35%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 6. Comparison of long term average expected error of scheduling policies for the correlation structure defined in subsection VIII-B. The y-axis has a linear scale as the lower bound is a linear function of  $ \rho $ (from (43)).</div> </div>


<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//974264f5-6f29-4bfd-84c3-2a7e04df41a8/markdown_0/imgs/img_in_chart_box_632_583_1070_908.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A51Z%2F-1%2F%2F05d6fa3908aa28fdca036b1c923b737fe70dbe28d7aad64764a473d95443509d" alt="Image" width="36%" /></div>


<div style="text-align: center;"><div style="text-align: center;">Fig. 7. Comparison of the normalized error of WI-EE policy with the lower bound when  $ \rho = 0.8 $.</div> </div>


is unlike the case when A = I, where the error of any sensor grows linearly with the age of the sensor. The covariance matrix is constructed in the same way as in subsection VIII-A2, where the diagonal entries are 1, and the off diagonal entries are all  $ \rho $.

First, we compare the simulated time average expected error of the WI-EE policy with changing  $ \rho $. In Fig. 6, we see that at  $ \rho = 0.8 $, the WI-EE policy meets the lower bound. The average error of the policy starts drifting away from the lower bound as  $ \rho $ increases.

Next, we compare the time average expected error of WI-EE policy with the system size M in Fig. 7. We choose  $ \rho = 0.8 $ to model a system with high correlation. In Fig. 7, observe that the performance of the WI-EE is an intercept away from the lower bound in the log scale. This suggests that in this case, the WI-EE policy is only a constant factor away from the lower bound.

## IX. CONCLUSION

In this work, we successfully captured the importance of AoI as a metric for remote estimation and monitoring, even in the presence of correlation between sources in the network. From

the bounds developed in Section IV and the empirical results in Section VIII, we show that the asymptotic estimation error does not benefit significantly from the presence of correlation. From the results in Section V, we establish that correlation will not lead to any order of magnitude improvement in the estimation error, and it is enough to look at AoI as a metric for scheduling policies. Finally, we also extend these results to more general classes of system matrices A.

## REFERENCES

[1] S. Kaul, R. Yates, and M. Gruteser, "Real-time status: How often should one update?", in Proc. 2012 Proc. IEEE Conf. Comput. Commun., 2012, pp. 2731–2735.

[2] R. D. Yates, Y. Sun, D. R. Brown, S. K. Kaul, E. Modiano, and S. Ulukus, "Age of information: An introduction and survey," IEEE J. Sel. Areas Commun., vol. 39, no. 5, pp. 1183–1210, May 2021.

[3] J. P. Champati, M. H. Manduhi, K. H. Johansson, and J. Gross, "Performance characterization using aoi in a single-loop networked control system," in Proc. 2019 IEEE Conf. Comput. Commun. Workshops, 2019, pp. 197–203.

[4] M. Klügel, M. H. Mamduh, S. Hirche, and W. Kellerer, "AoI-penalty minimization for networked control systems with packet loss," in Proc. 2019 IEEE Conf. Comput. Commun. Workshops, 2019, pp. 189–196.

[5] Y. Sun, Y. Polyanskiy, and E. Uysal, "Sampling of the Wiener process for remote estimation over a channel with random delay," IEEE Trans. Inf. Theory, vol. 66, no. 2, pp. 1118–1135, Feb. 2020.

[6] V. Tripathi and E. Modiano, “A whittle index approach to minimizing functions of age of information,” 2019, arXiv: 1908.10438.

[7] T. Z. Ornee and Y. Sun, “Sampling and remote estimation for the ornstein-uhlenbeck process through queues: Age of information and beyond,” IEEE/ACM Trans. Netw., vol. 29, no. 5, pp. 1962–1975, Oct. 2021.

[8] T. Z. Ornee and Y. Sun, “A whittle index policy for the remote estimation of multiple continuous Gauss-Markov processes over parallel channels,” May 2023, arXiv:2305.04809.

[9] X. Chen, X. Liao, and S. S. Bidokhti, "Real-time sampling and estimation on random access channels: Age of information and beyond," in Proc. 2021 IEEE Conf. Comput. Commun., 2021, pp. 1–10.

[10] V. Tripathi and E. Modiano, “Optimizing age of information with correlated sources,” in Proc. 23rd Int. Symp. Theory Algorithmic Found. Protocol Des. Mobile Netw. Mobile Comput., 2022, pp. 41–50.

[11] Q. He, G. Dan, and V. Fodor, "Minimizing age of correlated information for wireless camera networks," in Proc. 2018 IEEE Conf. Comput. Commun. Workshops, 2018, pp. 547–552.

[12] Q. He, G. Dán, and V. Fodor, "Joint assignment and scheduling for minimizing age of correlated information," IEEE/ACM Trans. Netw., vol. 27, no. 5, pp. 1887–1900, Oct. 2019.

[13] Y. Mo, E. Garone, and B. Sinopoli, “On infinite-horizon sensor scheduling,” Syst. Control Lett., vol. 67, pp. 65–70, May 2014.

[14] L. Shi and H. Zhang, “Scheduling two Gauss–Markov systems: An optimal solution for remote state estimation under bandwidth constraint,” IEEE Trans. Signal Process., vol. 60, no. 4, pp. 2038–2042, Apr. 2012.

[15] D. Han, J. Wu, Y. Mo, and L. Xie, “On stochastic sensor network scheduling for multiple processes,” IEEE Trans. Autom. Control, vol. 62, no. 12, pp. 6633–6640, Dec. 2017.

[16] Y. Mo, R. Ambrosino, and B. Sinopoli, "A convex optimization approach of multi-step sensor selection under correlated noise," in Proc. IEEE 47th Annu. Allerton Conf. Commun. Control Comput., 2009, pp. 186–193.

[17] Y. Mo, R. Ambrosino, and B. Sinopoli, “Sensor selection strategies for state estimation in energy constrained wireless sensor networks,” Automatica, vol. 47, no. 7, pp. 1330–1338, 2011.

[18] M. P. Vitus, W. Zhang, A. Abate, J. Hu, and C. J. Tomlin, “On efficient sensor scheduling for linear dynamical systems,” Automatica, vol. 48, no. 10, pp. 2482–2493, 2012.

[19] L. Zhao, W. Zhang, J. Hu, A. Abate, and C. J. Tomlin, "On the optimal solutions of the infinite-horizon linear sensor scheduling problem," IEEE Trans. Autom. Control, vol. 59, no. 10, pp. 2825–2830, Oct. 2014.

[20] H. V. Poor, An Introduction to Signal Detection and Estimation. Berlin, Germany: Springer, 1998.

[21] M. M. Vasconcelos and U. Mitra, “Observation-driven scheduling for remote estimation of two Gaussian random variables,” IEEE Control Netw. Syst., vol. 7, no. 1, pp. 232–244, Mar. 2020.

[22] R. E. Kalman, “A new approach to linear filtering and prediction problems,” J. Basic Eng., vol. 82, no. 1, pp. 35–45, Mar. 1960.

[23] Y. Pei, S. Biswas, D. S. Fussell, and K. Pingali, “An elementary introduction to Kalman filtering,” Commun. ACM, vol. 62, no. 11, pp. 122–133, Oct. 2019.

[24] S. Boyd and L. Vandenberghe, “Block elimination and Schur complements,” in Convex Optimization. Cambridge, U.K.: Cambridge Univ. Press.

[25] I. Kadota, A. Sinha, E. Uysal-Biyikoglu, R. Singh, and E. Modiano, "Scheduling policies for minimizing age of information in broadcast wireless networks," IEEE/ACM Trans. Netw., vol. 26, no. 6, pp. 2637–2650, Dec. 2018.

[26] Y. Sun, I. Kadota, R. Talak, and E. Modiano, Age of Information: A New Metric for Information Freshness. San Rafael, CA, USA: Morgan & Claypool Publishers, Dec. 2019.

[27] V. Tripathi and E. Modiano, "A whittle index approach to minimizing functions of age of information," in Proc. IEEE 57th Annu. Allerton Conf. Commun. Control Comput., 2019, pp. 1160–1167.

[28] R. A. Horn and C. R. Johnson, Location and Perturbation of Eigenvalues. Cambridge, U.K.: Cambridge Univ. Press, 1985, pp. 343–390.

[29] I. C. F. Ipsen, “Relative perturbation results for matrix Eigenvalues and singular values,” Acta Numerica, vol. 7, pp. 151–201, 1998.

[30] G. Strang, “Eigenvalues and Eigenvectors,” in Introduction to Linear Algebra, 5th ed. Cambridge, MA, USA: Wellesley-Cambridge Press.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//974264f5-6f29-4bfd-84c3-2a7e04df41a8/markdown_1/imgs/img_in_image_box_610_563_753_742.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A52Z%2F-1%2F%2F7a483ffeb9ede08e51801c12fac6310b4cbb7bdb09bbd3e06356e7150cfab405" alt="Image" width="12%" /></div>


Rudrapatna Vallabh Ramakanth received the BTech and MTech in electrical engineering from the Indian Institute of Technology Madras in 2022 and the SM degree from MIT in 2024. He is currently working toward the PhD degree with the Department of Aeronautics and Astronautics and the Laboratory of Decision and Information Systems, MIT, under Prof. Eytan Modiano. His research interests broadly include communication systems and networks, information theory, estimation theory, and signal processing.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//974264f5-6f29-4bfd-84c3-2a7e04df41a8/markdown_1/imgs/img_in_image_box_610_785_754_966.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A52Z%2F-1%2F%2F16d6bad03161cc611a46bb06bb3d87424eca211b23e8513f7c47bd6af275485c" alt="Image" width="12%" /></div>


Vishrant Tripathi (Member, IEEE) received the graduated with PhD degree from the Laboratory of Information and Decision Systems (LIDS), the Massachusetts Institute of Technology (MIT) in 2023. He is an Elmore Scholar of Excellence assistant professor with the Electrical and Computer Engineering Department, Purdue University. His research focuses on the modeling, analysis and design of communication networks, with emphasis on wireless and real-time networks. His current focus is on scheduling problems in networked control systems, robotics and federated learning. He was a recipient of the ACM MobiHoc 2022 Best Paper Runner-Up Award.

Eytan Modiano (Fellow, IEEE) received the BS degree in electrical engineering and computer science from the University of Connecticut at Storrs in 1986 and the MS and PhD degrees in electrical engineering, from the University of Maryland, College Park, MD, in 1989 and 1992 respectively. He is the Richard C. Maclaurin professor with the Department of Aeronautics and Astronautics and the Laboratory for Information and Decision Systems (LIDS), MIT. Prior to Joining the faculty with MIT in 1999, he was a Naval Research Laboratory fellow between 1987 and 1992, a National Research Council postdoctoral fellow during 1992-1993, and a member of the technical staff with MIT Lincoln Laboratory between 1993 and 1999. His research is on modeling, analysis and design of communication networks and protocols. He received the INFOCOM Achievement Award (2020) for contributions to the analysis and design of cross-layer resource allocation algorithms for wireless, optical, and satellite networks. He is the co-recipient of the INFOCOM 2018 Best paper award, the MobiHoc 2018 best paper award, the MobiHoc 2016 best paper award, the Wiopt 2013 best paper award, and the Sigmetrics 2006 best paper award. He was the editor-in-chief for IEEE/ACM Transactions on Networking (2017-2020), and served as associate editor for IEEE Transactions on Information Theory and IEEE/ACM Transactions on Networking. He was the technical program co-chair for IEEE Wiopt 2006, IEEE Infocom 2007, ACM MobiHoc 2007, and DRCN 2015; and general co-chair of Wiopt 2021. He had served on the IEEE fellows committee in 2014 and 2015, and an associate fellow of the AIAA.

<div style="text-align: center;"><img src="https://pplines-online.bj.bcebos.com/deploy/official/paddleocr/pp-ocr-vl-15//974264f5-6f29-4bfd-84c3-2a7e04df41a8/markdown_1/imgs/img_in_image_box_610_1032_753_1211.jpg?authorization=bce-auth-v1%2FALTAKDN8mY5KlNI7zaRpLmOqrw%2F2026-05-15T02%3A39%3A52Z%2F-1%2F%2Fc5e4b3b7bd9f00e8e15a670ad560c5741bf32fd52bd656c80f9817ccefb37c64" alt="Image" width="12%" /></div>


