---
title: "PoW Security Models v2.0 architectural and mathematical concept"
document_type: "concept"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models v2.0 architectural and mathematical concept

This specification defines the coupled multi-vector architecture and closed state equations of PoW Security Models `v2.0`, superseding the standalone Python modules of `v1.2.0` (`DOI: 10.5281/zenodo.18675186`) in light of empirical market realizations between February and December 2026 and technical peer review. [SCENARIO-CONTRACT](SCENARIO-CONTRACT.md) and [scenario.schema.json](../configuration/scenario.schema.json) define the machine-validated configuration contract governing every parameter named below.

## 1. Empirical motivation: February 2026 baseline vs. late-2026 stress episodes

The February 2026 study evaluated four isolated risk models: miner capitulation with continuous partial difficulty adjustment, Ordinals/content pollution with fee dampening, mining-pool hashrate concentration, and compliance-driven institutional ETF exit cascades under static Almgren-Chriss execution. Between August and December 2026, four motivating empirical episodes tested those structural assumptions:

1. **Miner stress band (`$49k–$68k`) and DAA stabilization:** Following the November 2026 drawdown (`-22.2%`) and the early-December cryptographic-narrative plus derivatives liquidation shock (`~$1.9B`), spot BTC tested `$48.2k–$50.6k`. Network hashrate retreated orderly from its late-2025 peak (`~1,110–1,240 EH/s`) toward `~916–980 EH/s` (hashprice `~$22.75/PH/day`, average block intervals `~10.7 min`) without an uncontrolled death spiral, while new US industrial grid-cost legislation increased structural power-cost pressure.
2. **Pool concentration and `BIP-110` signaling dynamics:** Multi-pool concentration exhibits `Nakamoto Coefficient = 3` when the top two pools sit at or below `50%` combined share, versus `NC = 2` whenever Foundry USA and AntPool exceed `50%` nominally (as in a `31% + 24% = 55%` stress snapshot). In August 2026, the proposed anti-data soft fork `BIP-110` stalled at `2.53%` block-version signaling over its observation window despite `>128M` cumulative inscriptions, motivating explicit separation of template-control share from header version-bit signaling incentives.
3. **December 4, 2026 AI/HPC equity-beta selloff:** `v1.2.0` treated miner diversification into AI/HPC colocation (`CORZ`, `WULF`, `IREN`, `BTDR`) purely as a stabilizing revenue buffer. On December 4, 2026, an AI-capex and hyperscaler counterparty selloff (`CRWV`, `NVDA`) coincided with steeper single-day equity drawdowns among AI-pivot miners (`-7%` to `-13%`) than pure-play Bitcoin miners, motivating correlated equity-market and hyperscaler credit-beta exposure in miner balance sheets.
4. **November 2026 ETF outflows, CME basis unwinds, and `MSTR`/MSCI index-exclusion mechanics:** November 2026 recorded `$5.4–$6.2B` in monthly US Spot BTC ETF net outflows alongside macro/tech de-risking, CME basis-trade unwinds, passive equity-index exclusion mechanics on leveraged corporate BTC treasuries (Strategy / `MSTR` removal from MSCI indices effective November 30, 2026 with `~852k BTC` below its `~$75.4k` average cost basis), and acute post-quantum narrative shocks amplified by evaporating order-book depth.

Observed market co-movement across these episodes motivates structural hypotheses tested in `M3` rather than constituting standalone causal proof. Every point-in-time primary series, block-height window, and SEC 10-Q/10-K filing cited for calibration or evaluation is frozen and SHA-256-pinned under [data](../data/README.md) in milestone `M1` before backtest scoring.

## 2. Coupled five-engine architecture (`v2.0`)

`powsec-models v2.0` replaces the four uncoupled Python scripts with a coupled discrete-event and Monte Carlo Rust workspace (`powsec-core` and `powsec-cli`) executing on a uniform step grid $\Delta t_h \in (0, 24]$ hours, with derived intervals $\Delta t_{\text{sec}} = 3600 \Delta t_h$, $\Delta t_{\text{day}} = \Delta t_h / 24$, and $\Delta t_{\text{yr}} = \Delta t_h / 8760$. Subsections 2.1 through 2.7 define the causal step pipeline, complete state vector, exogenous jump-diffusion driver, and closed transition laws of all five engines.

### 2.1 Causal step order, price marks, and complete state vector

To eliminate intra-step return double counting and circularity between forced-flow triggers and liquidity impact, each step $t \to t + \Delta t$ distinguishes three price marks:

1. **$P^{\text{open}}_t = P_t > 0$ (`USD/BTC`):** Step-opening spot price carried forward from the previous step's close.
2. **$P^{\text{exo}}_t = P^{\text{open}}_t \exp(\Delta \ln P^{\text{exo}}_t) > 0$ (`USD/BTC`):** Post-exogenous price mark immediately after Stage 0 jump-diffusion innovation, observed by Engine 2 dispatch/covenants and Engine 5 forced-flow triggers.
3. **$P^{\text{close}}_t = P_{t+\Delta t} > 0$ (`USD/BTC`):** Step-closing coupled price after Engine 5 permanent and temporary log-impact, carried forward as $P^{\text{open}}_{t+\Delta t}$.

Within every step, the simulation orchestrator executes six sequential stages, passing immutable stage outputs forward without intra-step backward mutation: `Stage 0 (Exogenous Shock Driver) -> Stage 1 (Engine 1: DAA & Conditional Poisson Blocks) -> Stage 2 (Engine 4: Fluid-Weight Fee Clearing) -> Stage 3 (Engine 2: Miner Dispatch & Balance Sheets) -> Stage 4 (Engine 3: Dynamic Pool Routing & Governance) -> Stage 5 (Engine 5: Institutional Cascade, Liquidity Impact & Settlement)`.

The complete Markov state vector at the start of step $t$ is

$$S_t = \Bigl(X_t,\, P^{\text{exo}}_{t-\Delta t},\, F_t,\, \mathcal{R}_t,\, \sigma_{\text{real},t},\, k_t,\, D_{k_t},\, b_t,\, \tau_{\text{epoch},t},\, Q_{\text{mon},t},\, Q_{\text{ins},t},\, f_t,\, \hat{r}_{\text{fee},t},\, \hat{r}_{\text{ins},t},\, \{h^{\text{act}}_{i,t},\, \iota_{i,t},\, C_{i,t},\, B_{i,t},\, L^{\text{miner}}_{i,t},\, E_{i,t},\, E^{\max}_{i,t}\}_{i=1}^{N},\, \{s_{p,t}\}_{p=1}^{P_{\text{pool}}},\, \mathcal{G}_t,\, \Lambda^{\text{sf}}_t,\, \Phi^{\text{filter}}_t,\, A^{\text{ETF}}_t,\, A^{\text{basis}}_t,\, b^{\text{fut}}_t,\, O^{\text{deriv}}_t,\, I_{\text{OTC},t},\, \psi^{\text{temp}}_t,\, \{B^{\text{corp}}_{m,t},\, L^{\text{conv}}_{m,t},\, L^{\text{sec}}_{m,t},\, C^{\text{corp}}_{m,t},\, E^{\text{corp}}_{m,t},\, U^{\text{idx}}_{m,t}\}_{m=1}^{M_{\text{corp}}}\Bigr).$$

Table 1 specifies the complete Markov state vector slices, symbols, physical units, owning writer stages, and step-zero reset rules.

