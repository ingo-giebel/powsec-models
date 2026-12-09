---
title: "PoW Security Models v2.0 architectural and mathematical concept"
document_type: "concept"
status: "current"
version: "0.6.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models v2.0 architectural and mathematical concept

This specification defines the coupled multi-vector architecture and closed state equations of PoW Security Models `v2.0`, superseding the standalone Python modules of `v1.2.0` (`DOI: 10.5281/zenodo.18675186`) in light of empirical market realizations between February and December 2026 and technical peer review. [SCENARIO-CONTRACT](SCENARIO-CONTRACT.md) and [scenario.schema.json](../configuration/scenario.schema.json) define the machine-validated configuration contract governing every parameter named below.

## 1. Empirical motivation: February 2026 baseline vs. late-2026 stress episodes

The February 2026 study evaluated four isolated risk models: miner capitulation with continuous partial difficulty adjustment, Ordinals/content pollution with fee dampening, mining-pool hashrate concentration, and compliance-driven institutional ETF exit cascades under static Almgren-Chriss execution. Between August and December 2026, four motivating empirical episodes tested those structural assumptions:

1. **Miner stress band (`$49k–$68k`) and DAA stabilization:** Following the November 2026 drawdown (`-22.2%`) and the early-December cryptographic-narrative plus derivatives liquidation shock (`~$1.9B`), spot BTC tested `$48.2k–$50.6k`. Network hashrate retreated orderly from its late-2025 peak (`~1,110–1,240 EH/s`) toward `~916–980 EH/s` (hashprice `~$22.75/PH/day`, average block intervals `~10.7 min`) without an uncontrolled death spiral, while new US industrial grid-cost legislation increased structural power-cost pressure.
2. **Pool concentration and `BIP-110` signaling dynamics:** Multi-pool concentration exhibits `Nakamoto Coefficient = 3` when the top two pools sit at or below `50%` combined share, versus `NC = 2` whenever Foundry USA and AntPool exceed `50%` nominally (as in a `31% + 24% = 55%` stress snapshot). In August 2026, the proposed modified-`BIP-9` temporary soft fork `BIP-110` (`NO_TIMEOUT`, optional `1109/2016 = 55.01%` lock-in across `STARTED` epochs `460–476`, mandatory bit-4 block validity across heights `961,632–963,647` in epoch `477`) peaked at `51/2016 = 2.53%` optional signaling in epoch `476` and recorded `0/2016` during its mandatory bit-4 window (leaving the most-work mainnet chain invalid under `BIP-110` rules) despite `>128M` cumulative inscriptions, motivating explicit separation of template-control share, wire protocol identity (`DATUM` vs. `Stratum V2 Job Declaration`), and header version-bit signaling incentives.
3. **December 4, 2026 AI/HPC equity-beta selloff:** `v1.2.0` treated miner diversification into AI/HPC colocation (`CORZ`, `WULF`, `IREN`, `BTDR`) purely as a stabilizing revenue buffer. On December 4, 2026, an AI-capex and hyperscaler counterparty selloff (`CRWV`, `NVDA`) coincided with steeper single-day equity drawdowns among AI-pivot miners (`-7%` to `-13%`) than pure-play Bitcoin miners, motivating correlated equity-market and hyperscaler credit-beta exposure in miner balance sheets.
4. **November 2026 ETF outflows, CME basis unwinds, and `MSTR`/MSCI index-exclusion mechanics:** November 2026 recorded `$5.4–$6.2B` in monthly US Spot BTC ETF net outflows alongside macro/tech de-risking, CME basis-trade unwinds, passive equity-index exclusion mechanics on leveraged corporate BTC treasuries (Strategy / `MSTR` removal from MSCI indices effective November 30, 2026 with `~852k BTC` below its `~$75.4k` average cost basis), and acute post-quantum narrative shocks amplified by evaporating order-book depth.

Observed market co-movement across these episodes motivates structural hypotheses tested in `M3` rather than constituting standalone causal proof. Every point-in-time primary series, block-height window, and SEC 10-Q/10-K filing cited for calibration or evaluation is frozen and SHA-256-pinned under [data](../data/README.md) in milestone `M1` before backtest scoring.

## 2. Coupled five-engine architecture (`v2.0`)

`powsec-models v2.0` replaces the four uncoupled Python scripts with a coupled discrete-event and Monte Carlo Rust workspace (`powsec-core` and `powsec-cli`) executing on a uniform step grid $\Delta t_h \in (0, 24]$ hours, with derived intervals $\Delta t_{\text{sec}} = 3600 \Delta t_h$, $\Delta t_{\text{day}} = \Delta t_h / 24$, and $\Delta t_{\text{yr}} = \Delta t_h / 8760$. Subsections 2.1 through 2.7 define the causal step pipeline, complete state vector, exogenous jump-diffusion driver, and closed transition laws of all five engines.

### 2.1 Causal step order, single-writer state ownership, and warm-up

To eliminate intra-step return double counting, dual-writer ambiguity, and circularity between forced-flow triggers and liquidity impact, each step $t \to t + \Delta t$ distinguishes three price marks:

1. **$P^{\text{open}}_t = P_t > 0$ (`USD/BTC`):** Step-opening spot price carried forward from the previous step's close.
2. **$P^{\text{exo}}_t = P^{\text{open}}_t \exp(\Delta \ln P^{\text{exo}}_t) > 0$ (`USD/BTC`):** Post-exogenous price mark immediately after Stage 0 jump-diffusion innovation, observed by Engine 2 dispatch/covenants and Engine 5 forced-flow triggers.
3. **$P^{\text{close}}_t = P_{t+\Delta t} > 0$ (`USD/BTC`):** Step-closing coupled price after Engine 5 permanent and temporary log-impact, carried forward as $P^{\text{open}}_{t+\Delta t}$.

Within every step, the simulation orchestrator executes six ordered intra-step stages, passing immutable stage outputs forward without backward mutation:

- **`Stage 0` (Exogenous shock driver):** Samples bivariate Gaussian/jump innovations, updates $F_{t+\Delta t}$, and computes $P^{\text{exo}}_t$ and the jump-segmented Brownian-bridge intra-step log-minimum $m^{\text{exo}}_t$.
- **`Stage 1` (Engine 1 — Consensus DAA & block arrivals):** Evaluates current-step block count $K_t$ and any epoch retargets under the **opening** active fleet $H_t = \sum_{i=1}^N h^{\text{act}}_{i,t}$, writing $(k_{t+\Delta t}, D_{k_{t+\Delta t}}, b_{t+\Delta t}, \tau_{\text{epoch},t+\Delta t})$.
- **`Stage 2` (Engine 4 — Fluid-weight fee-market clearing):** Applies any one-time post-activation disallowed-inscription backlog purge ($\pi^{\text{purged}}_t \to \pi^{\text{purged}}_{t+\Delta t}$), clears $K_t$ blocks under opening pre-activation filtering share $\Phi^{\text{filter}}_t$, updates fee thermostat $f_{t+\Delta t}$ and expected per-block fee EMAs $(\hat{r}_{\text{fee},t+\Delta t}, \hat{r}_{\text{ins},t+\Delta t})$, and emits step fee revenues $(R_{\text{fee},t}, R_{\text{fee,ins},t})$.
- **`Stage 3` (Engine 2 — Miner operations, balance-sheet update & proposed dispatch):** Attributes mined BTC under **opening** shares $w^{\text{mine}}_{i,t} = h^{\text{act}}_{i,t}/H_t$ ($0$ if $H_t = 0$), updates Stage 3 balance-sheet state $(L^{\text{miner}}_{i,t+\Delta t}, B_{i,t+\Delta t}, E_{i,t+\Delta t}, E^{\max}_{i,t+\Delta t})$ once per step, and emits transient Stage 5 settlement inputs $(C^{\text{pre}}_{i,t}, \Delta L_{i,t}, \Delta B^{\text{sell}}_{i,t})$ together with **proposed** next-step active hashrate $h^{\text{act,prop}}_{i,t+\Delta t}$.
- **`Stage 4` (Engine 3 — Current-step block-winner pool governance & signaling):** Evaluates entity HHI, Nakamoto Coefficient, censorship probability, and $K_t$ sequential version-bit signaling draws under **opening** pool shares $s_{p,t}$ and opening $w^{\text{mine}}_{i,t}$, writing $(\mathcal{G}_{t+\Delta t}, \Lambda^{\text{sf}}_{t+\Delta t})$ once per step.
- **`Stage 5` (Engine 5 — Liquidity cascade, execution settlement & post-settlement fleet/routing commit):** Sole writer of market/cascade state slices AND sole final writer of post-settlement miner cash $C_{i,t+\Delta t}$, permanent insolvency $\iota_{i,t+\Delta t}$, committed next-step active fleet $h^{\text{act}}_{i,t+\Delta t} = (1 - \iota_{i,t+\Delta t}) h^{\text{act,prop}}_{i,t+\Delta t}$, next-step pool shares $s_{p,t+\Delta t}$, and next-step pre-activation template-filtering share $\Phi^{\text{filter}}_{t+\Delta t}$.

The complete Markov state vector at the start of step $t$ is

$$S_t = \Bigl(X_t,\, \{X_{t-\ell\Delta t}\}_{\ell=1}^{K_{\text{hist}}},\, P^{\text{exo}}_{t-\Delta t},\, F_t,\, \mathcal{R}_t,\, \sigma_{\text{real},t},\, k_t,\, D_{k_t},\, b_t,\, \tau_{\text{epoch},t},\, Q_{\text{mon},t},\, Q_{\text{ins},t},\, f_t,\, \hat{r}_{\text{fee},t},\, \hat{r}_{\text{ins},t},\, \pi^{\text{purged}}_t,\, \{L^{\text{miner}}_{i,t},\, B_{i,t},\, E_{i,t},\, E^{\max}_{i,t},\, C_{i,t},\, \iota_{i,t},\, h^{\text{act}}_{i,t}\}_{i=1}^{N},\, \mathcal{G}_t,\, \Lambda^{\text{sf}}_t,\, \{s_{p,t}\}_{p=1}^{P_{\text{pool}}},\, \Phi^{\text{filter}}_t,\, A^{\text{ETF}}_t,\, A^{\text{basis}}_t,\, b^{\text{fut}}_t,\, O^{\text{deriv}}_t,\, I_{\text{OTC},t},\, \psi^{\text{temp}}_t,\, \{B^{\text{corp}}_{m,t},\, L^{\text{conv}}_{m,t},\, L^{\text{sec}}_{m,t},\, C^{\text{corp}}_{m,t},\, E^{\text{corp}}_{m,t},\, U^{\text{idx}}_{m,t}\}_{m=1}^{M_{\text{corp}}}\Bigr).$$

Table 1 specifies every Markov state vector slice, physical unit, single owning writer stage, and step-zero reset/warm-up rule.

**Table 1.** Complete Markov state vector slices, units, single-writer ownership, and warm-up initialization. `State slice` groups the subsystem variables, `Symbols and physical units` lists every dynamic variable and its unit, `Owning writer stage` identifies the unique pipeline stage that mutates the slice, and `Path-zero reset and warm-up rule` specifies how each slice initializes at the start of every Monte Carlo path.

