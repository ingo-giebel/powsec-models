"""Price impact of one forced sale under the Engine 5 formulas (engine5.rs:881-975),
for different step sizes. No simulation; one step, opening state of February 17.

Usage: python3.14 -I impact_example.py <snapshot-root>
"""
import json, math, sys
c = json.load(open(f"{sys.argv[1]}/configuration/ex-ante-bitcoin-20260217.json"))["engine5_liquidity_cascade"]
x = json.load(open(f"{sys.argv[1]}/configuration/ex-ante-bitcoin-20260217.json"))["exogenous_factors"]
P0, V0 = c["initial_btc_price_usd"], c["normal_daily_adv_usd"]

def step(lit_btc, price, hours, depth_link=True):
    days = hours / 24
    usd = lit_btc * price
    q_vel = usd / (V0 * days)
    depth = max(c["depth_floor_fraction"], math.exp(-c["velocity_depth_decay_beta"] * q_vel)) if depth_link else 1.0
    q_eff = usd / (V0 * depth * days)
    perm = -c["permanent_impact_gamma"] * q_eff * days
    k = c["temporary_reversion_rate_per_day"]
    temp = c["temporary_impact_eta"] * q_eff ** c["temporary_impact_exponent_nu"] * (1 - math.exp(-k * days)) / k
    return depth, perm, temp

print(f"leverage rule: open interest {c['derivatives_open_interest_btc']:,.0f} BTC, trigger {c['derivatives_cascade_drawdown_trigger']}, band {c['maintenance_margin_band']}")
mu, sd = x["jump_mean_log_btc"], x["jump_std_log_btc"]
need = math.log(1 - c["derivatives_cascade_drawdown_trigger"])
z = (need - mu) / sd
p_trig = 0.5 * (1 + math.erf(z / math.sqrt(2)))
print(f"a jump alone triggers the rule if its log size is below {need:.4f}: probability {p_trig:.2f} per jump")
print(f"hourly sale that puts depth at its floor: {math.log(1/c['depth_floor_fraction'])/c['velocity_depth_decay_beta']*V0/24/1e9:.2f} bn USD = {math.log(1/c['depth_floor_fraction'])/c['velocity_depth_decay_beta']*V0/24/P0:,.0f} BTC at {P0:,.0f}")
for jump in (-0.10, -0.14, -0.20):
    d = 1 - math.exp(jump)
    q = c["derivatives_open_interest_btc"] * (1 - math.exp(-(d - c["derivatives_cascade_drawdown_trigger"]) / c["maintenance_margin_band"]))
    price = P0 * math.exp(jump)
    print(f"\njump {jump:+.2f}: drawdown {d:.4f}, forced sale {q:,.0f} BTC = {q*price/1e9:.2f} bn USD")
    for hours, link in ((1, True), (24, True), (1, False)):
        depth, perm, temp = step(q, price, hours, link)
        print(f"  step {hours:>2} h, depth link {'on ' if link else 'off'}: depth factor {depth:.2f}, permanent {perm:+.3f} log ({math.expm1(perm):+.0%}), temporary {-temp:+.3f}; close {price*math.exp(perm-temp):,.0f}")
# fund rule in plain numbers
chi = c["etf_outflow_return_sensitivity"]
print(f"\nfund rule: a fall of 10% (log -0.105) over {c['etf_momentum_window_days']:.0f} days withdraws {chi*0.105:,.0f} BTC per day = {chi*0.105/c['etf_initial_aum_btc']:.2%} of opening holdings per day")
print(f"  permanent impact of that day's sale, depth unchanged, {1-c['otc_eligible_flow_fraction']:.0%} lit: {-c['permanent_impact_gamma']*chi*0.105*(1-c['otc_eligible_flow_fraction'])*P0/V0:+.4f} log per day")
print(f"  selling all opening fund holdings at unchanged depth and price, fully lit: {-c['permanent_impact_gamma']*c['etf_initial_aum_btc']*P0/V0:+.2f} log")