**Table 1.** Complete Markov state vector slices, units, ownership, and initialization. `State slice` groups the subsystem variables, `Symbols and physical units` lists every dynamic variable and its unit, `Owning writer stage` identifies the unique pipeline stage that mutates the slice, and `Path-zero reset rule` specifies how each slice initializes at the start of every Monte Carlo path.

| State slice | Symbols and physical units | Owning writer stage | Path-zero reset rule |
|---|---|---|---|
| Market and return history | $X_t = \ln P_t$ (`USD/BTC`), $P^{\text{exo}}_{t-\Delta t}$, $F_t$, $\mathcal{R}_t$ (`days`), $\sigma_{\text{real},t}$ (`yr^-1/2`) | Stage 0 ($F_t$); Stage 5 (rest) | $X_0 = \ln P_0$, $P^{\text{exo}}_{-\Delta t} = P_0$, $F_0 = 1$, $\mathcal{R}_0 = 0$, $\sigma_{\text{real},0} = \sigma_P$ |
| Engine 1 (Consensus DAA) | $k_t \in \mathbb{N}_0$, $D_{k_t} \ge 1$ ($H^{\text{eq}}_{k_t}$ `EH/s`), $b_t$, $\tau_{\text{epoch},t}$ (`s`) | Stage 1 | $k_0 = 0$, $D_0$ from config, $(b_0, \tau_{\text{epoch},0})$ default $(0, 0)$ |
| Engine 4 (Fee thermostat) | $Q_{\text{mon},t}, Q_{\text{ins},t}$ (`WU`), $f_t$ (`sat/vB`), $\hat{r}_{\text{fee},t}, \hat{r}_{\text{ins},t}$ (`BTC/blk`) | Stage 2 | Initial backlogs, $f_0 \ge f_{\min}$, and fee EMAs from config |
| Engine 2 (Miners $1..N$) | $h^{\text{act}}_{i,t}$ (`EH/s`), $\iota_{i,t}$, $C_{i,t}, L^{\text{miner}}_{i,t}$ (`USD`), $B_{i,t}$ (`BTC`), $E_{i,t}, E^{\max}_{i,t}$ | Stage 3 ($C$ in Stage 5) | $h^{\text{act}}_{i,0} = \alpha^{\text{init}}_i h^{\text{inst}}_i$, $\iota_0 = 0$, config cash/BTC, $E_0 = E^{\max}_0 = 1$ |
| Engine 3 (Pools) | $s_{p,t} \in [0, 1]$, $\mathcal{G}_t \in \{0,1\}^{W_{\text{sig}}}$, $\Lambda^{\text{sf}}_t \in \{0,1\}$, $\Phi^{\text{filter}}_t \in [0,1)$ | Stage 4 | $s_{p,0}$ from $h^{\text{act}}_{i,0}, W_{i,p}$, $\mathcal{G}_0 = \mathbf{0}$, $\Lambda^{\text{sf}}_0 = 0$, $\Phi^{\text{filter}}_0$ |
| Engine 5 (Flows and OTC) | $A^{\text{ETF}}_t, A^{\text{basis}}_t, O^{\text{deriv}}_t, I_{\text{OTC},t}$ (`BTC`), $b^{\text{fut}}_t$ (`pct/yr`), $\psi^{\text{temp}}_t$ | Stage 5 | Every stock, basis, OI, OTC use, and $\psi^{\text{temp}}_0$ resets from config |
| Engine 5 (Treasuries $1..M_{\text{corp}}$) | $B^{\text{corp}}_{m,t}$ (`BTC`), $L^{\text{conv}}_{m,t}, L^{\text{sec}}_{m,t}, C^{\text{corp}}_{m,t}, E^{\text{corp}}_{m,t}, U^{\text{idx}}_{m,t}$ (`USD`) | Stage 5 | Every corporate BTC, debt, cash, equity, and index outflow resets from config |

Every Monte Carlo path $m \in \{0, \dots, M-1\}$ resets the entire state vector $S_0$ identically from the validated scenario configuration before executing step $t = 0$.

### 2.2 Stage 0: Exogenous bivariate jump-diffusion and Brownian-bridge intra-step low

Stage 0 drives exogenous spot BTC return $\Delta \ln P^{\text{exo}}_t$ and AI/HPC equity factor return $\Delta \ln F_t$ via a correlated bivariate Merton jump-diffusion with shared compound-Poisson jumps. Independent standard normal innovations $\epsilon_{1,t}, \epsilon_{2,t} \sim \mathcal{N}(0, 1)$ are correlated via Cholesky decomposition with $\rho \in [-1, 1]$ (valid including the singular limits $\rho = \pm 1$; $\rho$ governs diffusion correlation only, whereas unconditional return correlation also reflects shared jumps):

$$Z_{P,t} = \epsilon_{1,t}, \qquad Z_{F,t} = \rho\,\epsilon_{1,t} + \sqrt{1 - \rho^2}\,\epsilon_{2,t}.$$

Shared jump counts $J_t \sim \operatorname{Poisson}(\lambda_J \Delta t_{\text{yr}})$ ($\lambda_J \ge 0$ in $\text{yr}^{-1}$) produce independent log-jumps $Y_j \sim \mathcal{N}(\mu_J, \sigma_J^2)$ for $j = 1, \dots, J_t$, where $\mu_J$ and $\sigma_J \ge 0$ are dimensionless log-return parameters and $\beta_{J,\text{AI}}$ is the dimensionless AI co-jump sensitivity. Both $\mu_P$ (`btc_drift_annual`) and $\mu_F$ (`ai_equity_drift_annual`) in $\text{yr}^{-1}$ are defined as **compensated proportional expected level-growth rates** under the isolated exogenous process, subtracting $\kappa_J = \exp(\mu_J + \tfrac{1}{2}\sigma_J^2) - 1$ from BTC and the exact AI co-jump compensator $\kappa_{J,\text{AI}} = \exp(\beta_{J,\text{AI}}\mu_J + \tfrac{1}{2}\beta_{J,\text{AI}}^2\sigma_J^2) - 1$ from $F_t$:

$$\Delta \ln P^{\text{exo}}_t = \left(\mu_P - \tfrac{1}{2}\sigma_P^2 - \lambda_J \kappa_J\right)\Delta t_{\text{yr}} + \sigma_P \sqrt{\Delta t_{\text{yr}}}\, Z_{P,t} + \sum_{j=1}^{J_t} Y_j,$$

$$\Delta \ln F_t = \left(\mu_F - \tfrac{1}{2}\sigma_F^2 - \lambda_J \kappa_{J,\text{AI}}\right)\Delta t_{\text{yr}} + \sigma_F \sqrt{\Delta t_{\text{yr}}}\, Z_{F,t} + \beta_{J,\text{AI}} \sum_{j=1}^{J_t} Y_j,$$

so $\mathbb{E}[P^{\text{exo}}_t / P^{\text{open}}_t] = \exp(\mu_P \Delta t_{\text{yr}})$ and $\mathbb{E}[F_{t+\Delta t} / F_t] = \exp(\mu_F \Delta t_{\text{yr}})$ hold identically for all $\lambda_J, \sigma_J, \beta_{J,\text{AI}}$. Stage 0 sets $P^{\text{exo}}_t = P^{\text{open}}_t \exp(\Delta \ln P^{\text{exo}}_t)$ and $F_{t+\Delta t} = F_t \exp(\Delta \ln F_t)$.