| State slice | Symbols and physical units | Owning writer stage | Path-zero reset and warm-up rule |
|---|---|---|---|
| Market and return history | $X_t, X_{t-\ell\Delta t}$, $P^{\text{exo}}_{t-\Delta t}$, $F_t$, $\mathcal{R}_t$, $\sigma_{\text{real},t}$ (`yr^-1/2`) | Stage 0 ($F_t$); Stage 5 (rest) | $X_{-k} = X_0 = \ln P_0$; $P^{\text{exo}}_{-\Delta t} = P_0$; $F_0 = 1$; $\mathcal{R}_0$ gives $\sigma_{\text{real},0} = \sigma_P$ |
| Engine 1 (Consensus DAA) | $k_t \in \mathbb{N}_0$, $D_{k_t} \ge D_{\min}$ ($H^{\text{eq}}_{k_t}$ `EH/s`), $b_t < N_{\text{epoch}}$, $\tau_{\text{epoch},t}$ (`s`) | Stage 1 | $k_0 = 0$, $D_0 \ge D_{\min}$ from config, $(b_0, \tau_{\text{epoch},0})$ from config (`b_0 = 0 <=> tau_{epoch,0} = 0`) |
| Engine 4 (Fee thermostat) | $Q_{\text{mon},t}, Q_{\text{ins},t}$ (`WU`), $f_t$ (`sat/vB`), $\hat{r}_{\text{fee},t}, \hat{r}_{\text{ins},t}$ (`BTC/blk`), $\pi^{\text{purged}}_t$ | Stage 2 | Initial backlogs, $f_0 \ge f_{\min}$, and fee EMAs from config; $\pi^{\text{purged}}_0 = \Lambda^{\text{sf}}_0$ |
| Engine 2 (Stage 3 slice) | $L^{\text{miner}}_{i,t}$ (`USD`), $B_{i,t}$ (`BTC`), $E_{i,t}, E^{\max}_{i,t}$ | Stage 3 | Config revolver debt and BTC treasury; $E_{i,0} = E^{\max}_{i,0} = 1$ |
| Engine 2 (Post-settlement fleet) | $C_{i,t}$ (`USD`), $\iota_{i,t} \in \{0,1\}$, $h^{\text{act}}_{i,t}$ (`EH/s`) | Stage 5 | Config initial cash; $\iota_{i,0} = 0$; $h^{\text{act}}_{i,0} = \alpha^{\text{init}}_i h^{\text{inst}}_i$ ($H_0 > 0$) |
| Engine 3 (Signaling slice) | $\mathcal{G}_t \in \{0,1\}^{W_{\text{sig}}}$, $\Lambda^{\text{sf}}_t \in \{0,1\}$ | Stage 4 | Deterministic FIFO ring $\mathcal{G}_0$ from $g_0 \in [0, W_{\text{sig}}]$; $\Lambda^{\text{sf}}_0 = \mathbb{I}[g_0 / W_{\text{sig}} \ge \theta_{\text{act}}]$ |
| Engine 3 (Post-settlement routing) | $s_{p,t} \in [0, 1]$ (`null` if $H_t = 0$), $\Phi^{\text{filter}}_t \in [0,1)$ | Stage 5 | $s_{p,0}$ from $h^{\text{act}}_{i,0}, W_{i,p}$; $\Phi^{\text{filter}}_0$ from $s_{p,0}, \Lambda^{\text{sf}}_0$ (see below) |
| Engine 5 (Flows and OTC) | $A^{\text{ETF}}_t, A^{\text{basis}}_t, O^{\text{deriv}}_t, I_{\text{OTC},t}$ (`BTC`), $b^{\text{fut}}_t$ (`pct/yr`), $\psi^{\text{temp}}_t$ | Stage 5 | Every stock, basis, OI, OTC use, and $\psi^{\text{temp}}_0$ resets from config |
| Engine 5 (Treasuries $1..M_{\text{corp}}$) | $B^{\text{corp}}_{m,t}$ (`BTC`), $L^{\text{conv}}_{m,t}, L^{\text{sec}}_{m,t}, C^{\text{corp}}_{m,t}, E^{\text{corp}}_{m,t}, U^{\text{idx}}_{m,t}$ (`USD`) | Stage 5 | Config BTC, debt, cash, $E^{\text{corp}}_{m,0}$ (see below), and $U^{\text{idx}}_{m,0} = 0$ |

Every Monte Carlo path $m \in \{0, \dots, M-1\}$ resets the entire state vector $S_0$ identically from the validated scenario configuration before executing step $t = 0$. Specifically, $X_{-k} = X_0 = \ln P_0$ for all $t - k\Delta t \le 0$ (`USD/BTC`); the realized-volatility ring buffer $\mathcal{R}_0$ has length $K_{\text{vol}} = \max(1, \lceil 24 W_{\text{vol}} / \Delta t_h \rceil)$ initialized with $\sigma_P^2 \Delta t_{\text{yr}}$ in every slot so $\sigma_{\text{real},0} = \sigma_P$ identically; $\mathcal{G}_0 = (0_{1..W_{\text{sig}}-g_0}, 1_{1..g_0})$ fills the oldest $W_{\text{sig}} - g_0$ slots with `0` and the most recent $g_0$ slots with `1` from `initial_signaled_blocks_in_window`; $\Phi^{\text{filter}}_0 = (1 - \Lambda^{\text{sf}}_0)\sum_{p \in \mathcal{P}_{\text{filter}}} s_{p,0}(1 - \theta^{\text{SV2}}_p)\psi_{\text{filter}}$; and corporate treasury equity initializes to $E^{\text{corp}}_{m,0} = \operatorname{mNAV}^{\text{gross}}_{m,0} B^{\text{corp}}_{m,0} P_0$.

### 2.2 Stage 0: Exogenous bivariate jump-diffusion and jump-segmented Brownian-bridge low

Stage 0 drives exogenous spot BTC return $\Delta \ln P^{\text{exo}}_t$ and AI/HPC equity factor return $\Delta \ln F_t$ via a correlated bivariate Merton jump-diffusion with shared compound-Poisson jumps. Independent standard normal innovations $\epsilon_{1,t}, \epsilon_{2,t} \sim \mathcal{N}(0, 1)$ are correlated via Cholesky decomposition with $\rho \in [-1, 1]$ (valid including the singular limits $\rho = \pm 1$; $\rho$ governs diffusion correlation only, whereas unconditional return correlation also reflects shared jumps):

$$Z_{P,t} = \epsilon_{1,t}, \qquad Z_{F,t} = \rho\,\epsilon_{1,t} + \sqrt{1 - \rho^2}\,\epsilon_{2,t}.$$

Shared jump counts $J_t \sim \operatorname{Poisson}(\lambda_J \Delta t_{\text{yr}})$ ($\lambda_J \ge 0$ in $\text{yr}^{-1}$) produce independent log-jumps $Y_j \sim \mathcal{N}(\mu_J, \sigma_J^2)$ for $j = 1, \dots, J_t$, where $\mu_J$ and $\sigma_J \ge 0$ are dimensionless log-return parameters and $\beta_{J,\text{AI}}$ is the dimensionless AI co-jump sensitivity. Both $\mu_P$ (`btc_drift_annual`) and $\mu_F$ (`ai_equity_drift_annual`) in $\text{yr}^{-1}$ are defined as **compensated proportional expected level-growth rates** under the isolated exogenous process, subtracting $\kappa_J = \exp(\mu_J + \tfrac{1}{2}\sigma_J^2) - 1$ from BTC and the exact AI co-jump compensator $\kappa_{J,\text{AI}} = \exp(\beta_{J,\text{AI}}\mu_J + \tfrac{1}{2}\beta_{J,\text{AI}}^2\sigma_J^2) - 1$ from $F_t$:

$$\Delta \ln P^{\text{exo}}_t = \left(\mu_P - \tfrac{1}{2}\sigma_P^2 - \lambda_J \kappa_J\right)\Delta t_{\text{yr}} + \sigma_P \sqrt{\Delta t_{\text{yr}}}\, Z_{P,t} + \sum_{j=1}^{J_t} Y_j,$$

$$\Delta \ln F_t = \left(\mu_F - \tfrac{1}{2}\sigma_F^2 - \lambda_J \kappa_{J,\text{AI}}\right)\Delta t_{\text{yr}} + \sigma_F \sqrt{\Delta t_{\text{yr}}}\, Z_{F,t} + \beta_{J,\text{AI}} \sum_{j=1}^{J_t} Y_j,$$

so $\mathbb{E}[P^{\text{exo}}_t / P^{\text{open}}_t] = \exp(\mu_P \Delta t_{\text{yr}})$ and $\mathbb{E}[F_{t+\Delta t} / F_t] = \exp(\mu_F \Delta t_{\text{yr}})$ hold identically for all $\lambda_J, \sigma_J, \beta_{J,\text{AI}}$. Stage 0 sets $P^{\text{exo}}_t = P^{\text{open}}_t \exp(\Delta \ln P^{\text{exo}}_t)$ and $F_{t+\Delta t} = F_t \exp(\Delta \ln F_t)$.

To observe intra-step drawdowns at any step size $\Delta t_h \in (0, 24]$ without sub-stepping bias or jump-order ambiguity, Stage 0 evaluates exact conditional jump-time-segmented Brownian bridges on $[0, \Delta t_{\text{yr}}]$. Define diffusive drift $\mu_{\text{dd}} = \mu_P - \tfrac{1}{2}\sigma_P^2 - \lambda_J\kappa_J$ and total diffusive increment $\Delta x^{\text{diff}}_t = \mu_{\text{dd}}\Delta t_{\text{yr}} + \sigma_P\sqrt{\Delta t_{\text{yr}}}\,Z_{P,t}$. For any continuous diffusive segment starting at $x_a$, ending pre-jump at $x_b^-$, with variance $v \ge 0$ and uniform $U \in (0, 1]$, the exact Brownian-bridge minimum is

$$m_{\text{BB}}(x_a, x_b^-, v, U) = \begin{cases} \min(x_a, x_b^-), & v = 0, \\[4pt] \tfrac{1}{2}\!\left((x_a + x_b^-) - \sqrt{(x_b^- - x_a)^2 - 2 v \ln U}\right), & v > 0. \end{cases}$$

Stage 0 draws $U^{\text{bridge}}_t \sim \operatorname{Uniform}(0, 1)$ and branches on $J_t$:

1. **Zero jumps ($J_t = 0$):** Consumes zero extra PRNG draws and sets $m^{\text{exo}}_t = m_{\text{BB}}(0,\, \Delta x^{\text{diff}}_t,\, \sigma_P^2 \Delta t_{\text{yr}},\, U^{\text{bridge}}_t) \le \min(0, \Delta \ln P^{\text{exo}}_t)$.
2. **One or more jumps ($J_t \ge 1$):** Draws $J_t$ uniform jump-time fractions $V_1, \dots, V_{J_t} \sim \operatorname{Uniform}(0, 1)$ and sorts them into $0 = u_0 \le u_{(1)} \le \dots \le u_{(J_t)} \le u_{J_t+1} = 1$ with $\delta u_r = u_{(r)} - u_{(r-1)} \ge 0$. Conditioned on $x^{\text{diff}}_0 = 0$ and $x^{\text{diff}}_{J_t+1} = \Delta x^{\text{diff}}_t$, Stage 0 samples interior diffusive bridge points for $r = 1, \dots, J_t$ using $Z^{\text{seg}}_r \sim \mathcal{N}(0, 1)$: with $\alpha_r = \delta u_r / (1 - u_{(r-1)})$ when $u_{(r-1)} < 1$ (and $\alpha_r = 1$ if $u_{(r-1)} = 1$),

$$x^{\text{diff}}_r = x^{\text{diff}}_{r-1} + \alpha_r\bigl(\Delta x^{\text{diff}}_t - x^{\text{diff}}_{r-1}\bigr) + \sigma_P\sqrt{\Delta t_{\text{yr}}\,\delta u_r (1 - \alpha_r)}\, Z^{\text{seg}}_r.$$

With cumulative prior jump sum $S^{\text{jump}}_{r-1} = \sum_{j=1}^{r-1} Y_j$ ($S^{\text{jump}}_0 = 0$), segment $r \in \{1, \dots, J_t+1\}$ starts at $x^+_{r-1} = x^{\text{diff}}_{r-1} + S^{\text{jump}}_{r-1}$, ends pre-jump at $x^-_r = x^{\text{diff}}_r + S^{\text{jump}}_{r-1}$ with variance $v_r = \sigma_P^2 \Delta t_{\text{yr}}\,\delta u_r$, and attains segment minimum $m_r = m_{\text{BB}}(x^+_{r-1}, x^-_r, v_r, U^{\text{seg}}_r)$ (setting $U^{\text{seg}}_1 = U^{\text{bridge}}_t$ and drawing $U^{\text{seg}}_2, \dots, U^{\text{seg}}_{J_t+1} \sim \operatorname{Uniform}(0, 1)$). The exact intra-step log-minimum is

$$m^{\text{exo}}_t = \min\!\left(0,\, \min_{1 \le r \le J_t+1} m_r,\, x^{\text{diff}}_{J_t} + S^{\text{jump}}_{J_t}\right) \le \min\bigl(0, \Delta \ln P^{\text{exo}}_t\bigr),$$

yielding relative intra-step drawdown $d^{\text{intra}}_t = 1 - \exp(m^{\text{exo}}_t) \in [0, 1)$ passed to Engine 5 derivatives liquidation triggers while preserving opposite jump-order asymmetry (`(-0.20, +0.20)` vs. `(+0.20, -0.20)`).

### 2.3 Engine 1: Conditional Poisson arrival splitting, zero-hashrate halt, and DAA window

Equilibrium network hashrate at epoch $k$ is derived authoritatively from consensus difficulty $D_k \ge D_{\min}$ (`initial_difficulty` $D_0 \ge D_{\min}$, `minimum_difficulty_floor` $D_{\min} \ge 1$) and nominal target block interval $\tau_0 > 0$ (`target_block_seconds`):

$$H^{\text{eq}}_k = \frac{D_k \cdot 2^{32}}{\tau_0 \cdot 10^{18}} \quad (\text{EH/s}).$$

