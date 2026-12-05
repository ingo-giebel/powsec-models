---
title: "PoW Security Models v2.0 architectural and mathematical concept"
document_type: "concept"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models v2.0 architectural and mathematical concept

This specification defines the coupled multi-vector architecture of PoW Security Models `v2.0`, superseding the standalone Python modules of `v1.2.0` (`DOI: 10.5281/zenodo.18675186`) in light of empirical market realizations between February and December 2026 and peer technical feedback.

## 1. Empirical motivation: February 2026 predictions vs. late-2026 stress test

The February 2026 study evaluated four isolated risk models: miner capitulation with continuous partial difficulty adjustment, Ordinals/content pollution with fee dampening, mining-pool hashrate concentration, and compliance-driven institutional ETF exit cascades under static Almgren-Chriss execution. Between August and December 2026, live market events subjected every core hypothesis to an out-of-sample stress test:

1. **Confirmed — Miner stress band (`$49k–$68k`) and DAA stabilization:** Following the November 2026 drawdown (`-22.2%`) and the early-December cryptographic-narrative plus derivatives liquidation shock (`~$1.9B`), spot BTC tested `$48.2k–$50.6k`. Network hashrate retreated orderly from its late-2025 peak (`~1,110–1,240 EH/s`) toward `~916–980 EH/s` (hashprice `~$22.75/PH/day`, average block intervals `~10.7 min`) without an uncontrolled death spiral, while new US industrial grid-cost legislation increased structural power-cost pressure.
2. **Confirmed — Pool concentration (`Nakamoto Coefficient = 3`) and fee-market governance:** Foundry USA, AntPool, and F2Pool retained `>50%` combined share (`Top-4 >70%`). In August 2026, the proposed anti-data soft fork `BIP-110` stalled at `2.53%` miner signaling, confirming empirically that protocol restrictions against fee-paying payloads fail against pool revenue incentives while congested fee markets self-regulate block space despite `>128M` cumulative inscriptions.
3. **Falsified assumption 1 — The AI/HPC pivot as an uncorrelated safe haven:** `v1.2.0` treated miner diversification into AI/HPC hosting (`CORZ`, `WULF`, `IREN`, `BTDR`) purely as a stabilizing buffer. On December 4, 2026, an AI-capex and hyperscaler counterparty selloff (`CRWV`, `NVDA`) triggered steeper single-day equity drawdowns among AI-pivot miners (`-7%` to `-13%`) than pure-play Bitcoin miners. Rather than eliminating risk, AI/HPC colocation imports correlated equity-market and hyperscaler credit beta into PoW infrastructure financing.
4. **Falsified assumption 2 — Institutional exit triggers and static crash liquidity:** November 2026 recorded the largest monthly US Spot BTC ETF net outflow since launch (`~$5.4–$6.2B`), yet zero outflows stemmed from Ordinals content-pollution compliance. Actual cascade drivers were macro/tech de-risking, CME basis-trade unwinds, passive equity-index exclusion mechanics on leveraged corporate BTC treasuries (Strategy / `MSTR` removal from MSCI indices effective November 30, 2026 with `~852k BTC` below its `~$75.4k` average cost basis), and acute post-quantum narrative shocks amplified by evaporating order-book depth.

## 2. Coupled five-engine architecture (`v2.0`)

`powsec-models v2.0` replaces the four uncoupled Python scripts with a coupled discrete-event and Monte Carlo Rust workspace (`powsec-core` and `powsec-cli`), where state variables feed across five domain modules at every simulation step:

### 2.1 Engine 1: Discrete 2016-block Poisson DAA and vulnerability window (`PSM-REQ-004`)