To observe intra-step drawdowns at any step size $\Delta t_h \in (0, 24]$ without sub-stepping bias, Stage 0 draws $U^{\text{bridge}}_t \sim \operatorname{Uniform}(0, 1)$ and evaluates the exact conditional Brownian-bridge diffusive log-minimum $m^{\text{diff}}_t$ given the diffusive increment $\Delta x^{\text{diff}}_t = (\mu_P - \tfrac{1}{2}\sigma_P^2 - \lambda_J\kappa_J)\Delta t_{\text{yr}} + \sigma_P\sqrt{\Delta t_{\text{yr}}}\,Z_{P,t}$:

$$m^{\text{diff}}_t = \tfrac{1}{2}\!\left(\Delta x^{\text{diff}}_t - \sqrt{(\Delta x^{\text{diff}}_t)^2 - 2\sigma_P^2 \Delta t_{\text{yr}} \ln U^{\text{bridge}}_t}\right) \le \min(0, \Delta x^{\text{diff}}_t).$$

Combining $m^{\text{diff}}_t$ with negative step jump excursions yields the exogenous intra-step log-minimum $m^{\text{exo}}_t = m^{\text{diff}}_t + \min\!\bigl(0, \sum_{j=1}^{J_t} Y_j\bigr)$ and relative intra-step drawdown $d^{\text{intra}}_t = 1 - \exp(m^{\text{exo}}_t) \in [0, 1)$, passed to Engine 5 derivatives liquidation triggers.

### 2.3 Engine 1: Conditional Poisson arrival splitting, zero-hashrate halt, and DAA window

Equilibrium network hashrate at epoch $k$ is derived authoritatively from consensus difficulty $D_k \ge 1.0$ (`initial_difficulty` $D_0$) and nominal target block interval $\tau_0 > 0$ (`target_block_seconds`):

$$H^{\text{eq}}_k = \frac{D_k \cdot 2^{32}}{\tau_0 \cdot 10^{18}} \quad (\text{EH/s}).$$

If a scenario configuration also specifies `initial_equilibrium_hashrate_ehs`, the runtime loader cross-checks relative agreement within $10^{-4}$ against $H^{\text{eq}}_0$ derived from $D_0$. Initial intra-epoch state $(b_0, \tau_{\text{epoch},0})$ is configurable and defaults to $(0, 0.0)$ at an epoch boundary.

Holding step-opening active network hashrate $H_t = \sum_{i=1}^N h^{\text{act}}_{i,t}$ fixed across $[t, t + \Delta t_{\text{sec}})$, Stage 1 advances block arrivals and difficulty retargets by exact conditional exponential interarrival splitting:

1. Initialize residual step time $r \leftarrow \Delta t_{\text{sec}}$ and step block count $K_t \leftarrow 0$.
2. **Total shutdown ($H_t = 0$):** Set $K_t = 0$, $b_{t+\Delta t} = b_t$, $D_{k_{t+\Delta t}} = D_{k_t}$, $\tau_{\text{epoch},t+\Delta t} = \tau_{\text{epoch},t} + \Delta t_{\text{sec}}$, and confirmation latency $T_z(0) = +\infty$ (emitted in outputs as JSON `null` with `chain_halted = true`), consuming zero PRNG draws.
3. **Positive hashrate ($H_t > 0$):** While $r > 0$, evaluate $\lambda_{\text{blk}}(D_k) = (H_t / H^{\text{eq}}_k) / \tau_0 > 0$, draw $\delta\tau = -\ln(U_{\text{blk}}) / \lambda_{\text{blk}}(D_k)$ from Stage 1's dedicated stream, advance $\tau_{\text{epoch}} \leftarrow \tau_{\text{epoch}} + r$ and exit if $\delta\tau > r$, or otherwise set $r \leftarrow r - \delta\tau$, $\tau_{\text{epoch}} \leftarrow \tau_{\text{epoch}} + \delta\tau$, $K_t \leftarrow K_t + 1$, $b \leftarrow b + 1$, and trigger a difficulty retarget whenever $b = N_{\text{epoch}}$.

Whenever $b = N_{\text{epoch}}$ inside the loop, Stage 1 records $\tau_{\text{realized},k} = \tau_{\text{epoch}} > 0$, updates difficulty with the consensus retarget clamp ($c_{\min} \in (0, 1]$, $c_{\max} \ge 1$) and proof-of-work minimum difficulty floor $D_{\min} = 1.0$, resets $b \leftarrow 0$ and $\tau_{\text{epoch}} \leftarrow 0$, increments $k \leftarrow k + 1$, recomputes $H^{\text{eq}}_k$, and continues until $r = 0$:

$$D_{k+1} = \max\!\left(1.0,\, D_k \cdot \operatorname{clamp}\!\left(\frac{N_{\text{epoch}} \tau_0}{\tau_{\text{realized},k}},\, c_{\min},\, c_{\max}\right)\right).$$

This event-splitting transition supports zero, one, or multiple retargets inside a single step. The scenario-contract step bound $\Delta t_{\text{sec}} \le N_{\text{epoch}} \tau_0 / c_{\max}$ serves as an operating resolution policy rather than a physical lower bound on stochastic Poisson epoch duration. As a consensus abstraction note, Bitcoin Core computes epoch timespans across `2015` inter-block timestamp gaps (`N_epoch - 1`) and quantizes the proof-of-work target into 32-bit compact `nBits`, introducing an expected `~0.05%` interval difference at `2016`-block epochs.

Engine 1 tracks two distinct security metrics under positive active hashrate ($H_t > 0$, $\phi_t = H_t / H^{\text{eq}}_{k_t} > 0$) with attacker margin $\epsilon > 0$:

1. **Instantaneous throughput barrier:** The minimum physical hashrate required to sustain a majority attack falls immediately with miner curtailment to $H^{\text{min}}_{\text{att}}(t) = (1 + \epsilon) H_t$ (`EH/s`), while idle fleet capacity $H_{\text{idle},t} = \sum_{i=1}^N (1 - \iota_{i,t})(h^{\text{inst}}_i - h^{\text{act}}_{i,t})$ expands simultaneously.
2. **Confirmation latency and single-regime expected work:** Within a single difficulty regime $D_k$, expected wall-clock confirmation latency for $z$ confirmations dilates to $T_z(t) = z \tau_0 / \phi_t$ (`s`), and expected hashes expended by an attacker matching $(1 + \epsilon) H_t$ over $T_z(t)$ equal $W_{\text{att}}(z) = (1 + \epsilon) z H^{\text{eq}}_k \cdot 10^{18} \tau_0$ (`hashes`, where $1\,\text{EH} = 10^{18}$ hashes). This fixed-$D_k$ expected-work proxy applies strictly to single-regime horizons and does not represent an exact double-spend catch-up probability; once downward retargeting ($D_{k+1} < D_k$) executes, $W_{\text{att}}(z)$ drops proportionally to $D_{k+1} / D_k$ as confirmation times re-normalize toward $z \tau_0$.

### 2.4 Engine 4: Fluid-weight priority fee clearing, eviction, and sat/vB revenue rule

Monetary transactions ($c = \text{mon}$, unit weight $w_{\text{mon}}$ `WU`) and data/inscription payloads ($c = \text{ins}$, unit weight $w_{\text{ins}}$ `WU`, with $0 < w_c \le W_{\text{eff}}$) arrive against continuous fluid weight queues $Q_{\text{mon},t}, Q_{\text{ins},t} \ge 0$ (`WU`) initialized from `(initial_monetary_backlog_wu, initial_inscription_backlog_wu)` and `initial_clearing_fee_sat_per_vb` $f_0 \ge f_{\min}$. Arrival intensities (`tx/s`) respond elastically to the prior clearing fee $f_t$ (`sat/vB`):

