"""Architecture 8: a large version of the strongest family among 1, 2 and 4, trained on
Bitcoin and the Binance coins together, then fine-tuned on Bitcoin.
usage: run_pool.py TAG FAMILY(1|2|4) MODE(pooled|solo) [--years=..] [--E=3] [--maxep=n] [--variant=v]
Writes pooled-large@Y.npz and pooled-nofinetune@Y.npz (MODE pooled) or large-solo@Y.npz."""
import copy
import os
import sys
import time

import numpy as np
import torch

import nets
import prep
from configs import LARGE, MASTER
from run_nets import ordinal

YEARS = list(range(2020, 2027))


def phase(model, pack, rows, cutoff, lr, wd, steps, B, gen, max_epochs, patience=None, watch=None, watch_cutoff=None):
    """Train; with `watch`, stop on the mean relative loss over members and heads and return
    to the best state. Returns the number of epochs kept."""
    dev, E = pack.device, model.E
    days = getattr(model, "days", 0)
    opt = torch.optim.AdamW(model.parameters(), lr, weight_decay=wd)
    _, start = nets.forward_rows(model, pack, rows[:: max(1, len(rows) // 4000)], cutoff)
    wgt = 1 / start.mean(0).clamp(min=1e-9)
    rows_t = torch.tensor(rows, device=dev)
    best, best_epoch, state = None, 0, None
    if watch is not None:
        _, ref = nets.forward_rows(model, pack, watch, watch_cutoff)
        best, state = float(ref.mean()), copy.deepcopy(model.state_dict())
    for epoch in range(1, max_epochs + 1):
        model.train()
        for _ in range(steps):
            pick = torch.randint(len(rows), (E, B), generator=gen)
            b = pack.batch(rows_t[pick.to(dev)], model.need, cutoff, days)
            per = (nets.qlike(model(b), b) * b["mask"]).sum(1) / b["mask"].sum(1).clamp(min=1)
            loss = (per * wgt).sum()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0 * E)
            opt.step()
        if watch is not None:
            _, score = nets.forward_rows(model, pack, watch, watch_cutoff)
            if float(score.mean()) < best * (1 - 1e-4):
                best, best_epoch, state = float(score.mean()), epoch, copy.deepcopy(model.state_dict())
            if epoch - best_epoch >= patience:
                break
    if watch is not None:
        model.load_state_dict(state)
        return best_epoch
    return max_epochs


def fit_year(coins, family, mode, Y, dev, E, maxep=None):
    cfg = dict(LARGE[family])
    if maxep:
        cfg["max_epochs"] = maxep
    use = [coins["btc"]] + ([c for k, c in coins.items() if k.endswith("USDT")] if mode == "pooled" else [])
    pack = nets.Pack(use, dev)
    probe = nets.Net(cfg, 1, 16, nets.scales(pack, np.arange(400, 800), cfg))
    ok = pack.valid(probe.need, cfg.get("days", 0))
    cutoff, hi = ordinal(f"{Y - 1}-12-31"), ordinal(f"{Y}-12-31")
    allrows = np.flatnonzero(ok & (pack.ord < cutoff))
    btc = allrows[pack.coin[allrows] == 0]
    pred = np.flatnonzero(ok & (pack.coin == 0) & (pack.ord > cutoff) & (pack.ord <= hi))
    watch = btc[int(len(btc) * 0.85):]
    watch = watch[pack.ord[watch] + 7 <= cutoff]
    early_cut = int(pack.ord[watch].min()) - 1
    seed = MASTER + 1000 * Y + 500 + family
    t0 = time.time()

    def make(rows, cut, s):
        torch.manual_seed(s)
        model = nets.Net(cfg, E, 16, nets.scales(pack, rows, cfg)).to(dev)
        nets.ols_init(model, pack, rows, cut)
        return model

    lr, wd, steps, B, pat = cfg["lr"], cfg["wd"], cfg["steps"], cfg["batch"], cfg["patience"]
    gen = torch.Generator().manual_seed(seed)
    early = allrows[pack.ord[allrows] < early_cut]
    model = make(early, early_cut, seed)
    e1 = phase(model, pack, early, early_cut, lr, wd, steps, B, gen, cfg["max_epochs"], pat, watch, cutoff)
    e2 = 0
    if mode == "pooled":
        e2 = phase(model, pack, early[pack.coin[early] == 0], early_cut, lr / 5, wd, steps, B, gen, 8, 3, watch, cutoff)
    # stage 2: the same on all training days
    model = make(allrows, cutoff, seed + 1)
    phase(model, pack, allrows, cutoff, lr, wd, steps, B, gen, e1)
    before, _ = nets.forward_rows(model, pack, pred, 10**9)
    phase(model, pack, btc, cutoff, lr / 5, wd, steps, B, gen, e2)
    after, _ = nets.forward_rows(model, pack, pred, 10**9)
    info = dict(days=pack.day[pred], epochs=np.full((E, 4), e1), watch=np.ones((E, 4)), seconds=time.time() - t0, parameters=model.size(),
                train_rows=len(allrows), finetune_epochs=e2, coins=len(use), btc_rows=len(btc))
    return before.cpu().numpy(), after.cpu().numpy(), info, model


def main():
    tag, family, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    opt = {a.split("=")[0][2:]: (a.split("=")[1] if "=" in a else True) for a in sys.argv[4:] if a.startswith("--")}
    years = [int(y) for y in opt["years"].split(",")] if "years" in opt else YEARS
    E = int(opt.get("E", 3))
    out_dir = os.path.join(prep.OUT, tag + (f"#{opt['variant']}" if "variant" in opt else ""))
    os.makedirs(out_dir, exist_ok=True)
    coins = prep.get(tag)
    for Y in years:
        name = "pooled-large" if mode == "pooled" else "large-solo"
        path = os.path.join(out_dir, f"{name}@{Y}.npz")
        if os.path.exists(path):
            continue
        before, after, info, _ = fit_year(coins, family, mode, Y, "mps", E, int(opt["maxep"]) if "maxep" in opt else None)
        np.savez_compressed(path, logf=after, **info)
        if mode == "pooled":
            np.savez_compressed(os.path.join(out_dir, f"pooled-nofinetune@{Y}.npz"), logf=before, **info)
        print(f"{name} family {family} {Y} coins {info['coins']} rows {info['train_rows']} (btc {info['btc_rows']}) params {info['parameters']} "
              f"epochs {int(info['epochs'][0, 0])}+{info['finetune_epochs']} {info['seconds']:.0f}s", flush=True)
    print("POOL DONE", mode, flush=True)


if __name__ == "__main__":
    main()
