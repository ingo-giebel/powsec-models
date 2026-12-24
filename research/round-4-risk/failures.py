"""One row per candidate and target from results.json; reasons written after the run."""
import json
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = json.loads((O / "results.json").read_text()); V = R["verdicts"]
M, G = "measured", "guess"
why = {
"S1": {"HAR-RV": (M, "Too low before sudden jumps: outcome averages 1.26 times the forecast in 2020-2022. Without the five worst days the loss to the present model shrinks from -8.8% to -1.6%. A slightly better forecast since 2023 (+2.9%) does not make up for it."),
 "HAR up/down": (M, "Same weakness as HAR-RV (ratio 1.24 in 2020-2022). Splitting RV into up and down parts changes the loss by about 1.5 points or less in each test period."),
 "HAR jumps": (M, "Best of the four plain RV regressions in 2020-2022, still 4.2% worse than the present model there; nearly equal overall."),
 "HARQ": (M, "Noise correction adds little: within about 1.5 points of HAR-RV in both periods."),
 "GARCH": (M, "Level too high since 2023 (outcome is 0.81 of the forecast) and weaker ranking of days (correlation of logs 0.634 against 0.660 in 2020-2022)."),
 "GJR": (M, "As GARCH; the extra effect of falls does not help (1 point worse than GARCH)."),
 "Realized GARCH": (M, "Level far too high since 2023: outcome is 0.65 of the forecast, because its scale is learned from all years. With the best constant factor in hindsight it still trails the present model (0.427 against 0.413)."),
 "HAR two regimes": (M, "Better than the present model overall (+2.4%) and since 2023 (+4.9%), but 0.5% worse in 2020-2022, and Holm p is 0.067. Against the less noisy 5-minute outcome it is 2.7% worse."),
 "Average": (M, "Beats the present model in both periods (+2.0%, +3.7%, raw p 0.011) but was second on development years, so it is not tested.")},
"S7": {"HAR-RV": (M, "Better than the present model in both periods, but 21% worse on development years; January 2017 and November 2018 decide that.") ,
 "HAR up/down": (M, "As HAR-RV; the split adds nothing at seven days."), "HAR jumps": (M, "Loses since 2023 (-1.2%): level too high (ratio 0.84)."), "HARQ": (M, "As HAR-RV; noise correction changes the loss by less than 2 points."),
 "GARCH": (M, "Good in 2020-2022 (+10.5%), 18.8% worse since 2023: level too high (ratio 0.76)."), "GJR": (M, "As GARCH (ratio 0.76 since 2023)."), "Realized GARCH": (M, "Worst since 2023 (-32.8%): level too high (ratio 0.63). With the right level it would be about as good as the others (0.190 against 0.195)."),
 "HAR two regimes": (M, "Largest gain over the present model with small p (+7.5%, raw p 0.0005), but second on development years (-1.8%), so it is not tested."),
 "Average": (M, "Lower loss than the present model in both periods (+12.6%, +3.0%), but Holm p is 0.067. The gain is close to the smallest detectable one (7.7% at 5%, 10.2% at the strictest Holm level). It loses 5.3% in 2025 and 1.9% in 2026.")},
"V5": {"GJR, past surprises": (M, "Hit rate is right (4.8%), but limits rank days no better than the present model; 2.1 hundredths worse."), "GJR, extreme-value tail": (M, "At 5% the fitted tail equals the counted one: difference to past surprises on Bitcoin below 0.2 hundredths."),
 "CAViaR": (M, "Practically equal to the present model (+0.1)."), "Average": (M, "Equal to the present model on Bitcoin (+0.5, p 0.39) and 3.5 hundredths worse on six coins (one-sided p for a gain 0.99).")},
"V1": {"GJR, past surprises": (M, "Not better than the present model on Bitcoin (-1.0) and worse on six coins since 2023 (-7.5). Its exceedances come in clusters (independence p 0.009)."), "GJR, extreme-value tail": (M, "The fitted tail does not help at 1% either: 0.5 hundredths worse than counted surprises on Bitcoin, about 0.3 to 0.4 on six coins."),
 "CAViaR": (M, "Too few exceedances to learn from: 4 instead of 14.5 on Bitcoin since 2023, but 42 instead of 19 on Stellar."), "Average": (M, "2.6 hundredths better than the present model on Bitcoin (not significant), but 8.7 worse on six coins. Both halves are worse than the present model there: CAViaR by 17, the one-year rule by about 22.")},
"F7": {"Paths, GJR": (M, "Overstates the risk since 2023: riskiest fifth stated 25%, observed 15%."), "Best swing model": (M, "Lowest p against the rules (0.020), but third of four on development years; not tested."),
 "Self-exciting": (M, "Gain over the rules 4.3%, below the detectable 5.6%; ranks days poorly in 2020-2022 (area under the curve 0.58)."), "Boosting": (M, "No gain over the present model (0.0%): the extra 5-minute inputs do not add information for this target.")},
"D5": {"Published distribution": (M, "Too sure of itself: since 2023 it stated 63% where 16% followed. Beats the pace, but not past frequency (p 0.09)."), "Past surprises": (M, "Beats pace and frequency, misses 'better' only through Holm (0.070). Since 2023 it does not beat a rule outside the plan: ten minutes for every missing block, read as yes/no (-5.6%). Only 18 of 182 epochs had such a fall.")},
"B7": {"Power of 7 days": (M, "Good in 2020-2022 (+25%), worse than past frequency since 2023 (-6.4%): it overstates the riskiest fifth (21% stated, 14% observed)."), "Power of 14 days": (M, "No gain since 2023 (-1.0% against past frequency, 0.0% against Poisson). About 59% to 71% of the observed cases are then expected from chance alone, so little is left to forecast."), "Power of 28 days": (M, "Too slow: ranks days hardly better than chance (area under the curve 0.58).")}}
rows = []
for t, q in V.items():
    six = t == "V1"
    for k, c in (R[t]["six_coins"] if six else R[t])["candidates"].items():
        ch = k == q["candidate"]; b = R[t]["candidates"][k]; kind, text = why[t][k]
        rows.append(dict(target=t, candidate=k, chosen_on_development_years=ch, unit=R[t]["unit"], series="six coins" if six else "network" if t in ("D5", "B7") else "Bitcoin", gain_against_best_rule=c["gain_rule"], gain_against_present_model=c["gain_present"], bitcoin_only=dict(gain_rule=b["gain_rule"], gain_present=b["gain_present"], p_rules=b["p_rules"], p_present=b["p_present"]) if six else None,
            raw_p_against_all_rules=c["p_rules"], raw_p_against_present_model=c["p_present"], raw_p_better=c["p_better"], holm_p_better=q["holm_better"] if ch else None, holm_p_useful=q["holm_useful"] if ch else None,
            smallest_detectable_gain_against_rule={"at 5%": c["detectable_rule"][0], "at 0.05/7": c["detectable_rule"][1]}, smallest_detectable_gain_against_present={"at 5%": c["detectable_present"][0], "at 0.05/7": c["detectable_present"][1]}, verdict=q["verdict"] if ch else "not chosen, no verdict", reason=text, reason_is=kind))