$$\lambda_c(f_t) = \lambda_{c,0} \cdot \left(1 + \frac{f_t}{f_{\text{ref}}}\right)^{-\varepsilon_c}, \qquad \varepsilon_{\text{ins}} > \varepsilon_{\text{mon}} > 0.$$

Stage 2 draws stochastic arrivals $A_{c,t} \sim \operatorname{Poisson}(\lambda_c(f_t)\Delta t_{\text{sec}})$ on its dedicated PRNG stream and forms pre-clearing queue weights $\tilde{Q}_{c,t} = Q_{c,t} + A_{c,t} w_c$.

Effective per-block user service budget is $W_{\text{eff}} = W_{\max} - W_{\text{res}} > 0$, deducting header/coinbase reserve `reserved_header_coinbase_wu` $W_{\text{res}} \ge 0$. Under active soft-fork consensus ($\Lambda^{\text{sf}}_t = 1$), disallowed inscription admission and service are scaled by $(1 - \psi_{\text{filter}})$; prior to activation, template-filtering pools reduce effective inscription block service capacity via Stage 4's $\Phi^{\text{filter}}_t \in [0, 1)$ to $C^{\text{ins}}_t = (1 - \Phi^{\text{filter}}_t)(K_t W_{\text{eff}} - S_{\text{mon},t}) \ge 0$. Higher-priority monetary demand clears first, followed by inscription payloads:

$$S_{\text{mon},t} = \min\bigl(\tilde{Q}_{\text{mon},t},\, K_t W_{\text{eff}}\bigr), \qquad S_{\text{ins},t} = \min\bigl(\tilde{Q}_{\text{ins},t},\, C^{\text{ins}}_t\bigr).$$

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

To prevent empty-block Poisson noise from falsely curtailing economic capacity or stranding idle cohorts at $L_{i,t} = 0$, dispatch compares **conditional expected gross mining revenue per `MWh`** against $p^{\text{cutoff}}_i$ with restart hysteresis $h^{\text{hyst}}_i \ge 0$ (`restart_hysteresis_usd_per_mwh`):

$$\widehat{\operatorname{Rev}}^{\text{MWh}}_{i,t} = \frac{3600 \bigl(S_{\text{sub}} + \hat{r}_{\text{fee},t}\bigr) P^{\text{exo}}_t}{\tau_0 H^{\text{eq}}_{k_t} \eta_i} \quad (\text{USD/MWh}).$$

For solvent cohorts ($\iota_{i,t} = 0$), next-step active hashrate updates by

$$h^{\text{act}}_{i,t+\Delta t} = \begin{cases} 0, & \widehat{\operatorname{Rev}}^{\text{MWh}}_{i,t} < p^{\text{cutoff}}_i, \\ h^{\text{inst}}_i, & \widehat{\operatorname{Rev}}^{\text{MWh}}_{i,t} \ge p^{\text{cutoff}}_i + h^{\text{hyst}}_i, \\ h^{\text{act}}_{i,t}, & \text{otherwise.} \end{cases}$$

Cohort equity index $E_{i,t}$ updates once per step using the non-overlapping exogenous-mark log-return $\Delta \ln P^{\text{step}}_t = \ln(P^{\text{exo}}_t / P^{\text{exo}}_{t-\Delta t})$ (which captures the prior step's liquidity impact plus the current step's exogenous innovation without double counting) and $\Delta \ln F_t$:

$$E_{i,t} = E_{i,t-\Delta t} \exp\bigl(\beta_{i,\text{BTC}} \Delta \ln P^{\text{step}}_t + \beta_{i,\text{AI}} \Delta \ln F_t\bigr), \qquad E^{\max}_{i,t} = \max\bigl(E^{\max}_{i,t-\Delta t}, E_{i,t}\bigr), \qquad d^{\text{eq}}_{i,t} = \ln\frac{E^{\max}_{i,t}}{E_{i,t}} \ge 0.$$

AI/HPC colocation net cashflow equals $R^{\text{AI}}_i \Delta t_{\text{day}}(1 - \chi_{i,t}\xi_i)$, where counterparty distress indicator $\chi_{i,t} = \mathbb{I}[F_{t+\Delta t} < \theta_{\text{cp},i}]$ applies haircut $\xi_i \in [0, 1]$. Pre-financing USD cash is

$$C^{\text{pre}}_{i,t} = C_{i,t} + \theta^{\text{sell,op}}_i \Delta B^{\text{mine}}_{i,t} P^{\text{exo}}_t + \operatorname{CF}^{\text{energy}}_{i,t} + R^{\text{AI}}_i \Delta t_{\text{day}}(1 - \chi_{i,t}\xi_i) - (\operatorname{Opex}^{\text{fix}}_i + D^{\text{serv}}_i)\Delta t_{\text{day}}.$$

Whenever $C^{\text{pre}}_{i,t} < C^{\min}_i$, cohort $i$ first accesses its USD credit revolver if its peak-to-trough equity drawdown satisfies $d^{\text{eq}}_{i,t} \le \delta_{\text{refi},i}$ (`refinancing_max_equity_drawdown`) and $L^{\text{miner}}_{i,t} < L^{\max}_i$ (`max_revolver_debt_usd`), drawing $\Delta L_{i,t} = \min(C^{\min}_i - C^{\text{pre}}_{i,t},\, L^{\max}_i - L^{\text{miner}}_{i,t})$ and updating $L^{\text{miner}}_{i,t+\Delta t} = L^{\text{miner}}_{i,t} + \Delta L_{i,t}$. Any remaining shortfall $\Delta C^{\text{short}}_{i,t} = \max(0, C^{\min}_i - C^{\text{pre}}_{i,t} - \Delta L_{i,t})$ triggers a distressed BTC treasury sale order sized at $P^{\text{exo}}_t$:

$$\Delta B^{\text{sell}}_{i,t} = \min\!\left(B_{i,t} + (1 - \theta^{\text{sell,op}}_i)\Delta B^{\text{mine}}_{i,t},\, \frac{\Delta C^{\text{short}}_{i,t}}{P^{\text{exo}}_t}\right),$$

immediately updating inventory $B_{i,t+\Delta t} = B_{i,t} + (1 - \theta^{\text{sell,op}}_i)\Delta B^{\text{mine}}_{i,t} - \Delta B^{\text{sell}}_{i,t}$ and settling USD cash in Stage 5 at realized execution price $P^{\text{exec}}_t$ via $C_{i,t+\Delta t} = C^{\text{pre}}_{i,t} + \Delta L_{i,t} + \Delta B^{\text{sell}}_{i,t} P^{\text{exec}}_t$. If post-settlement $C_{i,t+\Delta t} < 0$ and $B_{i,t+\Delta t} = 0$, cohort $i$ enters permanent insolvency shutdown ($\iota_{i,t+\Delta t} = 1$, $h^{\text{act}}_{i,t+\Delta t} = 0$), strictly distinct from reversible curtailment ($\iota_{i,t+\Delta t} = 0$).

### 2.6 Engine 3: Dynamic cohort-to-pool routing, entity bounds, censorship, and signaling feedback

