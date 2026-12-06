---
title: "PoW Security Models v2.0 architectural and mathematical concept"
document_type: "concept"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models v2.0 architectural and mathematical concept

This specification defines the coupled multi-vector architecture and state equations of PoW Security Models `v2.0`, superseding the standalone Python modules of `v1.2.0` (`DOI: 10.5281/zenodo.18675186`) in light of empirical market realizations between February and December 2026 and technical peer feedback. [SCENARIO-CONTRACT](SCENARIO-CONTRACT.md) and [scenario.schema.json](../configuration/scenario.schema.json) define the machine-validated configuration contract governing every parameter named below.

## 1. Empirical motivation: February 2026 predictions vs. late-2026 stress test

The February 2026 study evaluated four isolated risk models: miner capitulation with continuous partial difficulty adjustment, Ordinals/content pollution with fee dampening, mining-pool hashrate concentration, and compliance-driven institutional ETF exit cascades under static Almgren-Chriss execution. Between August and December 2026, live market events subjected every core hypothesis to an out-of-sample stress test:

1. **Confirmed — Miner stress band (`$49k–$68k`) and DAA stabilization:** Following the November 2026 drawdown (`-22.2%`) and the early-December cryptographic-narrative plus derivatives liquidation shock (`~$1.9B`), spot BTC tested `$48.2k–$50.6k`. Network hashrate retreated orderly from its late-2025 peak (`~1,110–1,240 EH/s`) toward `~916–980 EH/s` (hashprice `~$22.75/PH/day`, average block intervals `~10.7 min`) without an uncontrolled death spiral, while new US industrial grid-cost legislation increased structural power-cost pressure.
2. **Confirmed — Pool concentration (`Nakamoto Coefficient = 3`) and fee-market governance:** Foundry USA, AntPool, and F2Pool retained `>50%` combined share (`Top-4 >70%`). In August 2026, the proposed anti-data soft fork `BIP-110` stalled at `2.53%` miner signaling, confirming empirically that protocol restrictions against fee-paying payloads fail against pool revenue incentives while congested fee markets self-regulate block space despite `>128M` cumulative inscriptions.
3. **Falsified assumption 1 — The AI/HPC pivot as an uncorrelated safe haven:** `v1.2.0` treated miner diversification into AI/HPC hosting (`CORZ`, `WULF`, `IREN`, `BTDR`) purely as a stabilizing buffer. On December 4, 2026, an AI-capex and hyperscaler counterparty selloff (`CRWV`, `NVDA`) triggered steeper single-day equity drawdowns among AI-pivot miners (`-7%` to `-13%`) than pure-play Bitcoin miners. Rather than eliminating risk, AI/HPC colocation imports correlated equity-market and hyperscaler credit beta into PoW infrastructure financing.
4. **Falsified assumption 2 — Institutional exit triggers and static crash liquidity:** November 2026 recorded the largest monthly US Spot BTC ETF net outflow since launch (`~$5.4–$6.2B`), yet zero outflows stemmed from Ordinals content-pollution compliance. Actual cascade drivers were macro/tech de-risking, CME basis-trade unwinds, passive equity-index exclusion mechanics on leveraged corporate BTC treasuries (Strategy / `MSTR` removal from MSCI indices effective November 30, 2026 with `~852k BTC` below its `~$75.4k` average cost basis), and acute post-quantum narrative shocks amplified by evaporating order-book depth.

## 2. Coupled five-engine architecture (`v2.0`)

`powsec-models v2.0` replaces the four uncoupled Python scripts with a coupled discrete-event and Monte Carlo Rust workspace (`powsec-core` and `powsec-cli`), where state variables feed across five domain modules in a deterministic causal order at every simulation step $\Delta t_h > 0$ hours ($\Delta t_{\text{sec}} = 3600 \Delta t_h$, $\Delta t_{\text{day}} = \Delta t_h / 24$, $\Delta t_{\text{yr}} = \Delta t_h / 8760$).

### 2.1 Causal step order and state vector

At step $t$, the simulation maintains the coupled state vector

$$S_t = \bigl(P_t,\, F_t,\, D_k,\, b_k,\, \tau_{\text{epoch},t},\, \{h^{\text{act}}_{i,t},\, C_{i,t},\, B_{i,t}\}_{i=1}^{N},\, Q_{\text{mon},t},\, Q_{\text{ins},t},\, I_{\text{OTC},t},\, \psi^{\text{temp}}_t\bigr),$$