The runtime loader cross-checks relative agreement of `initial_equilibrium_hashrate_ehs` against $H^{\text{eq}}_0$ within declared `equilibrium_hashrate_rel_tol` ($\varepsilon_{\text{eq}}$). Initial intra-epoch state satisfies $0 \le b_0 < N_{\text{epoch}}$ with step-zero boundary consistency: initialization at a block-arrival boundary enforces $b_0 = 0 \iff \tau_{\text{epoch},0} = 0.0$, while intra-epoch initialization ($1 \le b_0 < N_{\text{epoch}}$) requires $\tau_{\text{epoch},0} > 0$.

Holding step-opening active network hashrate $H_t = \sum_{i=1}^N h^{\text{act}}_{i,t}$ fixed across $[t, t + \Delta t_{\text{sec}})$, Stage 1 advances block arrivals and difficulty retargets by exact conditional exponential interarrival splitting:

1. Initialize residual step time $r \leftarrow \Delta t_{\text{sec}}$ and step block count $K_t \leftarrow 0$.
2. **Total shutdown ($H_t = 0$):** Set $K_t = 0$, $b_{t+\Delta t} = b_t$, $D_{k_{t+\Delta t}} = D_{k_t}$, $\tau_{\text{epoch},t+\Delta t} = \tau_{\text{epoch},t} + \Delta t_{\text{sec}}$, and confirmation latency $T_z(0) = +\infty$ (emitted in outputs as JSON `null` with `chain_halted = true`), consuming zero PRNG draws.
3. **Positive hashrate ($H_t > 0$):** While $r > 0$, evaluate $\lambda_{\text{blk}}(D_k) = (H_t / H^{\text{eq}}_k) / \tau_0 > 0$, draw $\delta\tau = -\ln(U_{\text{blk}}) / \lambda_{\text{blk}}(D_k)$ from Stage 1's dedicated stream, advance $\tau_{\text{epoch}} \leftarrow \tau_{\text{epoch}} + r$ and exit if $\delta\tau > r$, or otherwise set $r \leftarrow r - \delta\tau$, $\tau_{\text{epoch}} \leftarrow \tau_{\text{epoch}} + \delta\tau$, $K_t \leftarrow K_t + 1$, $b \leftarrow b + 1$, and trigger a difficulty retarget whenever $b = N_{\text{epoch}}$.

Whenever $b = N_{\text{epoch}}$ inside the loop, Stage 1 records $\tau_{\text{realized},k} = \tau_{\text{epoch}} > 0$, updates difficulty with the consensus retarget clamp ($c_{\min} \in (0, 1]$, $c_{\max} \ge 1$) and declared floor $D_{\min} \ge 1$ (`minimum_difficulty_floor`), resets $b \leftarrow 0$ and $\tau_{\text{epoch}} \leftarrow 0$, increments $k \leftarrow k + 1$, recomputes $H^{\text{eq}}_k$, and continues until $r = 0$:

$$D_{k+1} = \max\!\left(D_{\min},\, D_k \cdot \operatorname{clamp}\!\left(\frac{N_{\text{epoch}} \tau_0}{\tau_{\text{realized},k}},\, c_{\min},\, c_{\max}\right)\right).$$

This event-splitting transition supports zero, one, or multiple retargets inside a single step. The scenario-contract step bound $\Delta t_{\text{sec}} \le N_{\text{epoch}} \tau_0 / c_{\max}$ serves as an operating resolution policy rather than a physical lower bound on stochastic Poisson epoch duration. As a consensus abstraction note, Bitcoin Core computes epoch timespans across `2015` inter-block timestamp gaps (`N_epoch - 1`) and quantizes the proof-of-work target into 32-bit compact `nBits`, introducing an expected `~0.05%` interval difference at `2016`-block epochs.

Engine 1 tracks two distinct security metrics under positive active hashrate ($H_t > 0$, $\phi_t = H_t / H^{\text{eq}}_{k_t} > 0$) with attacker margin $\epsilon > 0$:

1. **Instantaneous throughput barrier:** The minimum physical hashrate required to sustain a majority attack falls immediately with miner curtailment to $H^{\text{min}}_{\text{att}}(t) = (1 + \epsilon) H_t$ (`EH/s`), while idle fleet capacity $H_{\text{idle},t} = \sum_{i=1}^N (1 - \iota_{i,t})(h^{\text{inst}}_i - h^{\text{act}}_{i,t})$ expands simultaneously.
2. **Confirmation latency and single-regime expected work:** Within a single difficulty regime $D_k$, expected wall-clock confirmation latency for $z$ confirmations dilates to $T_z(t) = z \tau_0 / \phi_t$ (`s`), and expected hashes expended by an attacker matching $(1 + \epsilon) H_t$ over $T_z(t)$ equal $W_{\text{att}}(z) = (1 + \epsilon) z H^{\text{eq}}_k \cdot 10^{18} \tau_0$ (`hashes`, where $1\,\text{EH} = 10^{18}$ hashes). This fixed-$D_k$ expected-work proxy applies strictly to single-regime horizons and does not represent an exact double-spend catch-up probability; once downward retargeting ($D_{k+1} < D_k$) executes, $W_{\text{att}}(z)$ drops proportionally to $D_{k+1} / D_k$ as confirmation times re-normalize toward $z \tau_0$.

### 2.4 Engine 4: Fluid-weight priority fee clearing, eviction, and sat/vB revenue rule

Monetary transactions ($c = \text{mon}$, unit weight $w_{\text{mon}}$ `WU`) and data/inscription payloads ($c = \text{ins}$, unit weight $w_{\text{ins}}$ `WU`, with $0 < w_c \le W_{\text{eff}}$) arrive against continuous fluid weight queues $Q_{\text{mon},t}, Q_{\text{ins},t} \ge 0$ (`WU`) initialized from `(initial_monetary_backlog_wu, initial_inscription_backlog_wu)` and `initial_clearing_fee_sat_per_vb` $f_0 \ge f_{\min}$. Arrival intensities (`tx/s`) respond elastically to the prior clearing fee $f_t$ (`sat/vB`):

$$\lambda_{\text{mon}}(f_t) = \lambda_{\text{mon},0} \cdot \left(1 + \frac{f_t}{f_{\text{ref}}}\right)^{-\varepsilon_{\text{mon}}}, \qquad \lambda^{\text{eff}}_{\text{ins},t} = \bigl(1 - \Lambda^{\text{sf}}_t \psi_{\text{filter}}\bigr)\,\lambda_{\text{ins},0} \cdot \left(1 + \frac{f_t}{f_{\text{ref}}}\right)^{-\varepsilon_{\text{ins}}}, \qquad \varepsilon_{\text{ins}} > \varepsilon_{\text{mon}} > 0.$$

Stage 2 draws stochastic arrivals $A_{\text{mon},t} \sim \operatorname{Poisson}(\lambda_{\text{mon}}(f_t)\Delta t_{\text{sec}})$ and $A_{\text{ins},t} \sim \operatorname{Poisson}(\lambda^{\text{eff}}_{\text{ins},t}\Delta t_{\text{sec}})$ on its dedicated PRNG stream. When consensus activation first enters force ($\Lambda^{\text{sf}}_t = 1$ with $\pi^{\text{purged}}_t = 0$), Stage 2 executes a one-time backlog purge of disallowed queued inscriptions via $\eta^{\text{purge}}_t = 1 - \psi_{\text{filter}}$ and sets $\pi^{\text{purged}}_{t+\Delta t} = 1$; on all other steps, $\eta^{\text{purge}}_t = 1$ and $\pi^{\text{purged}}_{t+\Delta t} = \pi^{\text{purged}}_t$, so surviving valid queued inscriptions are never haircut repeatedly across subsequent active steps. Pre-clearing queue weights are therefore

$$\tilde{Q}_{\text{mon},t} = Q_{\text{mon},t} + A_{\text{mon},t} w_{\text{mon}}, \qquad \tilde{Q}_{\text{ins},t} = \eta^{\text{purge}}_t Q_{\text{ins},t} + A_{\text{ins},t} w_{\text{ins}}.$$

Effective per-block user service budget is $W_{\text{eff}} = W_{\max} - W_{\text{res}} > 0$, deducting header/coinbase reserve `reserved_header_coinbase_wu` $W_{\text{res}} \ge 0$. Prior to activation ($\Lambda^{\text{sf}}_t = 0$), template-filtering pools reduce effective inscription block service capacity via Stage 5's committed $\Phi^{\text{filter}}_t \in [0, 1)$, whereas after activation ($\Lambda^{\text{sf}}_t = 1$), $\Phi^{\text{filter}}_t = 0$ because disallowed inscriptions are already excluded from admission and purged once at activation:

$$S_{\text{mon},t} = \min\bigl(\tilde{Q}_{\text{mon},t},\, K_t W_{\text{eff}}\bigr), \qquad C^{\text{ins}}_t = (1 - \Phi^{\text{filter}}_t)\bigl(K_t W_{\text{eff}} - S_{\text{mon},t}\bigr) \ge 0, \qquad S_{\text{ins},t} = \min\bigl(\tilde{Q}_{\text{ins},t},\, C^{\text{ins}}_t\bigr).$$

Residual weights $Q^{\text{res}}_{c,t} = \tilde{Q}_{c,t} - S_{c,t}$ undergo head-of-line preservation and lower-bid inscription-first tail eviction whenever total residual weight exceeds $M_{\max}$ (`mempool_eviction_limit_wu`):

$$Q_{\text{mon},t+\Delta t} = \min\bigl(Q^{\text{res}}_{\text{mon},t},\, M_{\max}\bigr), \qquad Q_{\text{ins},t+\Delta t} = \min\bigl(Q^{\text{res}}_{\text{ins},t},\, M_{\max} - Q_{\text{mon},t+\Delta t}\bigr).$$

Using $1\,\text{vB} = 4\,\text{WU}$ and $1\,\text{BTC} = 10^8\,\text{sat}$ with monetary priority premium $\pi_{\text{mon}} \ge 0$ (`monetary_priority_fee_premium`), clearing fee rates are $f^{\text{mon}}_t = f_t(1 + \pi_{\text{mon}})$ and $f^{\text{ins}}_t = f_t$, yielding exact step fee revenues (`BTC`):

$$R_{\text{fee},c,t} = \frac{S_{c,t}}{4} \cdot f^c_t \cdot 10^{-8}, \qquad R_{\text{fee},t} = R_{\text{fee,mon},t} + R_{\text{fee,ins},t}.$$

Backlog-in-blocks ratio $b^{\text{blk}}_{t+\Delta t} = (Q_{\text{mon},t+\Delta t} + Q_{\text{ins},t+\Delta t}) / W_{\text{eff}} \in [0, M_{\max}/W_{\text{eff}}]$ updates the clearing fee thermostat $f_{t+\Delta t} = f_{\min} + f_{\text{ref}} (b^{\text{blk}}_{t+\Delta t})^{\kappa_{\text{fee}}}$. Rolling expected per-block fee EMAs $\hat{r}_{\text{fee},t+\Delta t}$ and $\hat{r}_{\text{ins},t+\Delta t}$ (`BTC/block`) update with smoothing weight $\alpha_{\text{fee}} \in (0, 1]$ whenever $K_t > 0$ and hold unchanged when $K_t = 0$, preventing empty-block steps from collapsing expected next-block fees to zero:

$$\hat{r}_{\text{fee},t+\Delta t} = \begin{cases} (1 - \alpha_{\text{fee}})\hat{r}_{\text{fee},t} + \alpha_{\text{fee}}\dfrac{R_{\text{fee},t}}{K_t}, & K_t > 0, \\[6pt] \hat{r}_{\text{fee},t}, & K_t = 0, \end{cases} \qquad \hat{r}_{\text{ins},t+\Delta t} = \begin{cases} (1 - \alpha_{\text{fee}})\hat{r}_{\text{ins},t} + \alpha_{\text{fee}}\dfrac{R_{\text{fee,ins},t}}{K_t}, & K_t > 0, \\[6pt] \hat{r}_{\text{ins},t}, & K_t = 0. \end{cases}$$

### 2.5 Engine 2: Expected-revenue miner dispatch, PPA modes, conserved balance sheets, and insolvency

Each miner cohort $i \in \{1, \dots, N\}$ separates `installed_hashrate_ehs` ($h^{\text{inst}}_i > 0$) from `initial_active_fraction` ($\alpha^{\text{init}}_i \in [0, 1]$, initializing $h^{\text{act}}_{i,0} = \alpha^{\text{init}}_i h^{\text{inst}}_i$). Stressed late-2026 scenarios initialize loss-making tiers with $\alpha^{\text{init}}_i < 1$ rather than suffering an artificial step-zero curtailment cliff, whereas calm reference scenarios configure break-even tariffs/hashprice with $\alpha^{\text{init}}_i = 1$.