Engine 3 couples Engine 2's active cohort hashrates to dynamic pool shares and feeds template-filtering capacity outbound into Engine 4. A row-normalized cohort-to-pool routing matrix $W_{i,p} \ge 0$ ($\sum_{p=1}^{P_{\text{pool}}} W_{i,p} = 1$) determines dynamic nominal pool share $s_{p,t} = (\sum_{i=1}^N h^{\text{act}}_{i,t} W_{i,p}) / H_t$ whenever $H_t > 0$ (undefined and emitted as `null` when $H_t = 0$).

Named beneficial entities $g \in \{1, \dots, G\}$ hold template-controlling share $e_{g,t} = \sum_{p:\, g(p)=g,\, \neg\text{res}(p)} s_{p,t}(1 - \theta^{\text{SV2}}_p)$, separated from dispersed residual buckets (`is_residual_bucket = true`, aggregate template share $e_{\text{res},t} = \sum_{p:\, \text{res}(p)} s_{p,t}(1 - \theta^{\text{SV2}}_p)$). Engine 3 reports exact lower-bound (atomized residual) and upper-bound (single-coalition residual) entity HHI in `[0, 1]` decimal units (`HHI_{10k} = 10{,}000 \cdot \operatorname{HHI}` for legacy comparison):

$$\operatorname{HHI}^{\text{LB}}_{\text{entity},t} = \sum_{g=1}^G e_{g,t}^2, \qquad \operatorname{HHI}^{\text{UB}}_{\text{entity},t} = \sum_{g=1}^G e_{g,t}^2 + e_{\text{res},t}^2.$$

The entity-adjusted Nakamoto Coefficient $\operatorname{NC}_{51\%,t} = \min\{|A| : A \subseteq \{1,\dots,G\},\, \sum_{g \in A} e_{g,t} > 0.50\}$ returns `null` (`no_entity_majority = true`) whenever $\sum_{g=1}^G e_{g,t} \le 0.50$ (such as under high Stratum V2 decentralization). Under conditional i.i.d. block-winner attribution over horizon $k_{\text{cens}}$ (`censorship_horizon_blocks`), coalition $A$'s probability of excluding a target non-SV2 transaction across $k_{\text{cens}}$ consecutive blocks is $P_{\text{cens}}(A, k_{\text{cens}}) = \bigl(\sum_{g \in A} e_{g,t}\bigr)^{k_{\text{cens}}}$.

Version-bit signaling (`s_{p,t}`) is separated from template control (`1 - \theta^{\text{SV2}}_p`) and evaluated on a consistent per-winning-block basis (`BTC/winning block`): pool $p$ signals ($\sigma^{\text{sig}}_{p,t} = 1$) if and only if its ideological utility exceeds expected per-winning-block inscription fee forfeiture plus switching penalty, $u^{\text{ideo}}_p > \psi_{\text{filter}} \hat{r}_{\text{ins},t} + c^{\text{switch}}_p$. Aggregate signaling share $S^{\text{sig}}_t = \sum_{p=1}^{P_{\text{pool}}} s_{p,t}\sigma^{\text{sig}}_{p,t}$ drives $K_t$ Bernoulli($S^{\text{sig}}_t$) draws on Stage 4's dedicated PRNG stream into the rolling $W_{\text{sig}}$-block buffer $\mathcal{G}_t$ (`signaling_window_blocks`), locking in $\Lambda^{\text{sf}}_{t+\Delta t} = 1$ once $\frac{1}{W_{\text{sig}}}\sum_{b \in \mathcal{G}_t} \text{sig}_b \ge \theta_{\text{act}}$. Simultaneously, pre-activation template-filtering pools set $\Phi^{\text{filter}}_{t+\Delta t} = \sum_{p \in \mathcal{P}_{\text{filter}}} s_{p,t}(1 - \theta^{\text{SV2}}_p)\psi_{\text{filter}}$, coupling Engine 3 outbound into Engine 4's next-step inscription clearing capacity.

### 2.7 Engine 5: Closed stock-and-flow cascades, continuous-time OU impact, and settlement

All Engine 5 triggers observe the post-exogenous mark $P^{\text{exo}}_t$, intra-step excursion $m^{\text{exo}}_t$, and lagged return ring buffer $\mathcal{R}_t$, guaranteeing zero intra-step price circularity. Four closed stock-and-flow channels generate raw BTC sell volume $Q^{\text{raw}}_t$.

**Channel 1 — Spot ETF redemptions and futures basis unwinds (disjoint stocks):** From rolling $W_{\text{mom}}$-day cumulative log-return $R^{(W_{\text{mom}})}_t = \ln(P^{\text{exo}}_t / P_{t - W_{\text{mom}}})$ (`etf_momentum_window_days`), Spot ETF outflows deplete redeemable stock $A^{\text{ETF}}_t \ge 0$ via $\Delta t$-invariant exponential decay with daily hazard $\lambda^{\text{ETF}}_t = \chi_{\text{ETF}} \max(0, -R^{(W_{\text{mom}})}_t) / \max(A^{\text{ETF}}_t, \varepsilon_{\text{BTC}})$ (`1/day`):

$$Q^{\text{ETF,spot}}_t = A^{\text{ETF}}_t\Bigl(1 - \exp\bigl(-\lambda^{\text{ETF}}_t \Delta t_{\text{day}}\bigr)\Bigr), \qquad A^{\text{ETF}}_{t+\Delta t} = A^{\text{ETF}}_t - Q^{\text{ETF,spot}}_t.$$

Separately, basis arbitrage stock $A^{\text{basis}}_t \ge 0$ (`basis_initial_stock_btc`) unwinds spot hedges whenever annualized futures basis $b^{\text{fut}}_t$ (`pct/yr`, initialized from `initial_futures_basis_annual_pct`) drops below hurdle $b^{\text{hurdle}}$ (`basis_hurdle_annual_pct`), giving $Q^{\text{basis}}_t = \min\bigl(A^{\text{basis}}_t,\, \chi_{\text{basis}}\max(0, b^{\text{hurdle}} - b^{\text{fut}}_t)\Delta t_{\text{day}}\bigr)$ and $A^{\text{basis}}_{t+\Delta t} = A^{\text{basis}}_t - Q^{\text{basis}}_t$, with $Q^{\text{ETF}}_t = Q^{\text{ETF,spot}}_t + Q^{\text{basis}}_t$. Annualized futures basis updates via deterministic mean-reversion plus spot return sensitivity:

$$b^{\text{fut}}_{t+\Delta t} = b^{\text{fut}}_t + \kappa_{\text{basis}}(b^{\text{fut}}_{\text{eq}} - b^{\text{fut}}_t)\Delta t_{\text{day}} + \beta_{\text{basis}} \Delta \ln P^{\text{step}}_t,$$

parameterized by `equilibrium_futures_basis_annual_pct` ($b^{\text{fut}}_{\text{eq}}$), `basis_reversion_rate_per_day` ($\kappa_{\text{basis}} \ge 0$), and `basis_return_sensitivity_pct` ($\beta_{\text{basis}} \ge 0$), with `min_denominator_btc` ($\varepsilon_{\text{BTC}} > 0$) declared in configuration.