extra = [dict(attempt="Copulas for joint falls of several coins", status="not run", cause="Not in the assignment; only the overlap of exceedances was measured."), dict(attempt="HEAVY model", status="not run", cause="The assignment asked for Realized GARCH or HEAVY; Realized GARCH was fixed in the protocol."),
         dict(attempt="Five-minute measures before 2012 and for the other coins", status="not run", cause="No such data were loaded; the other coins have hourly bars only."), dict(attempt="CAViaR at 1% for Stellar", status="run, unusable", cause="42 exceedances instead of 19; 1% of 400 days is four observations at the first fit.")]
(O / "failures.json").write_text(json.dumps(dict(rows=rows, attempts_not_run_or_unusable=extra), indent=1))
f = lambda x: f"{x:+.1f}"
for r in rows: print(f"| {r['target']} | {'**' if r['chosen_on_development_years'] else ''}{r['candidate']}{'**' if r['chosen_on_development_years'] else ''} | " + " / ".join(f(r['gain_against_best_rule'][p]) for p in ("A", "B", "AB")) + " | " + " / ".join(f(r['gain_against_present_model'][p]) for p in ("A", "B", "AB")) + f" | {r['raw_p_against_all_rules']:.2g} | {r['raw_p_against_present_model']:.2g} | {r['smallest_detectable_gain_against_rule']['at 5%']:.1f} / {r['smallest_detectable_gain_against_present']['at 5%']:.1f} |")
