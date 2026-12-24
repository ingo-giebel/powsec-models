"""Data check before the run: counts, dates, gaps, clipped days, and the unit identity of revenue per hash. No model, no target."""
import sys
import numpy as np
import lib
import panel
raw = panel.load(sys.argv[1])
btc, eth, ex = panel.derive(raw, print)
ep, st = lib.epoch_states(ex['adj'], ex['height'], ex['close_sec'])
K = 86400e12 / 2 ** 32
ratio = ex['R'] / ((raw['iss'] + raw['fee']) / raw['blk'] * K / st['D'])
i = np.isfinite(ratio)
print('revenue per hash, Coin Metrics against reward x 86400 / (difficulty x 2^32): days %d, median ratio %.6f, share within 1%%: %.3f, within 10%%: %.3f' % (i.sum(), np.median(ratio[i]), np.mean(np.abs(ratio[i] - 1) < 0.01), np.mean(np.abs(ratio[i] - 1) < 0.1)))
print('blocks found in the epoch at the last close:', st['n'][-1], 'epoch', st['k'][-1], 'days with n = 2016:', int((st['n'] == 2016).sum()), 'days with n outside 1..2016:', int(((st['n'] < 1) | (st['n'] > 2016)).sum()))
print('missing values inside the calendar (days):', {k: int(np.isnan(np.asarray(v, float)).sum()) for k, v in ex.items() if k in ('vol', 'fee', 'blk', 'R', 'height')})