where $P_t > 0$ is spot BTC price (`USD`), $F_t > 0$ is the normalized AI/HPC equity factor (`F_0 = 1.0`), $D_k > 0$ is epoch-$k$ consensus difficulty, $b_k \in \{0, \dots, N_{\text{epoch}} - 1\}$ is intra-epoch block height, $\tau_{\text{epoch},t}$ is elapsed wall-clock time in epoch $k$, $(h^{\text{act}}_{i,t}, C_{i,t}, B_{i,t})$ are active hashrate (`EH/s`), USD cash (`USD`), and BTC treasury (`BTC`) of miner cohort $i$, $(Q_{\text{mon},t}, Q_{\text{ins},t})$ are mempool backlogs in weight units (`WU`), $I_{\text{OTC},t}$ is utilized OTC desk inventory (`BTC`), and $\psi^{\text{temp}}_t \ge 0$ is transient log-price dislocation awaiting mean reversion.

Within each step $t \to t + \Delta t$, engines execute strictly in sequence `Exogenous Factor Draw -> Engine 1 (DAA & Blocks) -> Engine 4 (Fee Clearing) -> Engine 2 (Miner Balance Sheets) -> Engine 3 (Pool & Governance Metrics) -> Engine 5 (Liquidity & Price Cascade)` so no intra-step algebraic circularity arises.

### 2.2 Exogenous bivariate jump-diffusion shock driver

Correlated macro/equity and BTC return innovations are driven by a bivariate Merton jump-diffusion with Cholesky correlation $\rho \in [-1, 1]$:

$$\begin{pmatrix} Z_{P,t} \\ Z_{F,t} \end{pmatrix} = \begin{pmatrix} 1 & 0 \\ \rho & \sqrt{1 - \rho^2} \end{pmatrix} \begin{pmatrix} \epsilon_{1,t} \\ \epsilon_{2,t} \end{pmatrix}, \quad \epsilon_{1,t}, \epsilon_{2,t} \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(0, 1),$$

with compound Poisson jump arrivals $J_t \sim \operatorname{Poisson}(\lambda_J \Delta t_{\text{yr}})$ and log-jump draws $Y_j \sim \mathcal{N}(\mu_J, \sigma_J^2)$ compensated by $\kappa_J = \exp(\mu_J + \tfrac{1}{2}\sigma_J^2) - 1$:

$$\Delta \ln P^{\text{exo}}_t = \left(\mu_P - \tfrac{1}{2}\sigma_P^2 - \lambda_J \kappa_J\right)\Delta t_{\text{yr}} + \sigma_P \sqrt{\Delta t_{\text{yr}}}\, Z_{P,t} + \sum_{j=1}^{J_t} Y_j,$$

$$\Delta \ln F_t = \left(\mu_F - \tfrac{1}{2}\sigma_F^2\right)\Delta t_{\text{yr}} + \sigma_F \sqrt{\Delta t_{\text{yr}}}\, Z_{F,t} + \beta_{J,\text{AI}} \sum_{j=1}^{J_t} Y_j.$$

### 2.3 Engine 1: Discrete 2016-block Poisson DAA and vulnerability window (`PSM-REQ-004`)

Let $H_t = \sum_{i=1}^{N} h^{\text{act}}_{i,t}$ (`EH/s`) denote active network hashrate and $H^{\text{eq}}_k$ (`EH/s`) denote the equilibrium hashrate implied by epoch-$k$ difficulty $D_k$ at target block interval $\tau_0$ (`target_block_seconds`, baseline `600.0 s`). Defining the active hashrate survival ratio $\phi_t = H_t / H^{\text{eq}}_k > 0$, block arrivals over $\Delta t_{\text{sec}}$ follow an inhomogeneous Poisson count $K_t \sim \operatorname{Poisson}\!\bigl(\phi_t \Delta t_{\text{sec}} / \tau_0\bigr)$. Whenever cumulative epoch blocks reach $N_{\text{epoch}}$ (`epoch_blocks`, baseline `2016`), exact event-time splitting records realized epoch duration $\tau_{\text{realized},k}$ and updates difficulty via the consensus clamp:

$$D_{k+1} = D_k \cdot \operatorname{clamp}\!\left(\frac{N_{\text{epoch}} \tau_0}{\tau_{\text{realized},k}},\, c_{\min},\, c_{\max}\right), \quad H^{\text{eq}}_{k+1} = H^{\text{eq}}_k \cdot \frac{D_{k+1}}{D_k},$$

with $c_{\min} \in (0, 1]$ (`0.25` baseline) and $c_{\max} \ge 1$ (`4.0` baseline).

Engine 1 distinguishes two distinct physical security quantities during an unadjusted hashrate drop ($\phi_t < 1$):