Since $1\,\text{EH/s} = 10^6\,\text{TH/s}$ and $1\,\text{MW} = 10^6\,\text{J/s}$, active load is $L_{i,t} = h^{\text{act}}_{i,t} \eta_i$ (`MW`), active energy is $E^{\text{act}}_{i,t} = L_{i,t}\Delta t_h$ (`MWh`), and solvent curtailed energy is $E^{\text{curt}}_{i,t} = (1 - \iota_{i,t})(h^{\text{inst}}_i - h^{\text{act}}_{i,t})\eta_i\Delta t_h$ (`MWh`). When $H_t > 0$, cohort mining share is $w^{\text{mine}}_{i,t} = h^{\text{act}}_{i,t} / H_t$ ($0$ when $H_t = 0$), earning gross mined BTC $\Delta B^{\text{mine}}_{i,t} = w^{\text{mine}}_{i,t}(K_t S_{\text{sub}} + R_{\text{fee},t})$. A configured operating liquidation fraction $\theta^{\text{sell,op}}_i \in [0, 1]$ (`operating_btc_liquidation_fraction`) converts immediately to operating USD cash at $P^{\text{exo}}_t$ while retaining $(1 - \theta^{\text{sell,op}}_i)\Delta B^{\text{mine}}_{i,t}$ in cohort BTC inventory.

Net energy cashflow $\operatorname{CF}^{\text{energy}}_{i,t}$ (`USD`) and marginal dispatch cutoff $p^{\text{cutoff}}_i$ (`USD/MWh`) follow one of three explicit `curtailment_payoff_mode` contracts:

1. **`avoided_tariff_only`:** Net energy cashflow $\operatorname{CF}^{\text{energy}}_{i,t} = -p^{\text{elec}}_i E^{\text{act}}_{i,t}$, with marginal cutoff $p^{\text{cutoff}}_i = p^{\text{elec}}_i$.
2. **`additive_credit`:** Demand-response credit paid in addition to avoided electricity purchase, giving $\operatorname{CF}^{\text{energy}}_{i,t} = -p^{\text{elec}}_i E^{\text{act}}_{i,t} + p^{\text{curt}}_i E^{\text{curt}}_{i,t}$ and marginal opportunity-cost cutoff $p^{\text{cutoff}}_i = p^{\text{elec}}_i + p^{\text{curt}}_i$.
3. **`strike_replacement`:** Fixed take-or-pay power resold at strike $p^{\text{curt}}_i$, giving $\operatorname{CF}^{\text{energy}}_{i,t} = -p^{\text{elec}}_i(E^{\text{act}}_{i,t} + E^{\text{curt}}_{i,t}) + p^{\text{curt}}_i E^{\text{curt}}_{i,t}$ and marginal cutoff $p^{\text{cutoff}}_i = p^{\text{curt}}_i$.

To prevent empty-block Poisson noise from falsely curtailing economic capacity or stranding idle cohorts at $L_{i,t} = 0$, dispatch compares **conditional expected gross mining revenue per `MWh`** — evaluated using post-Stage-1 equilibrium hashrate $H^{\text{eq}}_{k_{t+\Delta t}}$ and post-Stage-2 expected fee EMA $\hat{r}_{\text{fee},t+\Delta t}$ — against $p^{\text{cutoff}}_i$ with restart hysteresis $h^{\text{hyst}}_i \ge 0$ (`restart_hysteresis_usd_per_mwh`):

$$\widehat{\operatorname{Rev}}^{\text{MWh}}_{i,t} = \frac{3600 \bigl(S_{\text{sub}} + \hat{r}_{\text{fee},t+\Delta t}\bigr) P^{\text{exo}}_t}{\tau_0 H^{\text{eq}}_{k_{t+\Delta t}} \eta_i} \quad (\text{USD/MWh}).$$

For solvent cohorts ($\iota_{i,t} = 0$), Stage 3 emits **proposed** next-step active hashrate (cleanly restarting idle cohorts even from total network curtailment $H_t = 0$ whenever $\widehat{\operatorname{Rev}}^{\text{MWh}}_{i,t} \ge p^{\text{cutoff}}_i + h^{\text{hyst}}_i$, and setting $h^{\text{act,prop}}_{i,t+\Delta t} = 0$ when $\iota_{i,t} = 1$):

$$h^{\text{act,prop}}_{i,t+\Delta t} = \begin{cases} 0, & \iota_{i,t} = 1 \text{ or } \widehat{\operatorname{Rev}}^{\text{MWh}}_{i,t} < p^{\text{cutoff}}_i, \\ h^{\text{inst}}_i, & \iota_{i,t} = 0 \text{ and } \widehat{\operatorname{Rev}}^{\text{MWh}}_{i,t} \ge p^{\text{cutoff}}_i + h^{\text{hyst}}_i, \\ h^{\text{act}}_{i,t}, & \text{otherwise.} \end{cases}$$

Cohort equity index updates once per step from opening $E_{i,t}$ to closing $E_{i,t+\Delta t}$ (never indexing $t - \Delta t$ on step $0$) using the non-overlapping exogenous-mark log-return $\Delta \ln P^{\text{step}}_t = \ln(P^{\text{exo}}_t / P^{\text{exo}}_{t-\Delta t})$ (which captures the prior step's liquidity impact plus the current step's exogenous innovation without double counting) and $\Delta \ln F_t$:

$$E_{i,t+\Delta t} = E_{i,t} \exp\bigl(\beta_{i,\text{BTC}} \Delta \ln P^{\text{step}}_t + \beta_{i,\text{AI}} \Delta \ln F_t\bigr), \qquad E^{\max}_{i,t+\Delta t} = \max\bigl(E^{\max}_{i,t}, E_{i,t+\Delta t}\bigr), \qquad d^{\text{eq}}_{i,t+\Delta t} = \ln\frac{E^{\max}_{i,t+\Delta t}}{E_{i,t+\Delta t}} \ge 0.$$

AI/HPC colocation net cashflow equals $(1 - \iota_{i,t}) R^{\text{AI}}_i \Delta t_{\text{day}}(1 - \chi_{i,t}\xi_i)$, where counterparty distress indicator $\chi_{i,t} = \mathbb{I}[F_{t+\Delta t} < \theta_{\text{cp},i}]$ applies haircut $\xi_i \in [0, 1]$. Pre-financing USD cash freezes at $C_{i,t}$ once permanently insolvent ($\iota_{i,t} = 1$) and otherwise accrues operating net cashflows:

$$C^{\text{pre}}_{i,t} = C_{i,t} + (1 - \iota_{i,t})\Bigl(\theta^{\text{sell,op}}_i \Delta B^{\text{mine}}_{i,t} P^{\text{exo}}_t + \operatorname{CF}^{\text{energy}}_{i,t} + R^{\text{AI}}_i \Delta t_{\text{day}}(1 - \chi_{i,t}\xi_i) - (\operatorname{Opex}^{\text{fix}}_i + D^{\text{serv}}_i)\Delta t_{\text{day}}\Bigr).$$

Whenever $\iota_{i,t} = 0$ and $C^{\text{pre}}_{i,t} < C^{\min}_i$, credit-eligible cohort $i$ first accesses its USD credit revolver via the closed piecewise draw rule

$$\Delta L_{i,t} = \begin{cases} \min\!\bigl(C^{\min}_i - C^{\text{pre}}_{i,t},\; L^{\max}_i - L^{\text{miner}}_{i,t}\bigr), & \iota_{i,t} = 0 \;\land\; C^{\text{pre}}_{i,t} < C^{\min}_i \;\land\; d^{\text{eq}}_{i,t+\Delta t} \le \delta_{\text{refi},i} \;\land\; L^{\text{miner}}_{i,t} < L^{\max}_i, \\[4pt] 0.0, & \text{otherwise,} \end{cases}$$

updating $L^{\text{miner}}_{i,t+\Delta t} = L^{\text{miner}}_{i,t} + \Delta L_{i,t}$ on every branch (so credit-ineligible or cash-sufficient cohorts have $\Delta L_{i,t} = 0.0$ and unchanged debt $L^{\text{miner}}_{i,t+\Delta t} = L^{\text{miner}}_{i,t}$, and insolvent cohorts $\iota_{i,t} = 1$ have $h^{\text{act}}_{i,t} = 0$, $B_{i,t} = 0$, $\Delta L_{i,t} = 0.0$, and neither draw credit nor sell non-existent inventory). Any remaining shortfall $\Delta C^{\text{short}}_{i,t} = (1 - \iota_{i,t})\max(0, C^{\min}_i - C^{\text{pre}}_{i,t} - \Delta L_{i,t})$ triggers a distressed BTC treasury sale order sized at $P^{\text{exo}}_t$:

$$\Delta B^{\text{sell}}_{i,t} = \min\!\left(B_{i,t} + (1 - \theta^{\text{sell,op}}_i)\Delta B^{\text{mine}}_{i,t},\, \frac{\Delta C^{\text{short}}_{i,t}}{P^{\text{exo}}_t}\right),$$

immediately updating Stage 3 inventory $B_{i,t+\Delta t} = B_{i,t} + (1 - \theta^{\text{sell,op}}_i)\Delta B^{\text{mine}}_{i,t} - \Delta B^{\text{sell}}_{i,t}$. Stage 5 is the sole final writer settling cash at realized execution price $P^{\text{exec}}_t$ via $C_{i,t+\Delta t} = C^{\text{pre}}_{i,t} + \Delta L_{i,t} + \Delta B^{\text{sell}}_{i,t} P^{\text{exec}}_t$, evaluating permanent insolvency shutdown $\iota_{i,t+\Delta t} = \mathbb{I}\bigl[\iota_{i,t} = 1 \lor (C_{i,t+\Delta t} < 0 \land B_{i,t+\Delta t} = 0)\bigr]$, and committing next-step active hashrate $h^{\text{act}}_{i,t+\Delta t} = (1 - \iota_{i,t+\Delta t}) h^{\text{act,prop}}_{i,t+\Delta t}$ (strictly distinct from reversible curtailment $\iota_{i,t+\Delta t} = 0$).

### 2.6 Engine 3: Dynamic cohort-to-pool routing, all-template entity bounds, censorship, and signaling feedback

Engine 3 evaluates current-step block-winner pool governance under **opening** active fleet $h^{\text{act}}_{i,t}$ ($H_t$) and **opening** pool shares $s_{p,t}$, while Stage 5 commits next-step pool shares $s_{p,t+\Delta t}$ and outbound template-filtering share $\Phi^{\text{filter}}_{t+\Delta t}$ from post-settlement active hashrates $h^{\text{act}}_{i,t+\Delta t}$. After validating $\lvert\sum_{p=1}^{P_{\text{pool}}} W^{\text{raw}}_{i,p} - 1.0\rvert \le \text{pool\_routing\_row\_sum\_tol}$ and $\lvert\sum_{p=1}^{P_{\text{pool}}} \bar{s}^{\text{raw}}_p - 1.0\rvert \le \text{nominal\_share\_sum\_tol}$, the `M2` scenario loader canonically normalizes every cohort routing row $W_{i,p} = W^{\text{raw}}_{i,p} / \sum_{q=1}^{P_{\text{pool}}} W^{\text{raw}}_{i,q}$ and pool nominal share vector $\bar{s}_p = \bar{s}^{\text{raw}}_p / \sum_{q=1}^{P_{\text{pool}}} \bar{s}^{\text{raw}}_q$ before step-zero consistency checks and simulation. At runtime whenever $H_t > 0$, raw routed pool weight $\tilde{s}_{p,t} = \sum_{i=1}^N h^{\text{act}}_{i,t} W_{i,p} > 0$ normalizes to $s_{p,t} = \tilde{s}_{p,t} / \sum_{q=1}^{P_{\text{pool}}} \tilde{s}_{q,t}$ (`null` when $H_t = 0$).

To account for 100% of block templates when $H_t > 0$, each named template-controlling entity $g \in \{1, \dots, G\}$ combines pool-controlled template share $s_{p,t}(1 - \theta^{\text{SV2}}_p)$ with miner-cohort-negotiated Stratum V2 share $w^{\text{mine}}_{i,t}\sum_{p=1}^{P_{\text{pool}}} W_{i,p}\theta^{\text{SV2}}_p$ via cohort fields `template_entity_id` ($g(i)$) and `is_dispersed_fleet_bucket` ($\text{disp}(i)$):

$$e_{g,t} = \sum_{p:\, g(p)=g,\, \neg\text{res}(p)} s_{p,t}(1 - \theta^{\text{SV2}}_p) + \sum_{i:\, g(i)=g,\, \neg\text{disp}(i)} w^{\text{mine}}_{i,t}\sum_{p=1}^{P_{\text{pool}}} W_{i,p}\theta^{\text{SV2}}_p,$$