**Channel 2 — Corporate BTC treasury, gross-BTC equity multiple, debt tiers, and continuous disposal hazard:** Each modeled treasury entity $m$ defines its **equity-to-gross-BTC-value multiple** $\operatorname{mNAV}^{\text{gross}}_{m,t} = E^{\text{corp}}_{m,t} / (B^{\text{corp}}_{m,t} P^{\text{exo}}_t)$ when $B^{\text{corp}}_{m,t} > 0$ (`0.0` at $B^{\text{corp}}_{m,t} = 0$) and its **net-debt-to-BTC stress ratio** $\operatorname{LTV}^{\text{net}}_{m,t} = \max(0, L^{\text{conv}}_{m,t} + L^{\text{sec}}_{m,t} - C^{\text{corp}}_{m,t}) / (B^{\text{corp}}_{m,t} P^{\text{exo}}_t)$, distinguishing unsecured convertible debt $L^{\text{conv}}_{m,t}$ from margin-secured debt $L^{\text{sec}}_{m,t}$; `cost_basis_usd_per_btc` serves solely as an accounting unrealized-gain/loss benchmark rather than a liquidation trigger. Secondary-market passive index exclusion outflow $U^{\text{idx,total}}_m$ (`index_exclusion_equity_outflow_usd`) executes uniformly across $[t^{\text{idx,start}}_m,\, t^{\text{idx,start}}_m + W_{\text{idx},m}]$ (`index_exclusion_start_day`, `index_exclusion_window_days`) with step increment $\Delta U^{\text{idx}}_{m,t} = U^{\text{idx,total}}_m \cdot \Delta t^{\text{overlap}}_t / W_{\text{idx},m}$, applying log-equity pressure $-\gamma_{\text{eq},m} (\Delta U^{\text{idx}}_{m,t} / \max(E^{\text{corp}}_{m,t-\Delta t}, \varepsilon_{\text{USD}}))$ (with `min_denominator_usd` $\varepsilon_{\text{USD}} > 0$ declared in configuration) to $E^{\text{corp}}_{m,t}$ alongside leveraged BTC return $\beta^{\text{corp}}_m \Delta \ln P^{\text{step}}_t$ without subtracting secondary share sales from corporate cash $C^{\text{corp}}_{m,t}$. Whenever $B^{\text{corp}}_{m,t} > 0$, $\operatorname{mNAV}^{\text{gross}}_{m,t} < \theta_{\text{mNAV},m}$, and $\operatorname{LTV}^{\text{net}}_{m,t} > \theta_{\text{LTV},m}$ (or hard secured margin breach $L^{\text{sec}}_{m,t} / (B^{\text{corp}}_{m,t} P^{\text{exo}}_t) > \theta_{\text{sec,LTV},m}$), disposal proceeds at a continuous $\Delta t$-invariant daily hazard rate $\lambda^{\text{sale}}_m \ge 0$ (`forced_sale_rate_per_day` in `1/day`):

$$Q^{\text{corp}}_{m,t} = B^{\text{corp}}_{m,t}\Bigl(1 - \exp\bigl(-\lambda^{\text{sale}}_m \Delta t_{\text{day}}\bigr)\Bigr), \qquad B^{\text{corp}}_{m,t+\Delta t} = B^{\text{corp}}_{m,t} - Q^{\text{corp}}_{m,t}.$$

Executed USD proceeds $Q^{\text{corp}}_{m,t} P^{\text{exec}}_t$ pay down $L^{\text{sec}}_{m,t}$ first, then $L^{\text{conv}}_{m,t}$, and accrue any remaining surplus to $C^{\text{corp}}_{m,t}$, preventing spurious LTV-escalation loops.

**Channel 3 — Distressed miner sales:** $Q^{\text{miner}}_t = \sum_{i=1}^N \Delta B^{\text{sell}}_{i,t}$, directly coupled from Stage 3 inventory deductions.

**Channel 4 — Narrative shocks and derivatives open-interest liquidations:** Narrative shock arrivals $N^{\text{narr}}_t \sim \operatorname{Poisson}(\lambda_{\text{narr}}\Delta t_{\text{yr}})$ (`narrative_shock_intensity_per_year`) on Stage 5's dedicated PRNG stream produce $Q^{\text{narr}}_t = N^{\text{narr}}_t q_{\text{narr}}$. Derivatives liquidations evaluate Stage 0's Brownian-bridge intra-step drawdown $d^{\text{intra}}_t = 1 - \exp(m^{\text{exo}}_t)$ against `derivatives_cascade_drawdown_trigger` $\theta_{\text{dd}}$ and `maintenance_margin_band` $b_{\text{maint}} > 0$: whenever $d^{\text{intra}}_t > \theta_{\text{dd}}$, open interest $O^{\text{deriv}}_t$ liquidates $Q^{\text{margin}}_t = O^{\text{deriv}}_t \bigl(1 - \exp(-(d^{\text{intra}}_t - \theta_{\text{dd}}) / b_{\text{maint}})\bigr)$, and post-liquidation open interest mean-reverts toward $O^{\text{deriv}}_0$ via $O^{\text{deriv}}_{t+\Delta t} = \operatorname{clamp}\bigl((O^{\text{deriv}}_t - Q^{\text{margin}}_t) + \rho_{\text{OI}}(O^{\text{deriv}}_0 - (O^{\text{deriv}}_t - Q^{\text{margin}}_t))\Delta t_{\text{day}},\, 0,\, O^{\text{deriv}}_0\bigr)$, with $Q^{\text{deriv}}_t = Q^{\text{narr}}_t + Q^{\text{margin}}_t$.

OTC buffer absorption executes replenishment before admitting new off-book flow: $I^{\text{pre}}_{\text{OTC},t} = \max(0, I_{\text{OTC},t} - \rho_{\text{OTC}}\Delta t_{\text{day}})$, available headroom $H^{\text{OTC}}_t = \max(0, I_{\text{OTC},\max} - I^{\text{pre}}_{\text{OTC},t})$, off-book absorption $Q^{\text{OTC}}_t = \min\bigl(\omega_{\text{OTC}}(Q^{\text{ETF}}_t + \sum_{m=1}^{M_{\text{corp}}} Q^{\text{corp}}_{m,t} + Q^{\text{miner}}_t),\, H^{\text{OTC}}_t\bigr)$, and $I_{\text{OTC},t+\Delta t} = I^{\text{pre}}_{\text{OTC},t} + Q^{\text{OTC}}_t \in [0, I_{\text{OTC},\max}]$. Lit sell volume satisfies exact conservation $Q^{\text{raw}}_t = Q^{\text{ETF}}_t + \sum_{m=1}^{M_{\text{corp}}} Q^{\text{corp}}_{m,t} + Q^{\text{miner}}_t + Q^{\text{deriv}}_t = Q^{\text{lit}}_t + Q^{\text{OTC}}_t$ with $Q^{\text{lit}}_t \ge 0$.

Using lagged annualized realized volatility $\sigma_{\text{real},t} = \sqrt{\frac{8760}{\Delta t_h K_{\text{vol}}} \sum_{\ell=1}^{K_{\text{vol}}} (\Delta \ln P_{t-\ell\Delta t})^2}$ over `realized_vol_window_days` $W_{\text{vol}}$ ($K_{\text{vol}} = \max(1, \lfloor 24 W_{\text{vol}} / \Delta t_h \rfloor)$, initialized to $\sigma_P$), baseline daily traded volume proxy $V_0$ (`USD/day`), and dimensionless baseline sell-velocity ratio $q_{\text{vel},t} = (Q^{\text{lit}}_t P^{\text{exo}}_t) / (V_0 \Delta t_{\text{day}})$, contracted daily liquidity $V_{\text{eff}}(t)$ (`USD/day`) and effective dimensionless velocity ratio $q_{\text{eff},t}$ are