1. **Confirmation latency and total work at fixed $D_k$:** Expected wall-clock time for $z$ confirmations dilates to $T_z(\phi_t) = z \tau_0 / \phi_t$. An attacker matching surviving honest hashrate at $H_{\text{att}} = (1 + \epsilon)\phi_t H^{\text{eq}}_k$ over $T_z(\phi_t)$ expends expected hashes $W_{\text{att}}(z) = H_{\text{att}} T_z(\phi_t) = (1 + \epsilon) z H^{\text{eq}}_k \tau_0$, where $\phi_t$ cancels prior to retargeting unless receivers shorten confirmation counts under congestion.
2. **Feasible capacity barrier and USD attack cost:** The physical throughput required to overtake the honest chain falls immediately to $H^{\text{min}}_{\text{att}}(t) = (1 + \epsilon) H_t = (1 + \epsilon)\phi_t H^{\text{eq}}_k$ while idle/curtailed fleet capacity $H_{\text{idle},t} = \sum_i (h^{\text{cap}}_i - h^{\text{act}}_{i,t})$ expands simultaneously, reducing hardware lease/acquisition premia and depressing USD hash-cost along with $P_t$. Once epoch $k+1$ retargets downward ($D_{k+1} = \phi D_k$), both the capacity barrier and total work $W_{\text{att}}(z)$ drop proportionally to $\phi$.

### 2.4 Engine 4: Self-regulating congested fee-market thermostat

Monetary transactions ($c = \text{mon}$, unit weight $w_{\text{mon}}$ `WU`) and data/inscription payloads ($c = \text{ins}$, unit weight $w_{\text{ins}}$ `WU`) arrive with fee-elastic intensities responding to the prior clearing fee rate $f_t$ (`sat/vB`, where $1\,\text{vB} = 4\,\text{WU}$):

$$\lambda_c(f_t) = \lambda_{c,0} \cdot \left(1 + \frac{f_t}{f_{\text{ref}}}\right)^{-\varepsilon_c}, \quad \varepsilon_{\text{ins}} > \varepsilon_{\text{mon}} > 0.$$

Given $K_t$ mined blocks in $\Delta t$, up to $K_t W_{\max}$ weight units clear from the priority backlog ($W_{\max} = 4{,}000{,}000\,\text{WU}$ baseline), monetary higher-bid demand clearing ahead of marginal elastic data payloads, while excess mempool weight above $M_{\max}$ (`mempool_eviction_limit_wu`) is evicted. Backlog utilization $u_{t+\Delta t} = (Q_{\text{mon},t+\Delta t} + Q_{\text{ins},t+\Delta t}) / W_{\max}$ updates the clearing fee thermostat $f_{t+\Delta t} = f_{\min} + f_{\text{ref}} \cdot u_{t+\Delta t}^{\kappa_{\text{fee}}}$ and yields step fee revenue $R_{\text{fee},t}$ (`BTC`), decomposed into monetary fees $R_{\text{fee,mon},t}$ and inscription fees $R_{\text{fee,ins},t}$.

### 2.5 Engine 2: Bivariate miner balance-sheet and AI/HPC equity-beta model (`PSM-REQ-005`)

Since $1\,\text{EH/s} = 10^6\,\text{TH/s}$ and $1\,\text{MW} = 10^6\,\text{J/s}$, a cohort $i$ with active hashrate $h^{\text{act}}_{i,t}$ (`EH/s`) and fleet efficiency $\eta_i$ (`J/TH`) draws exact electrical load $L_{i,t} = h^{\text{act}}_{i,t} \cdot \eta_i$ (`MW`). Given step PoW revenue $R_{\text{PoW},t} = K_t S_{\text{sub}} + R_{\text{fee},t}$ (`BTC`), realized revenue per `MWh` of mining load is compared against cohort power tariff $p^{\text{elec}}_i$ (`USD/MWh`) and demand-response curtailment strike $p^{\text{curt}}_i$ (`USD/MWh`). Capacity whose gross PoW revenue per `MWh` falls below $\max(p^{\text{elec}}_i, p^{\text{curt}}_i)$ curtails into $H_{\text{idle},t}$ (earning $p^{\text{curt}}_i$ when a demand-response PPA applies), while incurring fixed non-power opex and daily USD debt service $D^{\text{serv}}_i \Delta t_{\text{day}}$.