$$e_{\text{res},t} = \sum_{p:\, \text{res}(p)} s_{p,t}(1 - \theta^{\text{SV2}}_p) + \sum_{i:\, \text{disp}(i)} w^{\text{mine}}_{i,t}\sum_{p=1}^{P_{\text{pool}}} W_{i,p}\theta^{\text{SV2}}_p, \qquad \sum_{g=1}^G e_{g,t} + e_{\text{res},t} = 1.$$

Engine 3 reports three exact entity HHI bounds in `[0, 1]` decimal units (`HHI_{10k} = 10{,}000 \cdot \operatorname{HHI}` for legacy comparison) with $e_{\max,t} = \max(\{0\} \cup \{e_{g,t}\}_{g=1}^G)$:

$$\operatorname{HHI}^{\text{LB}}_{\text{entity},t} = \sum_{g=1}^G e_{g,t}^2, \qquad \operatorname{HHI}^{\text{UB,disj}}_{\text{entity},t} = \sum_{g=1}^G e_{g,t}^2 + e_{\text{res},t}^2, \qquad \operatorname{HHI}^{\text{UB}}_{\text{entity},t} = \sum_{g=1}^G e_{g,t}^2 + e_{\text{res},t}^2 + 2 e_{\max,t} e_{\text{res},t},$$

corresponding respectively to atomized residual capacity, a single disjoint residual coalition, and the unrestricted adversarial bound allowing unknown residual capacity to overlap the largest named entity. The entity-adjusted Nakamoto Coefficient $\operatorname{NC}_{51\%,t} = \min\{|A| : A \subseteq \{1,\dots,G\},\, \sum_{g \in A} e_{g,t} > 0.50\}$ returns `null` (`no_entity_majority = true`) whenever $\sum_{g=1}^G e_{g,t} \le 0.50$ (such as under high Stratum V2 decentralization or dispersed residual capacity). Under conditional i.i.d. block-winner attribution over horizon $k_{\text{cens}}$ (`censorship_horizon_blocks`), coalition $A$'s probability of excluding a target transaction across $k_{\text{cens}}$ consecutive blocks is $P_{\text{cens}}(A, k_{\text{cens}}) = \bigl(\sum_{g \in A} e_{g,t}\bigr)^{k_{\text{cens}}}$.

Version-bit signaling (`s_{p,t}`) is separated from template control (`1 - \theta^{\text{SV2}}_p`) and evaluated on a consistent per-winning-block basis (`BTC/winning block`) using post-Stage-2 $\hat{r}_{\text{ins},t+\Delta t}$: pool $p$ signals ($\sigma^{\text{sig}}_{p,t} = 1$) if and only if $u^{\text{ideo}}_p > \psi_{\text{filter}} \hat{r}_{\text{ins},t+\Delta t} + c^{\text{switch}}_p$. Aggregate signaling share is explicitly clamped to the unit simplex

$$S^{\text{sig}}_t = \min\!\left(1.0,\, \max\!\left(0.0,\, \sum_{p=1}^{P_{\text{pool}}} s_{p,t}\sigma^{\text{sig}}_{p,t}\right)\right) \in [0, 1]$$

before $\text{sig}_b \sim \operatorname{Bernoulli}(S^{\text{sig}}_t)$ ($b = 1, \dots, K_t$) so neither accepted tolerance slack (`1 + 5e-7`) nor IEEE-754 rounding when all pools signal can produce $S^{\text{sig}}_t > 1$. Each block draw on Stage 4's dedicated PRNG stream shifts $\text{sig}_b$ into FIFO ring $\mathcal{G}$ and immediately sets $\Lambda^{\text{sf}} \leftarrow 1$ whenever $\frac{1}{W_{\text{sig}}}\sum \mathcal{G} \ge \theta_{\text{act}}$. Because $\Lambda^{\text{sf}} = 1$ is absorbing, crossing and later dropping below $\theta_{\text{act}}$ within a multi-block step preserves lock-in into $\Lambda^{\text{sf}}_{t+\Delta t}$.

At the end of Stage 5, next-step raw routed pool weights $\tilde{s}_{p,t+\Delta t} = \sum_{i=1}^N h^{\text{act}}_{i,t+\Delta t} W_{i,p}$, normalized pool shares $s_{p,t+\Delta t}$, and outbound Engine 4 filtering capacity update from post-settlement active fleet $h^{\text{act}}_{i,t+\Delta t}$ ($H_{t+\Delta t} = \sum_{i=1}^N h^{\text{act}}_{i,t+\Delta t}$):

$$s_{p,t+\Delta t} = \begin{cases} \dfrac{\tilde{s}_{p,t+\Delta t}}{\sum_{q=1}^{P_{\text{pool}}} \tilde{s}_{q,t+\Delta t}}, & H_{t+\Delta t} > 0, \\[6pt] \texttt{null}, & H_{t+\Delta t} = 0, \end{cases} \qquad \Phi^{\text{filter}}_{t+\Delta t} = \begin{cases} (1 - \Lambda^{\text{sf}}_{t+\Delta t})\sum_{p \in \mathcal{P}_{\text{filter}}} s_{p,t+\Delta t}(1 - \theta^{\text{SV2}}_p)\psi_{\text{filter}}, & H_{t+\Delta t} > 0, \\[6pt] 0.0, & H_{t+\Delta t} = 0. \end{cases}$$

### 2.7 Engine 5: Closed stock-and-flow cascades, continuous-time OU impact, and settlement

All Engine 5 triggers observe the post-exogenous mark $P^{\text{exo}}_t$, intra-step excursion $m^{\text{exo}}_t$, and lagged return ring buffer $\mathcal{R}_t$, guaranteeing zero intra-step price circularity. Four closed stock-and-flow channels generate raw BTC sell volume $Q^{\text{raw}}_t$.

**Channel 1 — Spot ETF redemptions and futures basis unwinds (disjoint stocks):** With $\ell_{\text{mom}} = 24 W_{\text{mom}} / \Delta t_h = k_- + \alpha_{\text{mom}}$ ($k_- = \lfloor \ell_{\text{mom}} \rfloor$, $\alpha_{\text{mom}} \in [0, 1)$) and pre-origin clamp $X_s = X_0$ for $s \le 0$, the interpolated lagged log-price is $\ln P^{\text{hist}}(t - W_{\text{mom}}) = (1 - \alpha_{\text{mom}}) X_{\max(0, t - k_-\Delta t)} + \alpha_{\text{mom}} X_{\max(0, t - (k_-+1)\Delta t)}$, yielding rolling $W_{\text{mom}}$-day cumulative log-return $R^{(W_{\text{mom}})}_t = \ln P^{\text{exo}}_t - \ln P^{\text{hist}}(t - W_{\text{mom}})$. Spot ETF outflows deplete redeemable stock $A^{\text{ETF}}_t \ge 0$ via $\Delta t$-invariant exponential decay with daily hazard $\lambda^{\text{ETF}}_t = \chi_{\text{ETF}} \max(0, -R^{(W_{\text{mom}})}_t) / \max(A^{\text{ETF}}_t, \varepsilon_{\text{BTC}})$ (`1/day`):

$$Q^{\text{ETF,spot}}_t = A^{\text{ETF}}_t\Bigl(1 - \exp\bigl(-\lambda^{\text{ETF}}_t \Delta t_{\text{day}}\bigr)\Bigr), \qquad A^{\text{ETF}}_{t+\Delta t} = A^{\text{ETF}}_t - Q^{\text{ETF,spot}}_t.$$

Separately, basis arbitrage stock $A^{\text{basis}}_t \ge 0$ (`basis_initial_stock_btc`) unwinds spot hedges whenever annualized futures basis $b^{\text{fut}}_t$ (`pct/yr`, initialized from `initial_futures_basis_annual_pct`) drops below hurdle $b^{\text{hurdle}}$ (`basis_hurdle_annual_pct`), giving $Q^{\text{basis}}_t = \min\bigl(A^{\text{basis}}_t,\, \chi_{\text{basis}}\max(0, b^{\text{hurdle}} - b^{\text{fut}}_t)\Delta t_{\text{day}}\bigr)$ and $A^{\text{basis}}_{t+\Delta t} = A^{\text{basis}}_t - Q^{\text{basis}}_t$, with $Q^{\text{ETF}}_t = Q^{\text{ETF,spot}}_t + Q^{\text{basis}}_t$. Annualized futures basis updates via exact zero-order-hold exponential mean-reversion plus spot return sensitivity:

$$b^{\text{fut}}_{t+\Delta t} = b^{\text{fut}}_{\text{eq}} + e^{-\kappa_{\text{basis}}\Delta t_{\text{day}}}\bigl(b^{\text{fut}}_t - b^{\text{fut}}_{\text{eq}}\bigr) + \beta_{\text{basis}} \Delta \ln P^{\text{step}}_t,$$

parameterized by `equilibrium_futures_basis_annual_pct` ($b^{\text{fut}}_{\text{eq}}$), `basis_reversion_rate_per_day` ($\kappa_{\text{basis}} \ge 0$), and `basis_return_sensitivity_pct` ($\beta_{\text{basis}} \ge 0$), with `min_denominator_btc` ($\varepsilon_{\text{BTC}} > 0$) declared in configuration.

**Channel 2 — Corporate BTC treasury, gross-BTC equity multiple, debt tiers, and continuous disposal hazard:** Each modeled treasury entity $m$ defines its **equity-to-gross-BTC-value multiple** $\operatorname{mNAV}^{\text{gross}}_{m,t} = E^{\text{corp}}_{m,t} / (B^{\text{corp}}_{m,t} P^{\text{exo}}_t)$ when $B^{\text{corp}}_{m,t} > 0$ (`0.0` at $B^{\text{corp}}_{m,t} = 0$) and its **net-debt-to-BTC stress ratio** $\operatorname{LTV}^{\text{net}}_{m,t} = \max(0, L^{\text{conv}}_{m,t} + L^{\text{sec}}_{m,t} - C^{\text{corp}}_{m,t}) / (B^{\text{corp}}_{m,t} P^{\text{exo}}_t)$, distinguishing unsecured convertible debt $L^{\text{conv}}_{m,t}$ from margin-secured debt $L^{\text{sec}}_{m,t}$; `cost_basis_usd_per_btc` serves solely as an accounting unrealized-gain/loss benchmark rather than a liquidation trigger. Secondary-market passive index exclusion outflow $U^{\text{idx,total}}_m$ (`index_exclusion_equity_outflow_usd`) executes uniformly across $[t^{\text{idx,start}}_m,\, t^{\text{idx,start}}_m + W_{\text{idx},m}]$ (`index_exclusion_start_day`, `index_exclusion_window_days`) with step increment $\Delta U^{\text{idx}}_{m,t} = U^{\text{idx,total}}_m \cdot \Delta t^{\text{overlap}}_t / W_{\text{idx},m}$, updating corporate equity from opening $E^{\text{corp}}_{m,t}$ (initialized at $E^{\text{corp}}_{m,0} = \operatorname{mNAV}^{\text{gross}}_{m,0} B^{\text{corp}}_{m,0} P_0$, never reading $t - \Delta t$ on step $0$) to closing $E^{\text{corp}}_{m,t+\Delta t}$ without subtracting secondary share sales from corporate cash $C^{\text{corp}}_{m,t}$:

$$E^{\text{corp}}_{m,t+\Delta t} = E^{\text{corp}}_{m,t} \exp\!\left(\beta^{\text{corp}}_m \Delta \ln P^{\text{step}}_t - \gamma_{\text{eq},m} \frac{\Delta U^{\text{idx}}_{m,t}}{\max(E^{\text{corp}}_{m,t}, \varepsilon_{\text{USD}})}\right),$$

using declared `min_denominator_usd` ($\varepsilon_{\text{USD}} > 0$). Corporate treasury BTC disposal follows the closed piecewise hazard law returning `0.0` whenever $B^{\text{corp}}_{m,t} = 0$ or neither stress trigger holds:

$$Q^{\text{corp}}_{m,t} = \begin{cases} B^{\text{corp}}_{m,t}\Bigl(1 - \exp\bigl(-\lambda^{\text{sale}}_m \Delta t_{\text{day}}\bigr)\Bigr), & B^{\text{corp}}_{m,t} > 0 \;\land\; \Bigl[\bigl(\operatorname{mNAV}^{\text{gross}}_{m,t} < \theta_{\text{mNAV},m} \;\land\; \operatorname{LTV}^{\text{net}}_{m,t} > \theta_{\text{LTV},m}\bigr) \;\lor\; \dfrac{L^{\text{sec}}_{m,t}}{B^{\text{corp}}_{m,t} P^{\text{exo}}_t} > \theta_{\text{sec,LTV},m}\Bigr], \\[6pt] 0.0, & \text{otherwise,} \end{cases}$$