Instead of smoothing difficulty continuously across price steps, Engine 1 simulates stochastic Poisson block arrivals governed by active network hashrate $H(t)$ against consensus difficulty $D_k$ fixed throughout each 2016-block epoch $k$. When abrupt price or credit shocks force offline a fraction $1 - \phi$ of hashrate ($\phi \in (0, 1]$), expected block intervals stretch to $	au_0 / \phi$, dilating the retarget window from 14 days to $14 / \phi$ days (clamped at `[0.25, 4.0]` per epoch) and quantifying transient 51% double-spend and selfish-mining attack cost curves during the pre-retarget window.

### 2.2 Engine 2: Bivariate miner balance-sheet and AI/HPC equity-beta model (`PSM-REQ-005`)

Each modeled miner cohort carries configured ASIC efficiency tiers (`J/TH`), power PPA/grid tariffs (`$/kWh`, demand-response curtailment strikes), USD debt service schedules, BTC treasury holdings, and revenue shares split between PoW hashprice and AI/HPC hosting contracts. Equity refinancing access and distress probabilities respond jointly to a correlated bivariate shock vector $(\Delta P_{	ext{BTC}}, \Delta F_{	ext{AI/Equity}})$ plus hyperscaler counterparty default/repricing events, generating endogenous ASIC shutdowns and forced BTC treasury sales into Engine 5.

### 2.3 Engine 3: Entity-adjusted pool concentration and governance veto (`PSM-REQ-006`)

Engine 3 separates observable coinbase pool tags from beneficial entity control, custodian/proxy pooling, and Stratum V2 miner-side template selection (`Job Negotiation`). It computes nominal vs. entity-adjusted Nakamoto coefficients, Herfindahl-Hirschman indices, short-horizon censorship probabilities, and game-theoretic miner signaling equilibria calibrated against the August 2026 `BIP-110` failure.

### 2.4 Engine 4: Self-regulating congested fee-market thermostat

Engine 4 models block-space competition between monetary settlement transactions and price-elastic data/inscription demand under mempool congestion and dilated block intervals from Engine 1. Fee revenues feed back directly into miner hashprice in Engine 2, testing post-halving security-budget sustainability as block subsidies decay.

### 2.5 Engine 5: Endogenous panic-liquidity and institutional/treasury cascade (`PSM-REQ-007`)

Engine 5 replaces static constant-ADV Almgren-Chriss execution with a state-dependent market-microstructure impact kernel in which effective order-book depth $V_{	ext{eff}}(t)$ contracts non-linearly with realized volatility and liquidation velocity, constrained by OTC desk balance-sheet capacity. Forced flow aggregates four channels:
1. Spot ETF redemptions and futures basis-trade unwinds,
2. Corporate BTC treasury mNAV compression, convertible-debt / margin covenants, and passive index-deletion flows (`MSTR` / MSCI archetype),
3. Distressed miner BTC inventory sales from Engine 2, and
4. Exogenous narrative/cryptographic panic shocks coupled to derivatives open-interest liquidation cascades.

## 3. Zero-magic-number configuration and deterministic replay (`PSM-REQ-002`, `PSM-REQ-008`)

Every consensus constant, fleet parameter, correlation matrix, liquidity elasticity, and Monte Carlo horizon resides in versioned, JSON-Schema-validated scenario files under `data/` or workspace configuration, loaded into strongly typed Rust structs. Every run logs its `ChaCha20Rng` seed, scenario SHA-256, dataset manifest SHA-256, and Sobol global sensitivity indices.

## 4. Ex-post backtest protocol (`M3`)

To guarantee intellectual honesty between the February 2026 paper and the follow-up study (`M4`), `M3` executes two distinct runs against the frozen `2026-02` to `2026-12` empirical series in `data/`:
- **Frozen `v1.2.0` out-of-sample evaluation:** scores the exact February 2026 model parameters (`legacy/python-v1/`) against realized hashprice, hashrate, inscription share, pool concentration, and ETF/treasury price paths.
- **Calibrated `v2.0` structural evaluation:** quantifies how much residual variance and tail-risk underestimation is closed by discrete epoch dilation, bivariate AI/equity beta, corporate-treasury index mechanics, and endogenous liquidity evaporation.