Cohort $i$ additionally earns contracted AI/HPC colocation net cashflow $R^{\text{AI}}_i \Delta t_{\text{day}} (1 - \chi_{i,t} \xi_i)$, where counterparty distress indicator $\chi_{i,t} = \mathbb{I}[F_t < \theta_{\text{cp},i}]$ applies haircut $\xi_i \in [0, 1]$ during severe AI/hyperscaler credit drawdowns. Cumulative cohort equity log-return evolves with bivariate exposure

$$\Delta \ln E_{i,t} = \beta_{i,\text{BTC}} \Delta \ln P_t + \beta_{i,\text{AI}} \Delta \ln F_t.$$

When USD cash $C_{i,t}$ drops below minimum liquidity covenant $C^{\min}_i$ and cumulative equity drawdown breaches the refinancing gate ($\ln(E_{i,t}/E_{i,0}) < -\delta_{\text{refi},i}$), external equity/credit issuance is closed and cohort $i$ must liquidate BTC treasury inventory $\Delta B^{\text{sell}}_{i,t} = \min\!\bigl(B_{i,t},\, (C^{\min}_i - C_{i,t}) / P_t\bigr)$ into Engine 5; cohorts exhausting both $C_{i,t}$ and $B_{i,t}$ under negative net cashflow enter insolvency shutdown ($h^{\text{act}}_{i,t+\Delta t} = 0$).

### 2.6 Engine 3: Entity-adjusted pool concentration and governance veto (`PSM-REQ-006`)

Each mining pool $p \in \{1, \dots, P_{\text{pool}}\}$ carries nominal share $s_p \in [0, 1]$ ($\sum_p s_p = 1$), beneficial controlling entity identifier $g(p) \in \{1, \dots, G\}$, and Stratum V2 miner-side template negotiation fraction $\theta^{\text{SV2}}_p \in [0, 1]$. Template-controlling share of entity $g$ is

$$e_g = \sum_{p:\, g(p) = g} s_p \bigl(1 - \theta^{\text{SV2}}_p\bigr),$$

while atomized Stratum V2 hashers hold dispersed share $s_{\text{atom}} = \sum_p s_p \theta^{\text{SV2}}_p$. Engine 3 computes nominal and entity-adjusted Herfindahl-Hirschman indices ($\operatorname{HHI}_{\text{entity}} = \sum_{g=1}^{G} e_g^2$, treating atomized hashers as infinitesimal), entity-adjusted Nakamoto coefficient $\operatorname{NC}_{51\%} = \min\bigl\{|A| : \sum_{g \in A} e_g > 0.50\bigr\}$, $k$-block censorship probability, and soft-fork signaling share (`BIP-110` archetype): pool $p$ signals for a payload-filtering soft fork only when per-block ideological/governance utility $u^{\text{ideo}}_p$ (`BTC/block`) exceeds forfeited fee share $s_p \psi_{\text{filter}} (R_{\text{fee,ins},t} / \max(K_t, 1))$ plus hashers' pool-migration penalty.

### 2.7 Engine 5: Endogenous panic-liquidity and institutional/treasury cascade (`PSM-REQ-007`)

Engine 5 aggregates forced net sell volume $Q^{\text{raw}}_t$ (`BTC`) over step $\Delta t$ across four structural channels:

1. **Spot ETF and basis-trade unwinds ($Q^{\text{ETF}}_t$):** Outflows scale with multi-day negative BTC return momentum and annualized futures basis compression below treasury hurdle rates, bounded by remaining redeemable AUM.
2. **Corporate BTC treasury and index-exclusion mechanics ($Q^{\text{corp}}_t$):** Each modeled treasury entity $m$ (`MSTR`/MSCI archetype) holds $B_{m,t}$ `BTC`, convertible/margin debt $L_m$ (`USD`), and equity value $E_{m,t}$ tracking leveraged BTC return minus passive index-exclusion forced equity outflows. When market-to-net-asset-value $\operatorname{mNAV}_{m,t} = E_{m,t} / (B_{m,t} P_t)$ compresses below covenant/refinancing threshold $\theta_{\text{mNAV},m}$ and leverage $L_m / (B_{m,t} P_t)$ exceeds liquidation bound $\theta_{\text{LTV},m}$, forced collateral/treasury sales trigger.
3. **Distressed miner inventory sales ($Q^{\text{miner}}_t = \sum_{i=1}^{N} \Delta B^{\text{sell}}_{i,t}$):** Directly coupled from Engine 2.
4. **Narrative panic and leveraged derivatives liquidations ($Q^{\text{deriv}}_t$):** Exogenous cryptographic/post-quantum narrative shock events combine with open-interest liquidation cascades when intra-step price drawdowns breach maintenance-margin bands.