with $B^{\text{corp}}_{m,t+\Delta t} = B^{\text{corp}}_{m,t} - Q^{\text{corp}}_{m,t}$ and `forced_sale_rate_per_day` $\lambda^{\text{sale}}_m \ge 0$ (`1/day`). Executed USD proceeds $R^{\text{corp}}_{m,t} = Q^{\text{corp}}_{m,t} P^{\text{exec}}_t$ settle strictly through the senior-secured-first debt waterfall, preventing spurious LTV-escalation loops:

$$\Delta L^{\text{sec}}_{m,t} = \min\!\bigl(L^{\text{sec}}_{m,t},\, R^{\text{corp}}_{m,t}\bigr), \qquad L^{\text{sec}}_{m,t+\Delta t} = L^{\text{sec}}_{m,t} - \Delta L^{\text{sec}}_{m,t},$$

$$\Delta L^{\text{conv}}_{m,t} = \min\!\bigl(L^{\text{conv}}_{m,t},\, R^{\text{corp}}_{m,t} - \Delta L^{\text{sec}}_{m,t}\bigr), \qquad L^{\text{conv}}_{m,t+\Delta t} = L^{\text{conv}}_{m,t} - \Delta L^{\text{conv}}_{m,t},$$

$$C^{\text{corp}}_{m,t+\Delta t} = C^{\text{corp}}_{m,t} + R^{\text{corp}}_{m,t} - \Delta L^{\text{sec}}_{m,t} - \Delta L^{\text{conv}}_{m,t}.$$

**Channel 3 — Distressed miner sales:** $Q^{\text{miner}}_t = \sum_{i=1}^N \Delta B^{\text{sell}}_{i,t}$, directly coupled from Stage 3 inventory deductions.

**Channel 4 — Narrative shocks and derivatives open-interest liquidations:** Narrative shock arrivals $N^{\text{narr}}_t \sim \operatorname{Poisson}(\lambda_{\text{narr}}\Delta t_{\text{yr}})$ (`narrative_shock_intensity_per_year`) on Stage 5's dedicated PRNG stream produce $Q^{\text{narr}}_t = N^{\text{narr}}_t q_{\text{narr}}$. Derivatives liquidations evaluate Stage 0's jump-segmented Brownian-bridge intra-step drawdown $d^{\text{intra}}_t = 1 - \exp(m^{\text{exo}}_t)$ against `derivatives_cascade_drawdown_trigger` $\theta_{\text{dd}}$ and `maintenance_margin_band` $b_{\text{maint}} > 0$: whenever $d^{\text{intra}}_t > \theta_{\text{dd}}$, open interest $O^{\text{deriv}}_t$ liquidates $Q^{\text{margin}}_t = O^{\text{deriv}}_t \bigl(1 - \exp(-(d^{\text{intra}}_t - \theta_{\text{dd}}) / b_{\text{maint}})\bigr)$, and post-liquidation open interest $O^{\text{post}}_t = O^{\text{deriv}}_t - Q^{\text{margin}}_t$ replenishes unconditionally via exact exponential mean-reversion toward $O^{\text{deriv}}_0$:

$$O^{\text{deriv}}_{t+\Delta t} = O^{\text{post}}_t + \bigl(1 - e^{-\rho_{\text{OI}}\Delta t_{\text{day}}}\bigr)\bigl(O^{\text{deriv}}_0 - O^{\text{post}}_t\bigr) \in [0, O^{\text{deriv}}_0],$$

with $Q^{\text{deriv}}_t = Q^{\text{narr}}_t + Q^{\text{margin}}_t$.

OTC buffer absorption executes replenishment before admitting new off-book flow: $I^{\text{pre}}_{\text{OTC},t} = \max(0, I_{\text{OTC},t} - \rho_{\text{OTC}}\Delta t_{\text{day}})$, available headroom $H^{\text{OTC}}_t = \max(0, I_{\text{OTC},\max} - I^{\text{pre}}_{\text{OTC},t})$, OTC-eligible sell volume $Q^{\text{elig}}_t = Q^{\text{ETF}}_t + \sum_{m=1}^{M_{\text{corp}}} Q^{\text{corp}}_{m,t} + Q^{\text{miner}}_t \ge 0$, off-book absorption $Q^{\text{OTC}}_t = \min\bigl(\omega_{\text{OTC}} Q^{\text{elig}}_t,\, H^{\text{OTC}}_t\bigr)$, and $I_{\text{OTC},t+\Delta t} = I^{\text{pre}}_{\text{OTC},t} + Q^{\text{OTC}}_t \in [0, I_{\text{OTC},\max}]$. Lit sell volume satisfies exact conservation $Q^{\text{raw}}_t = Q^{\text{elig}}_t + Q^{\text{deriv}}_t = Q^{\text{lit}}_t + Q^{\text{OTC}}_t$ with $Q^{\text{lit}}_t \ge 0$.

Using lagged annualized realized volatility $\sigma_{\text{real},t} = \sqrt{\frac{8760}{\Delta t_h K_{\text{vol}}} \sum_{\ell=1}^{K_{\text{vol}}} (\Delta \ln P_{t-\ell\Delta t})^2}$ over `realized_vol_window_days` $W_{\text{vol}}$ ($K_{\text{vol}} = \max(1, \lceil 24 W_{\text{vol}} / \Delta t_h \rceil)$, matching Table 1 and initialized to $\sigma_P$), baseline daily traded volume proxy $V_0$ (`USD/day`), and dimensionless baseline sell-velocity ratio $q_{\text{vel},t} = (Q^{\text{lit}}_t P^{\text{exo}}_t) / (V_0 \Delta t_{\text{day}})$, contracted daily liquidity $V_{\text{eff}}(t)$ (`USD/day`) and effective dimensionless velocity ratio $q_{\text{eff},t}$ are

$$V_{\text{eff}}(t) = V_0 \max\!\left(d_{\min},\, \exp\!\left(-\alpha_{\text{vol}}\max\!\left(0, \frac{\sigma_{\text{real},t}}{\sigma_P} - 1\right) - \beta_{\text{vel}} q_{\text{vel},t}\right)\right), \qquad q_{\text{eff},t} = \frac{Q^{\text{lit}}_t P^{\text{exo}}_t}{V_{\text{eff}}(t)\Delta t_{\text{day}}}.$$

Permanent log-impact ($\gamma_{\text{perm}}$, `permanent_impact_gamma`, in $\text{day}^{-1}$ / `1/day`, matching $\eta_{\text{temp}}$) and the Ornstein-Uhlenbeck temporary log-impact transition ($\eta_{\text{temp}}$ in $\text{day}^{-1}$, $\kappa_{\text{rev}} \ge 0$ in $\text{day}^{-1}$) combine below, where $-\gamma_{\text{perm}} q_{\text{eff},t} \Delta t_{\text{day}} = -\gamma_{\text{perm}} (Q^{\text{lit}}_t P^{\text{exo}}_t / V_{\text{eff}}(t))$ (`(1/day) * (USD / (USD/day))`) is dimensionally exact and $\phi_{\text{OU}}(\kappa_{\text{rev}}, \Delta t_{\text{day}})$ gives the **exact zero-order-hold continuous-time OU solution under piecewise-constant intra-step forcing** (eliminating Euler decay instability across $\Delta t_h \in (0, 24]$, while coupled forcing updates at each step boundary):

$$\Delta \ln P^{\text{perm}}_t = -\gamma_{\text{perm}} q_{\text{eff},t} \Delta t_{\text{day}} = -\gamma_{\text{perm}} \frac{Q^{\text{lit}}_t P^{\text{exo}}_t}{V_{\text{eff}}(t)},$$

$$\psi^{\text{temp}}_{t+\Delta t} = e^{-\kappa_{\text{rev}}\Delta t_{\text{day}}}\psi^{\text{temp}}_t + \eta_{\text{temp}} q_{\text{eff},t}^{\nu_{\text{imp}}} \phi_{\text{OU}}(\kappa_{\text{rev}}, \Delta t_{\text{day}}), \qquad \phi_{\text{OU}}(\kappa, \Delta) = \begin{cases} \dfrac{1 - e^{-\kappa\Delta}}{\kappa}, & \kappa > 0, \\[6pt] \Delta, & \kappa = 0. \end{cases}$$

Closing log-price $X_{t+\Delta t} = \operatorname{clamp}\!\bigl(\ln P^{\text{exo}}_t + \Delta \ln P^{\text{perm}}_t - (\psi^{\text{temp}}_{t+\Delta t} - \psi^{\text{temp}}_t),\, X_{\min},\, X_{\max}\bigr)$ yields strictly positive $P_{t+\Delta t} = \exp(X_{t+\Delta t})$. Finally, realized execution settlement price $P^{\text{exec}}_t$ blends off-book execution at $P^{\text{exo}}_t$ with lit execution at geometric mid-price $\sqrt{P^{\text{exo}}_t P_{t+\Delta t}}$ across OTC-eligible volume $Q^{\text{elig}}_t$ with explicit zero-volume fallback, settling Engine 2 miner cash $C_{i,t+\Delta t}$ and Engine 5 corporate treasury debt/cash without conservation leakage:

$$P^{\text{exec}}_t = \begin{cases} \dfrac{Q^{\text{OTC}}_t P^{\text{exo}}_t + \bigl(Q^{\text{elig}}_t - Q^{\text{OTC}}_t\bigr)\sqrt{P^{\text{exo}}_t P_{t+\Delta t}}}{Q^{\text{elig}}_t}, & Q^{\text{elig}}_t > 0, \\[8pt] P^{\text{exo}}_t, & Q^{\text{elig}}_t = 0. \end{cases}$$

## 3. Deterministic PRNG partitioning, provenance, and Sobol sensitivity (`PSM-REQ-002`, `PSM-REQ-008`)

Every consensus constant, fleet cohort parameter, correlation entry, liquidity elasticity, and sensitivity bound resides in JSON-Schema-validated scenario files under [configuration](../configuration/README.md) (`configuration/scenario.schema.json`), loaded into strongly typed Rust structs in `powsec-core`. Subsections 3.1 and 3.2 specify the domain-separated PRNG replay architecture, provenance hashing rules, and global Sobol sensitivity design.

### 3.1 Domain-separated `(path, stage, step)` `ChaCha20Rng` streams, work ceilings, and provenance

From the 32-byte decoded `seed_hex` $K_0$, `powsec-core` derives an independent 256-bit `ChaCha20Rng` key per `(path m, stage s, step n)` ($n \in \{0, \dots, N_{\text{steps}}-1\}$, $N_{\text{steps}} = \lceil 24 \cdot \text{horizon\_days} / \Delta t_h \rceil$) via SHA-256 domain separation starting at word offset `0`, plus replicate-indexed Owen-scramble seeds for Sobol quasi-random designs:

$$K_{m,s,n} = \operatorname{SHA-256}\!\bigl(\texttt{"powsec-v2-rng\x00"} \,\|\, K_0 \,\|\, \operatorname{le64}(m) \,\|\, \operatorname{le32}(s) \,\|\, \operatorname{le64}(n)\bigr), \qquad K_{\text{sobol},r} = \operatorname{SHA-256}\!\bigl(\texttt{"powsec-v2-sobol\x00"} \,\|\, K_0 \,\|\, \operatorname{le32}(r)\bigr).$$

Cryptographic key isolation per `(path, stage, step)` eliminates any possibility of cross-step stream overlap regardless of intra-step draw counts in Stage 0 ($J_t \ge 1$), Stage 1 ($U_{\text{blk}}$), or Stage 4 ($K_t$), so variable events never perturb later steps $n' > n$ or other engines. In addition, `powsec-core` enforces two configurable deterministic per-step work ceilings from `simulation`: `max_blocks_per_step` ($K_{\max,\text{step}}$) caps Stage 1 block arrivals $K_t$ (and therefore Stage 4 Bernoulli draws), returning typed `SimulationError::StepBlockBudgetExceeded` if exceeded before residual step time reaches `0`; and `max_step_rng_words` ($W_{\max,\text{rng}}$) caps 32-bit `ChaCha20Rng` word consumption (`rng.get_word_pos() <= u128::from(max_step_rng_words)`) per `(path, stage, step)`, returning typed `SimulationError::StepRngWordBudgetExceeded`. Table 2 fixes the exact stage-isolated stream keys, ordered per-step random draw schedules (for both forward simulation and conditioned `M3` Stage 0), and zero-count boundary guards.

**Table 2.** Per-step domain-separated PRNG stream allocation and draw schedule. `Stage ID and owner` identifies the pipeline stage and owning engine, `Derived stream key` specifies the cryptographic 256-bit key per `(path, stage, step)` starting at word offset `0`, `Ordered per-step random draws` fixes the exact consumption sequence within a step, and `Zero-count and boundary behavior` defines empty-event isolation and deterministic work-ceiling guards.