$$V_{\text{eff}}(t) = V_0 \max\!\left(d_{\min},\, \exp\!\left(-\alpha_{\text{vol}}\max\!\left(0, \frac{\sigma_{\text{real},t}}{\sigma_P} - 1\right) - \beta_{\text{vel}} q_{\text{vel},t}\right)\right), \qquad q_{\text{eff},t} = \frac{Q^{\text{lit}}_t P^{\text{exo}}_t}{V_{\text{eff}}(t)\Delta t_{\text{day}}}.$$

Permanent log-impact ($\gamma_{\text{perm}}$ dimensionless per daily $V_{\text{eff}}$ turnover) and the exact zero-order-hold Ornstein-Uhlenbeck temporary log-impact update ($\eta_{\text{temp}}$ in $\text{day}^{-1}$, $\kappa_{\text{rev}} \ge 0$ in $\text{day}^{-1}$) guarantee step-size invariance under grid refinement:

$$\Delta \ln P^{\text{perm}}_t = -\gamma_{\text{perm}} q_{\text{eff},t} \Delta t_{\text{day}} = -\gamma_{\text{perm}} \frac{Q^{\text{lit}}_t P^{\text{exo}}_t}{V_{\text{eff}}(t)},$$

$$\psi^{\text{temp}}_{t+\Delta t} = e^{-\kappa_{\text{rev}}\Delta t_{\text{day}}}\psi^{\text{temp}}_t + \eta_{\text{temp}} q_{\text{eff},t}^{\nu_{\text{imp}}} \phi_{\text{OU}}(\kappa_{\text{rev}}, \Delta t_{\text{day}}), \qquad \phi_{\text{OU}}(\kappa, \Delta) = \begin{cases} \dfrac{1 - e^{-\kappa\Delta}}{\kappa}, & \kappa > 0, \\[6pt] \Delta, & \kappa = 0. \end{cases}$$

Closing log-price $X_{t+\Delta t} = \operatorname{clamp}\!\bigl(\ln P^{\text{exo}}_t + \Delta \ln P^{\text{perm}}_t - (\psi^{\text{temp}}_{t+\Delta t} - \psi^{\text{temp}}_t),\, X_{\min},\, X_{\max}\bigr)$ yields strictly positive $P_{t+\Delta t} = \exp(X_{t+\Delta t})$. Finally, realized execution settlement price $P^{\text{exec}}_t$ blends off-book execution at $P^{\text{exo}}_t$ with lit execution at geometric mid-price $\sqrt{P^{\text{exo}}_t P_{t+\Delta t}}$ according to the OTC/lit share of OTC-eligible sales, settling Engine 2 miner cash $C_{i,t+\Delta t}$ and Engine 5 corporate treasury debt/cash without conservation leakage.

## 3. Deterministic PRNG partitioning, provenance, and Sobol sensitivity (`PSM-REQ-002`, `PSM-REQ-008`)

Every consensus constant, fleet cohort parameter, correlation entry, liquidity elasticity, and sensitivity bound resides in JSON-Schema-validated scenario files under [configuration](../configuration/README.md) (`configuration/scenario.schema.json`), loaded into strongly typed Rust structs in `powsec-core`. Subsections 3.1 and 3.2 specify the domain-separated PRNG replay architecture, provenance hashing rules, and global Sobol sensitivity design.

### 3.1 Domain-separated `(path, stage)` `ChaCha20Rng` streams, draw schedule, and provenance

From the 32-byte decoded `seed_hex` $K_0$, `powsec-core` derives an independent 256-bit `ChaCha20Rng` seed per `(path m, stage s)` via SHA-256 domain separation, plus a dedicated Owen-scramble seed for Sobol quasi-random designs:

$$K_{m,s} = \operatorname{SHA-256}\!\bigl(\texttt{"powsec-v2-rng\x00"} \,\|\, K_0 \,\|\, \operatorname{le64}(m) \,\|\, \operatorname{le32}(s)\bigr), \qquad K_{\text{sobol}} = \operatorname{SHA-256}\!\bigl(\texttt{"powsec-v2-sobol\x00"} \,\|\, K_0\bigr).$$

Table 2 fixes the exact stage-isolated stream allocation, ordered per-step random draw schedule, and zero-count boundary behavior so ablating or altering one engine never perturbs the random draws of another.

**Table 2.** Per-step domain-separated PRNG stream allocation and draw schedule. `Stage ID and owner` identifies the pipeline stage and owning engine, `Derived stream key` specifies the 256-bit seed derivation input, `Ordered per-step random draws` fixes the exact consumption sequence within a step, and `Zero-count and boundary behavior` defines how empty events preserve stream isolation.

| Stage ID and owner | Derived stream key | Ordered per-step random draws | Zero-count and boundary behavior |
|---|---|---|---|
| Stage 0 (Exogenous Shock Driver) | $K_{m,0}$ | $(\epsilon_{1,t}, \epsilon_{2,t}, U^{\text{bridge}}_t, J_t)$ followed by $Y_1, \dots, Y_{J_t}$ | Draws zero $Y_j$ normals when $J_t = 0$ |
| Stage 1 (Engine 1: DAA and Blocks) | $K_{m,1}$ | Sequential $U_{\text{blk}}$ draws until residual time $r = 0$ | Draws zero uniforms when $H_t = 0$ |
| Stage 2 (Engine 4: Fee Clearing) | $K_{m,2}$ | $(A_{\text{mon},t}, A_{\text{ins},t})$ Poisson arrivals | Priority clearing and eviction consume zero draws |
| Stage 3 (Engine 2: Miner Dispatch) | `none (deterministic)` | Zero random draws | All dispatch, credit, and sale sizing is deterministic |
| Stage 4 (Engine 3: Pool and Governance) | $K_{m,4}$ | $K_t$ Bernoulli($S^{\text{sig}}_t$) signaling indicators | Draws zero indicators when $K_t = 0$ |
| Stage 5 (Engine 5: Institutional Cascade) | $K_{m,5}$ | $N^{\text{narr}}_t$ Poisson narrative shock count | Liquidation, OTC refill, and OU impact consume zero draws |

Parallel Monte Carlo execution (`rayon`) writes each trajectory $m \in \{0, \dots, M - 1\}$ into preallocated slot `results[m]`, followed by a strict ascending path-index reduction ($m = 0, \dots, M - 1$), ensuring bit-identical floating-point aggregates across any thread count. In `M2`, `Cargo.lock` pins `rand_chacha` and all distribution-sampling crates, and every simulation run hashes raw scenario JSON bytes (`config_sha256`) and raw `data/` manifest bytes (`dataset_manifest_sha256`, or `"synthetic-unpinned"` with `dataset_mode: "synthetic"` for synthetic fixtures) alongside `seed_hex`, `crate_version`, `schema_version`, and `target_triple` in its emitted run receipt.

### 3.2 Global variance-based Sobol sensitivity design

Global sensitivity analysis evaluates independent latent coordinates $\mathbf{u} \in [0, 1]^d$ mapped bijectively and constraint-preservingly into valid scenario vectors $\theta = T(\mathbf{u})$. Ordered elasticities and thresholds are parameterized via strictly positive increments so input independence holds across $\mathbf{u}$ and zero invalid parameter combinations are rejected.

The primary scalar estimand $g(\mathbf{u})$ averages across $M_{\text{inner}}$ paths using **common random numbers** (shared `(path, stage)` keys $K_{m,s}$ across design rows), defaulting to tail active-hashrate survival exceedance probability alongside configurable scalar functionals for peak epoch duration and maximum log-price drawdown:

$$g(\mathbf{u}) = \frac{1}{M_{\text{inner}}} \sum_{m=0}^{M_{\text{inner}}-1} \mathbb{I}\!\left[\min_{0 \le t \le T} \frac{H_t\bigl(T(\mathbf{u}), \omega_m\bigr)}{H_0} < \theta_{\text{crit}}\right].$$

Base sample count is restricted to powers of two $N_{\text{sobol}} = 2^q \ge 16$ to preserve digital-net balance over Owen-scrambled (`K_sobol`) pick-freeze matrices $\mathbf{A}, \mathbf{B}, \mathbf{A}^{(j)}$ ($N_{\text{sobol}}(d + 2)$ evaluations). First-order ($S_j$) and total-effect ($S_{T_j}$) indices follow the Saltelli and Jansen estimators:

$$S_j = \frac{\operatorname{Var}(\mathbb{E}[g \mid u_j])}{\operatorname{Var}(g)}, \qquad S_{T_j} = \frac{\mathbb{E}[\operatorname{Var}(g \mid \mathbf{u}_{-j})]}{\operatorname{Var}(g)},$$

with an explicit zero-variance guard ($\operatorname{Var}(g) \le 10^{-15} \implies$ `null` indices with `constant_estimand = true`) and block-bootstrap 95% confidence intervals across pick-freeze rows.

## 4. Ex-post backtest and ablation protocol (`M3`)

To preserve strict methodological transparency between the February 2026 preprint and the follow-up study (`M4`), `M3` separates frozen ex-ante artifacts from conditioned structural hindcasts and matched-stream ablations. Subsections 4.1 and 4.2 define the evaluation regimes, outcome-to-artifact map, and dependence-aware scoring rules.

### 4.1 Information sets, forecast vs. hindcast separation, and matched-stream ablations

Milestone `M3` executes three strictly separated evaluation regimes against the SHA-256-pinned empirical corpus in [data](../data/README.md):

1. **Frozen `v1.2.0` ex-ante evaluation (origin `2026-02-17`):** Consumes immutable SHA-256-verified CSV files in `legacy/python-v1/output/` ([PROVENANCE](../legacy/PROVENANCE.md) Table 1) without re-running unpinned Python packages, scoring only targets actually emitted by those CSVs and marking unmodeled observables `N/A (not emitted by v1.2.0)`.
2. **Conditioned `v2.0` structural hindcast (`2026-02-18` through `2026-12-06`):** Runs `powsec-core` with structural parameters calibrated exclusively on pre-cutoff (`<= 2026-02-17`) data plus observed exogenous macro and AI equity-factor paths. Because late-2026 mechanism design was informed by post-February events, this evaluation is classified explicitly as an **ex-post conditioned structural hindcast**, whereas prospective out-of-sample claims require untouched post-freeze observations collected after `M1`/`M2`.
3. **Matched-stream leave-one-out and pairwise ablations:** Disables each coupling channel (`Engine 1` discrete retargeting vs. continuous `v1` proxy, `Engine 2` AI equity and counterparty beta, `Engine 3` cohort-pool routing and filtering feedback, `Engine 4` elastic fee eviction, `Engine 5` depth evaporation and corporate treasury gate) under identical `(path, stage)` `ChaCha20Rng` keys (`§3.1`), reporting both leave-one-out and Shapley/interaction contrasts without assuming additive decomposition.

### 4.2 Outcome-to-artifact scoring matrix and loss functions

Table 3 fixes the outcome-to-artifact alignment, units, regimes, and statistical uncertainty estimators used across every `M3` comparison.

**Table 3.** Outcome-to-artifact scoring matrix for M3 backtests. `Empirical target and horizon` names the observed benchmark series and window, `Frozen v1.2.0 artifact and column` identifies the immutable legacy CSV column or marks unmodeled targets, `v2.0 output series and regime` specifies the evaluated powsec-core output and hindcast classification, and `Scoring rule and uncertainty estimator` fixes the loss function and serial-dependence-aware standard error method.

| Empirical target and horizon | Frozen v1.2.0 artifact and column | v2.0 output series and regime | Scoring rule and uncertainty estimator |
|---|---|---|---|
| Spot BTC price (`USD/BTC`, `2026-02-18` to `2026-12-06`) | `stress_test_data.csv` (`btc_price`) and `institutional_exit_cascade.csv` (`btc_price`) | Conditioned hindcast $P_t$ (`q = 0.05, 0.50, 0.95`) | RMSE, pinball loss, exceedance coverage, stationary block-bootstrap SEs |
| Network active hashrate and difficulty (`EH/s`, `2026-02` to `2026-12`) | `stress_test_data.csv` (`difficulty_factor`, `cap_WULF..cap_CLSK`, `security_degradation`) | Conditioned hindcast $H_t$, $D_{k_t}$, cohort $h^{\text{act}}_{i,t}$ | RMSE, pinball loss, Newey-West HAC and block-bootstrap SEs |
| Realized 2016-block epoch durations (`s`, `2026-02` to `2026-12`) | `N/A (not emitted by v1.2.0)` | Conditioned hindcast $\tau_{\text{realized},k}$ | Pinball loss (`0.05, 0.50, 0.95`), exceedance rate, block-bootstrap CIs |
| Inscription fee share and fee rate (`sat/vB`, `2026-02` to `2026-12`) | `N/A (not emitted by v1.2.0)` (`content_pollution_data.csv` pre-`2026-02` in-sample only) | Conditioned hindcast $R_{\text{fee,ins},t}/R_{\text{fee},t}$ and $f_t$ | RMSE, pinball loss, Newey-West HAC SEs |
| Pool concentration (`NC`, `HHI`) and `BIP-110` (`Aug 2026`) | `hashrate_concentration_data.csv` (`nakamoto_coeff`, `hhi` $\times 10^{-4}$; `N/A` for `BIP-110`) | Hindcast $NC_{51\%,t}$, $HHI^{\text{LB/UB}}_{\text{entity},t}$, $S^{\text{sig}}_t$ | Rank agreement, binomial and block-bootstrap CIs |
| AI-pivot vs. pure-play equity spread (`Dec 4` / `2026-02`–`12`) | `N/A (not emitted by v1.2.0)` | Hindcast $\Delta \ln E_{i,t}$ cohort spread | RMSE, pinball loss, exceedance calibration, block-bootstrap CIs |
| ETF flows and `MSTR`/MSCI `mNAV` (`2026-02`–`12`) | `institutional_exit_cascade.csv`, `institutional_exit_risk.csv` (`btc_sold_this_month`, `exits_this_month`, `months_to_trigger`; `N/A` `mNAV`) | Hindcast $Q^{\text{ETF}}_t$, $Q^{\text{corp}}_{m,t}$, $\text{mNAV}^{\text{gross}}_{m,t}$ | RMSE, pinball, exceedance, block-bootstrap SEs |

Point forecasts are scored by root-mean-square error ($\operatorname{RMSE} = \sqrt{\frac{1}{T}\sum_{t=1}^T (y_t - \hat{y}_t)^2}$), predictive quantiles at $q \in \{0.05, 0.50, 0.95\}$ by the asymmetric pinball loss $L_q(y, \hat{y}_q) = (y - \hat{y}_q)\bigl(q - \mathbb{I}[y < \hat{y}_q]\bigr)$, and tail thresholds by empirical exceedance coverage. Uncertainty intervals for all serially correlated time series use stationary block-bootstrap resampling or Newey-West heteroskedasticity- and autocorrelation-consistent (HAC) standard errors.