OTC desk buffer capacity absorbs $Q^{\text{OTC}}_t = \min\bigl(\omega_{\text{OTC}}(Q^{\text{ETF}}_t + Q^{\text{corp}}_t + Q^{\text{miner}}_t),\, I_{\text{OTC},\max} - I_{\text{OTC},t}\bigr)$ off-book (replenishing at rate $\rho_{\text{OTC}} \Delta t_{\text{day}}$), leaving lit order-book sell volume $Q^{\text{lit}}_t = Q^{\text{raw}}_t - Q^{\text{OTC}}_t \ge 0$. Effective lit-market daily dollar depth $V_{\text{eff}}(t)$ contracts non-linearly under volatility and liquidation velocity:

$$V_{\text{eff}}(t) = V_0 \cdot \max\!\left(d_{\min},\, \exp\!\left(-\alpha_{\text{vol}} \max\!\left(0, \frac{\sigma_{\text{real},t}}{\sigma_P} - 1\right) - \beta_{\text{vel}} \frac{Q^{\text{lit}}_t P_t}{V_0 \Delta t_{\text{day}}}\right)\right),$$

with depth floor $d_{\min} \in (0, 1]$. Permanent and mean-reverting temporary log-price impacts update spot price strictly positively without linear zero-crossing artifacts:

$$\Delta \ln P^{\text{perm}}_t = -\gamma_{\text{perm}} \frac{Q^{\text{lit}}_t P_t}{V_{\text{eff}}(t)}, \quad \psi^{\text{temp}}_{t+\Delta t} = e^{-\kappa_{\text{rev}} \Delta t_{\text{day}}} \psi^{\text{temp}}_t + \eta_{\text{temp}} \left(\frac{Q^{\text{lit}}_t P_t}{V_{\text{eff}}(t) \Delta t_{\text{day}}}\right)^{\nu_{\text{imp}}},$$

$$P_{t+\Delta t} = P_t \exp\!\Bigl(\Delta \ln P^{\text{exo}}_t + \Delta \ln P^{\text{perm}}_t - \bigl(\psi^{\text{temp}}_{t+\Delta t} - \psi^{\text{temp}}_t\bigr)\Bigr) > 0.$$

## 3. Zero-magic-number configuration, PRNG replay, and Sobol sensitivity (`PSM-REQ-002`, `PSM-REQ-008`)

Every consensus constant, fleet cohort parameter, correlation matrix entry, liquidity elasticity, and Monte Carlo horizon resides in JSON-Schema-validated scenario files under [configuration](../configuration/README.md) (`configuration/scenario.schema.json`), loaded into strongly typed Rust configuration structs in `powsec-core`. Two execution mechanisms guarantee reproducibility and global uncertainty quantification:

- **Deterministic stream-partitioned Monte Carlo:** Each scenario supplies a 256-bit hexadecimal seed (`seed_hex`) initializing `ChaCha20Rng`; Monte Carlo path $m \in \{0, \dots, M - 1\}$ binds `set_stream(m as u64)`, ensuring bit-identical trajectories across single-threaded and multi-threaded (`rayon`) executions.
- **Global variance-based sensitivity analysis:** First-order ($S_j$) and total-effect ($S_{T_j}$) Sobol indices are estimated via Saltelli/Jansen quasi-random (`Sobol` low-discrepancy sequence) design matrices over configured parameter uncertainty ranges, identifying whether tail security degradation is dominated by DAA dilation, AI/equity correlation $\rho$, treasury covenant thresholds, or depth-evaporation elasticity $\beta_{\text{vel}}$.

## 4. Ex-post backtest protocol (`M3`)

To guarantee methodological transparency between the February 2026 preprint and the follow-up study (`M4`), `M3` executes two strictly separated evaluations against the SHA-256-pinned `2026-02` through `2026-12` empirical corpus in [data](../data/README.md):

1. **Frozen `v1.2.0` out-of-sample evaluation:** Scores the unmodified February 2026 Python parameters (`legacy/python-v1/`) against realized hashprice, epoch durations, inscription fee share, pool concentration, `BIP-110` signaling (`2.53%`), AI-miner equity drawdowns, and November 2026 ETF/treasury price paths using root-mean-square error, quantile pinball loss, and exceedance calibration.
2. **Structural `v2.0` ablation and hindcast:** Evaluates `powsec-core` calibrated exclusively on pre-cutoff (`<= 2026-02-17`) structural priors plus observed exogenous macro/AI shock inputs, then ablates each coupling channel one at a time to quantify each mechanism's out-of-sample explanatory gain without look-ahead parameter fitting.