| Stage ID and owner | Derived stream key | Ordered per-step random draws | Zero-count and boundary behavior |
|---|---|---|---|
| Stage 0 (Exogenous Shock Driver) | $K_{m,0,n}$ | Forward (§2.2): $(\epsilon_{1,t}, \epsilon_{2,t}, U^{\text{bridge}}_t, J_t)$ + jump/bridge draws; `M3` (§4.1): $(\epsilon_{1,t}, U^{\text{post}}_t, U^{\text{bridge}}_t)$ + posterior draws | Zero jump draws at $J_t = 0$; `word_pos <= W_{\max,\text{rng}}` |
| Stage 1 (Engine 1: DAA and Blocks) | $K_{m,1,n}$ | Sequential $U_{\text{blk}}$ draws until residual time $r = 0$ | Draws zero uniforms when $H_t = 0$; independent key $K_{m,1,n}$ isolates $n' > n$; fails deterministically if $K_t > K_{\max,\text{step}}$ or `word_pos > W_{\max,\text{rng}}` |
| Stage 2 (Engine 4: Fee Clearing) | $K_{m,2,n}$ | $(A_{\text{mon},t}, A_{\text{ins},t})$ Poisson arrivals | Priority clearing and eviction consume zero draws; enforces `word_pos <= max_step_rng_words` |
| Stage 3 (Engine 2: Miner Dispatch) | `none (deterministic)` | Zero random draws | All dispatch, credit, and sale sizing is deterministic |
| Stage 4 (Engine 3: Pool and Governance) | $K_{m,4,n}$ | $K_t$ Bernoulli($S^{\text{sig}}_t$) signaling indicators | Draws zero indicators when $K_t = 0$; bounded by $K_t \le K_{\max,\text{step}}$; enforces `word_pos <= max_step_rng_words` |
| Stage 5 (Engine 5: Institutional Cascade) | $K_{m,5,n}$ | $N^{\text{narr}}_t$ Poisson narrative shock count | Liquidation, OTC refill, and OU impact consume zero draws; enforces `word_pos <= max_step_rng_words` |

Parallel Monte Carlo execution (`rayon`) writes each trajectory $m \in \{0, \dots, M - 1\}$ into preallocated slot `results[m]`, followed by a strict ascending path-index reduction ($m = 0, \dots, M - 1$), ensuring bit-identical floating-point aggregates across any thread count. In `M2`, `Cargo.lock` pins `rand_chacha` and all distribution-sampling crates, and every simulation run hashes raw scenario JSON bytes (`config_sha256`) and raw `dataset_manifest_path` bytes (`dataset_manifest_sha256`, `PSM-REQ-008`, with zero unpinned exceptions—synthetic structural runs pin `data/synthetic-baseline-manifest.json` with `dataset_mode: "synthetic"` and `sources: []`) alongside `seed_hex`, `crate_version`, `schema_version`, and `target_triple` in its emitted run receipt.

### 3.2 Global reproducible RQMC Sobol sensitivity design

Global sensitivity analysis evaluates $d \in [1, 32]$ configured `sobol_dimensions[]` ($j = 1, \dots, d$) mapped from independent latent coordinates $\mathbf{u} \in [0, 1]^d$ into scenario vectors $\theta = T(\mathbf{u})$ via explicit RFC 6901 `target_pointer` mutations and closed transforms (`uniform_interval`, `log_uniform_interval`, `positive_increment_above_previous`, with $H_0 > 0$ structurally guaranteed):

$$T_j(\mathbf{u}) = \begin{cases} a_j + (b_j - a_j) u_j, & \texttt{uniform\_interval}, \\ a_j \bigl(b_j / a_j\bigr)^{u_j}, & \texttt{log\_uniform\_interval}\ (0 < a_j < b_j), \\ T_{j-1}(\mathbf{u}) + a_j + (b_j - a_j) u_j, & \texttt{positive\_increment\_above\_previous}\ (j > 0,\, 0 < a_j < b_j), \end{cases}$$

ensuring independent coordinates and zero invalid parameter combinations. The primary scalar estimand $g(\mathbf{u})$ averages across $M_{\text{inner}}$ paths using **common random numbers** (shared `(path, stage, step)` keys $K_{m,s,n}$ across design rows), defaulting to tail active-hashrate survival exceedance probability alongside configurable scalar functionals for peak epoch duration and maximum log-price drawdown:

$$g(\mathbf{u}) = \frac{1}{M_{\text{inner}}} \sum_{m=0}^{M_{\text{inner}}-1} \mathbb{I}\!\left[\min_{0 \le t \le T} \frac{H_t\bigl(T(\mathbf{u}), \omega_m\bigr)}{H_0} < \theta_{\text{crit}}\right].$$

Base sample count is restricted to powers of two $N_{\text{sobol}} = 2^q \ge 16$ over $R_{\text{scram}} \ge 2$ (`sobol_scramble_replicates`, with $R_{\text{scram}} = 8$ in the baseline configuration) independent Owen-scrambled $2d$-dimensional digital nets $(\mathbf{A}^{(r)}, \mathbf{B}^{(r)})$ seeded by $K_{\text{sobol},r}$. Forming radial column-replacement matrices $\mathbf{A}^{(r,j)}$ by replacing column $j$ of $\mathbf{A}^{(r)}$ with column $j$ of $\mathbf{B}^{(r)}$ ($R_{\text{scram}} N_{\text{sobol}} (d + 2) M_{\text{inner}} N_{\text{steps}} \le \text{max\_sobol\_step\_evaluations}$), each replicate $r \in \{1, \dots, R_{\text{scram}}\}$ evaluates total variance $\widehat{\operatorname{Var}}_r(g)$ across the pooled $2 N_{\text{sobol}}$ rows of $(\mathbf{A}^{(r)}, \mathbf{B}^{(r)})$ and belongs to the valid scramble subset $\mathcal{R}_{\text{valid}} = \{r \in \{1, \dots, R_{\text{scram}}\} : \widehat{\operatorname{Var}}_r(g) > \varepsilon_{\text{sobol}}\}$ (with $\varepsilon_{\text{sobol}}$ from `sobol_zero_variance_tol` and $R_{\text{valid}} = |\mathcal{R}_{\text{valid}}|$). For every $r \in \mathcal{R}_{\text{valid}}$, Saltelli (2010) first-order and Jansen (1999) total-effect indices equal

$$\hat{S}_{j,r} = \frac{\frac{1}{N_{\text{sobol}}} \sum_{n=1}^{N_{\text{sobol}}} g(\mathbf{b}^{(r)}_n)\Bigl(g\bigl(\mathbf{a}^{(r,j)}_n\bigr) - g\bigl(\mathbf{a}^{(r)}_n\bigr)\Bigr)}{\widehat{\operatorname{Var}}_r(g)}, \qquad \hat{S}_{T_j,r} = \frac{\frac{1}{2 N_{\text{sobol}}} \sum_{n=1}^{N_{\text{sobol}}} \Bigl(g\bigl(\mathbf{a}^{(r)}_n\bigr) - g\bigl(\mathbf{a}^{(r,j)}_n\bigr)\Bigr)^2}{\widehat{\operatorname{Var}}_r(g)}.$$

Mixed-null replicate aggregation follows three deterministic branches (stated below for $\hat{S}_{j,r}$ and applied identically to $\hat{S}_{T_j,r}$):

1. **$R_{\text{valid}} = 0$ (all $R_{\text{scram}}$ scrambles satisfy $\widehat{\operatorname{Var}}_r(g) \le \varepsilon_{\text{sobol}}$):** Emit `constant_estimand = true`, `valid_replicates = 0`, `point = null`, and `ci95_half_width = null`. Zero variance in a proper subset of scrambles never classifies the estimand as globally constant (`constant_estimand = true` **if and only if** $R_{\text{valid}} = 0$).
2. **$R_{\text{valid}} = 1$ (unique $r^* \in \mathcal{R}_{\text{valid}}$):** Emit `constant_estimand = false`, `valid_replicates = 1`, `point = \hat{S}_{j,r^*}`, and `ci95_half_width = null`.
3. **$R_{\text{valid}} \ge 2$:** Emit `constant_estimand = false`, `valid_replicates = R_{\text{valid}}`, replicate mean $\bar{S}_j = \frac{1}{R_{\text{valid}}}\sum_{r \in \mathcal{R}_{\text{valid}}} \hat{S}_{j,r}$, replicate sample standard deviation $s_j = \sqrt{\frac{1}{R_{\text{valid}}-1}\sum_{r \in \mathcal{R}_{\text{valid}}} (\hat{S}_{j,r} - \bar{S}_j)^2}$, and **approximate** replicate-based 95% confidence half-width $t_{0.975,\, R_{\text{valid}}-1}\, s_j / \sqrt{R_{\text{valid}}}$.

These intervals measure outer RQMC digital-net integration variance of $g(\mathbf{u})$ **conditional on the fixed common-random-number inner path seeds**, providing approximate replicate-based uncertainty rather than exact finite-sample 95% coverage for ratio estimators.

## 4. Ex-post backtest and ablation protocol (`M3`)

To preserve strict methodological transparency between the February 2026 preprint and the follow-up study (`M4`), `M3` separates frozen ex-ante artifacts from conditioned structural hindcasts and matched-stream ablations. Subsections 4.1 and 4.2 define the evaluation regimes, outcome-to-artifact map, and dependence-aware scoring rules.

### 4.1 Information sets, conditional `M3` hindcast law, and matched-stream ablations

Milestone `M3` executes three strictly separated evaluation regimes against the SHA-256-pinned empirical corpus in [data](../data/README.md):

1. **Frozen `v1.2.0` conditional/scenario evaluation (origin `2026-02-17`):** Consumes immutable SHA-256-verified CSV files in `legacy/python-v1/output/` ([PROVENANCE](../legacy/PROVENANCE.md) Table 1) without re-running unpinned Python packages. Dated calendar metrics mark `v1.2.0` `N/A (static stress grid / undated scenario)` wherever `v1.2.0` emits no calendar forecast; conditional comparisons evaluate `v1.2.0` static curves strictly on their native grid axes.
2. **Conditioned `v2.0` structural hindcast (`2026-02-18` through `2026-12-06`):** Fixes pre-cutoff (`<= 2026-02-17`) calibrated parameters, initial state $S_0$, and observed realized AI/HPC equity log-returns $\Delta \ln F^{\text{obs}}_t$, while spot BTC price $P_t$, difficulty/hashrate, fees, pool shares/signaling, and ETF/basis/treasury flows remain endogenous scoreable outputs. Stage 0 applies the tolerance-certified conditional bivariate Gaussian-jump shock law given below. Because late-2026 mechanism design was informed by post-February events, this evaluation is classified explicitly as an **ex-post conditioned structural hindcast**, whereas prospective out-of-sample claims require untouched post-freeze observations collected after `M1`/`M2`.
3. **Matched-stream leave-one-out and pairwise ablations:** Disables each coupling channel (`Engine 1` discrete retargeting vs. continuous `v1` proxy, `Engine 2` AI equity and counterparty beta, `Engine 3` cohort-pool routing and filtering feedback, `Engine 4` elastic fee eviction, `Engine 5` depth evaporation and corporate treasury gate) under step-indexed `(path, stage, step)` `ChaCha20Rng` keys $K_{m,s,n}$ (`§3.1`). Stage 0 exogenous innovations remain pathwise identical at every step across all Engines 1–5 ablations, while Stages 1, 2, 4, and 5 consume step-aligned base uniforms mapped through each ablation's conditional arrival/signaling rates (same-seed step-aligned common random numbers rather than pathwise identical block counts), reporting leave-one-out and Shapley/interaction contrasts without assuming additive decomposition.

In regime 2, Stage 0 replaces unconditional $(J_t, Y_{1..J_t})$ with the conjugate Poisson-Gaussian joint conditional law given observed $y_t = \Delta\ln F^{\text{obs}}_t$, using **per-observation certified adaptive posterior truncation** up to hard cap $N_{J,\max}$ (`exogenous_factors.max_posterior_jump_count`, tolerance $\varepsilon_{\text{jump,tail}}$ from `posterior_jump_tail_mass_tol`). The load-time unconditional Poisson tail sanity check $1 - \sum_{n=0}^{N_{J,\max}} p_{\text{Pois}}(n; \Lambda_J) \le \varepsilon_{\text{jump,tail}}$ remains a necessary precondition, but Stage 0 never relies on fixed prior-only truncation at $N_{J,\max}$. With compensated AI log-drift $a_F = \mu_F - \tfrac{1}{2}\sigma_F^2 - \lambda_J\kappa_{J,\text{AI}}$, $\Lambda_J = \lambda_J\Delta t_{\text{yr}}$, $m_{F,n} = a_F\Delta t_{\text{yr}} + n\beta_{J,\text{AI}}\mu_J$, and $V_{F,n} = \sigma_F^2\Delta t_{\text{yr}} + n\beta_{J,\text{AI}}^2\sigma_J^2 > 0$:

- When $\Lambda_J = 0$, $J_t = 0$ identically ($w_0 = 1$, $w_{n \ge 1} = 0$) with zero omitted mass.
- When $\Lambda_J > 0$, Stage 0 accumulates log-weights sequentially for $n = 0, 1, \dots, N_{J,\max}$:

$$\ell_n(y_t) = -\Lambda_J + n\ln\Lambda_J - \ln(n!) - \tfrac{1}{2}\ln(2\pi V_{F,n}) - \frac{(y_t - m_{F,n})^2}{2 V_{F,n}}, \qquad w_n(y_t) = \exp\!\bigl(\ell_n(y_t)\bigr).$$

Because every $n > N$ has $V_{F,n} \ge \sigma_F^2\Delta t_{\text{yr}}$ and $\exp\!\bigl(-(y_t - m_{F,n})^2 / (2 V_{F,n})\bigr) \le 1$, and because for any $N$ satisfying $N + 2 > \Lambda_J$ the Poisson upper tail obeys the exact geometric-series upper bound

$$\mathbb{P}_{\text{Pois}}[J_t > N] \le \frac{e^{-\Lambda_J}\Lambda_J^{N+1}}{(N+1)!\,\bigl(1 - \Lambda_J/(N+2)\bigr)},$$

the omitted unnormalized posterior evidence $\sum_{n=N+1}^{\infty} w_n(y_t)$ is strictly bounded above in log-space (without floating-point `1 - CDF` cancellation) by

$$\ln \overline{B}_N = -\Lambda_J + (N + 1)\ln\Lambda_J - \ln\bigl((N+1)!\bigr) - \ln\!\left(1 - \frac{\Lambda_J}{N + 2}\right) - \tfrac{1}{2}\ln\bigl(2\pi\sigma_F^2\Delta t_{\text{yr}}\bigr),$$

while retained log-evidence is $\ln A_N(y_t) = \operatorname{logsumexp}_{0 \le n \le N} \ell_n(y_t)$. Thus omitted conditional posterior mass satisfies

$$\mathbb{P}\bigl[J_t > N \mid \Delta\ln F^{\text{obs}}_t = y_t\bigr] \le \frac{\overline{B}_N}{A_N(y_t) + \overline{B}_N} = \frac{1}{1 + \exp\bigl(\ln A_N(y_t) - \ln \overline{B}_N\bigr)}.$$

Stage 0 selects the smallest $N_t \in \{0, \dots, N_{J,\max}\}$ with $N_t + 2 > \Lambda_J$ and $\ln \overline{B}_{N_t} - \ln A_{N_t}(y_t) \le \ln\bigl(\varepsilon_{\text{jump,tail}} / (1 - \varepsilon_{\text{jump,tail}})\bigr)$, then normalizes $\mathbb{P}[J_t = n \mid y_t] = \exp\!\bigl(\ell_n(y_t) - \ln A_{N_t}(y_t)\bigr)$ over $0 \le n \le N_t$ (providing a tolerance-certified conditional truncation within $\varepsilon_{\text{jump,tail}}$ on every observation). If $N_{J,\max}$ is reached without satisfying the bound (or $N_{J,\max} + 2 \le \Lambda_J$), Stage 0 aborts deterministically with typed `SimulationError::PosteriorJumpTruncationExceeded` rather than silently discarding posterior mass. On stream $K_{m,0,n}$, Stage 0 draws $(\epsilon_{1,t}, U^{\text{post}}_t, U^{\text{bridge}}_t)$ and inverts $U^{\text{post}}_t \sim \operatorname{Uniform}(0, 1)$ against $\mathbb{P}[J_t = n \mid y_t]$ over $0 \le n \le N_t$ to obtain $J_t = n$:

- If $n = 0$, Stage 0 sets $S_{Y,t} = 0$.
- If $n \ge 1$, Stage 0 draws $Z_{S,t} \sim \mathcal{N}(0, 1)$ and samples the exact posterior jump sum

$$S_{Y,t} = \mu^{\text{post}}_{S,n}(y_t) + \sqrt{\sigma^{2,\text{post}}_{S,n}}\,Z_{S,t}, \qquad \mu^{\text{post}}_{S,n}(y_t) = n\mu_J + \frac{n\beta_{J,\text{AI}}\sigma_J^2}{V_{F,n}}(y_t - m_{F,n}), \qquad \sigma^{2,\text{post}}_{S,n} = \frac{n\sigma_J^2\,\sigma_F^2\Delta t_{\text{yr}}}{V_{F,n}} \ge 0,$$

setting $Y_1 = S_{Y,t}$ for $n = 1$, and for $n \ge 2$ drawing $\tilde{Y}_1, \dots, \tilde{Y}_n \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(0, \sigma_J^2)$ and setting $Y_j = \frac{S_{Y,t}}{n} + \bigl(\tilde{Y}_j - \frac{1}{n}\sum_{\ell=1}^n \tilde{Y}_\ell\bigr)$ (exact exchangeable conditional Gaussian split summing to $S_{Y,t}$).

Stage 0 then computes

$$z^{\text{obs}}_{F,t} = \frac{y_t - a_F\Delta t_{\text{yr}} - \beta_{J,\text{AI}} S_{Y,t}}{\sigma_F\sqrt{\Delta t_{\text{yr}}}}, \qquad Z_{P,t} = \rho\,z^{\text{obs}}_{F,t} + \sqrt{1 - \rho^2}\,\epsilon_{1,t},$$

followed by Stage 0's jump-time-segmented Brownian bridge (`§2.2`) to emit $\Delta \ln P^{\text{exo}}_t$ and $m^{\text{exo}}_t$. As deterministic numerical regression benchmarks: (a) under `baseline-bitcoin-2026.json` ($\Delta t_h = 1$, $y_t = -0.03$), prior jump probability $\mathbb{P}[J_t \ge 1] = 0.0004565$ updates to posterior $\mathbb{P}[J_t \ge 1 \mid \Delta\ln F^{\text{obs}}_t = -0.03] = 0.94816$ (certified at $N_t = 4$), and setting $\beta_{J,\text{AI}} = 0$ recovers the exact truncated Poisson prior; (b) under hourly $\lambda_J = 4$, $\beta_{J,\text{AI}} = 1$, $\mu_J = -0.002$, $\sigma_J = 0$, $\sigma_F = 0.01$, and rare observation $y_t = a_F\Delta t_{\text{yr}} - 0.034$ (posterior mode $n = 17$, prior tail $4.58 \times 10^{-72}$ above $16$), $N_{J,\max} = 16$ deterministically returns `SimulationError::PosteriorJumpTruncationExceeded`, whereas $N_{J,\max} = 64$ adaptively expands to $N_t = 19$ with certified omitted posterior mass $\le 1.40 \times 10^{-14} \le 10^{-12}$.

### 4.2 Outcome-to-artifact scoring matrix and loss functions

Table 3 partitions dated calendar hindcasts (`2026-02-18`–`2026-12-06`) from conditional stress-curve and scenario comparisons and fixes the empirical benchmark origin, temporal aggregation, physical unit, and dependence-aware scoring rule for every `M3` comparison. Static `v1.2.0` input grids are never scored with calendar RMSE, quantile pinball loss, or HAC/block-bootstrap SEs.

**Table 3.** Outcome-to-artifact scoring matrix for M3 backtests. `Regime and empirical target` specifies the comparison class, benchmark origin, cadence, and physical unit, `Frozen v1.2.0 artifact` identifies the immutable legacy CSV column or marks undated/unmodeled targets, `v2.0 output` specifies the evaluated powsec-core series, and `Scoring rule and SE` fixes the loss function and estimator.

| Regime and empirical target | Frozen v1.2.0 artifact | v2.0 output | Scoring rule and SE |
|---|---|---|---|
| **Calendar:** Spot BTC close (`USD/BTC`, daily, CoinMetrics/exchange) | `N/A (static grid / undated)` | Hindcast $P_t$ (`q = 0.05, 0.50, 0.95`) | RMSE, pinball, exceedance, block-bootstrap SEs |
| **Calendar:** Active hashrate & `D_k` (`EH/s`, `dimless`, daily/epoch, chain) | `N/A (static grid / undated)` | Hindcast $H_t$, $D_{k_t}$, $h^{\text{act}}_{i,t}$ | RMSE, pinball, Newey-West HAC & block-bootstrap |
| **Calendar:** Realized 2016-block epoch duration (`s`, per epoch, headers) | `N/A (not emitted by v1.2.0)` | Hindcast $\tau_{\text{realized},k}$ | Pinball (`0.05, 0.50, 0.95`), exceedance, block-bootstrap |
| **Calendar:** Inscription fee share & feerate (`dimless`, `sat/vB`, daily, chain) | `N/A (not emitted)` (`content_pollution` pre-`2026-02` grid) | Hindcast $R_{\text{fee,ins},t}/R_{\text{fee},t}$, $f_t$ | RMSE, pinball, Newey-West HAC SEs |
| **Calendar:** AI-pivot vs. pure-play equity log-return spread (`dimless`, daily) | `N/A (not emitted by v1.2.0)` | Hindcast $\Delta \ln E_{i,t}$ spread | RMSE, pinball, exceedance, block-bootstrap CIs |
| **Calendar:** US Spot BTC ETF net redemptions (`BTC/day`, daily, Farside/issuers) | `N/A (undated monthly only)` | Hindcast $Q^{\text{ETF,spot}}_t$ | RMSE, pinball, exceedance, block-bootstrap SEs |
| **Calendar:** CME futures basis & unwinds (`pct/yr`, `BTC/day`, daily, CME) | `N/A (not emitted by v1.2.0)` | Hindcast $b^{\text{fut}}_t$, $Q^{\text{basis}}_t$ | RMSE, pinball, Newey-West HAC SEs |
| **Calendar:** `MSTR`/MSCI `mNAV` & sales (`dimless`, `BTC`, daily/window, SEC/mkt) | `N/A (not emitted by v1.2.0)` | Hindcast $\text{mNAV}^{\text{gross}}_{m,t}$, interval $Q^{\text{corp}}_{m,[t_0,t_1]}$ | Open-session `mNAV` RMSE/pinball; interval sales (`8-K` window) |
| **Curve:** DAA difficulty ratio vs. BTC price (`dimless`, `$5k` price-bin lookup) | `stress_test_data.csv` (`difficulty_factor`) | Hindcast $E[D_{k_t}/D_0 \mid P_t \text{ in bin}]$ | Binned conditional curve RMSE & Spearman rank agreement |
| **Curve:** Named-miner capitulation proxy vs. BTC price (`dimless`, `$5k` bin) | `stress_test_data.csv` (`cap_WULF..CLSK` firm probs) | Hindcast $P[\iota_{i,t} = 1 \mid P_t \text{ in bin}]$ (vs. XBRL distress) | Directional & Spearman rank contrast (`EH/s` unavailable in XBRL) |
| **Scenario:** Pool `NC`, `HHI` `[0,1]` & `BIP-110` (`Aug 2026`, `dimless`, chain) | `hashrate_concentration_data.csv` (`nakamoto_coeff`, `hhi * 1e-4`; `N/A` `BIP-110`) | Hindcast $NC_{51\%,t}$, $HHI^{\text{LB/UB}}_{\text{entity},t}$, $S^{\text{sig}}_t$ | Row rank agreement; binomial & block-bootstrap CIs (`v2.0`) |
| **Scenario:** Compliance exit curve (`BTC/month`, months, undated) | `institutional_exit_cascade.csv`, `_risk.csv` (`btc_sold_this_month`, `months_to_trigger`) | Hindcast cumulative $Q^{\text{ETF,spot}}_t + Q^{\text{basis}}_t$ | Directional contrast vs. momentum/basis outflows |

Point forecasts are scored by root-mean-square error ($\operatorname{RMSE} = \sqrt{\frac{1}{T}\sum_{t=1}^T (y_t - \hat{y}_t)^2}$), predictive quantiles at $q \in \{0.05, 0.50, 0.95\}$ by the asymmetric pinball loss $L_q(y, \hat{y}_q) = (y - \hat{y}_q)\bigl(q - \mathbb{I}[y < \hat{y}_q]\bigr)$, and tail thresholds by empirical exceedance coverage. Where primary disclosures are coarser than a daily grid—specifically multi-day `8-K` corporate BTC sale windows (`MSTR` sales) and SEC EDGAR XBRL balance sheets (`public-miners-filings-*`, which report audited cash, debt, and BTC treasury balances rather than standardized operational `EH/s`)—`M3` evaluates predictions at the disclosed filing granularity and marks unstandardized sub-interval or operational-`EH/s` scores unavailable rather than interpolating synthetic daily observations. Uncertainty intervals for all serially correlated time series use stationary block-bootstrap resampling or Newey-West heteroskedasticity- and autocorrelation-consistent (HAC) standard errors.
