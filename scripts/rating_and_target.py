# The call. Three defensible discount rates, one 12-month target method:
#   price-implied  what the price implies at the curve (fair_value_target_scenarios.R_IMP)
#   7.00%  Chevron's own median implied cost of equity 2016-2025 (implied_cost_of_equity_history.py) <- base
#   7.68%  CAPM with adjusted beta 0.642 (my old house rate)
# Target: each December 2028 Brent outcome weighted by CME options odds (options_implied_brent.py),
# valued at end-2027, half DCF from 2028 and half 2028 free cash at the 2025 yield of 5.9%.
import os, sys, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
PX, DIV = 210.95, 7.12
cdf = pd.read_csv(os.path.join(HERE, '..', 'results', 'options_implied_cdf_dec2028.csv'))
probs = np.diff(np.concatenate([[0.0], cdf.cdf.values])); probs[-1] += 1 - probs.sum()
def target(r, upl=None, fixed_brent=None):
    def one(b):
        pb = {y: (m.STRIP[y] if y == 2027 else max(m.STRIP[y] + b - 72.12, 1.0)) for y in m.YEARS}
        a = m.dcf(pb, m.CRACK, r=r, uplift=upl, start=2028)
        c = m.fcf(2028, pb[2028], m.CRACK[2028], (upl or {}).get(2028, 0)) / 0.059 / m.SH * 1000
        return max((a + c) / 2, 0.0)
    if fixed_brent is not None: return one(fixed_brent)
    return sum(p * one(b) for b, p in zip(cdf.brent.values, probs))
ret = lambda t: 100 * ((t + DIV) / PX - 1)
for lab, r in [('price-implied %.2f%%' % (100 * m.R_IMP), m.R_IMP), ("Chevron's own 2016-2025 median 7.00%", 0.07), ('CAPM 7.68%', (4.85 + 0.642 * 4.41) / 100)]:
    t = target(r); tp = target(r, m.uplift)
    print('%-40s fair value $%.2f, 12-month target $%.2f (%+.1f%%), with Chevron\'s plan $%.2f (%+.1f%%)' % (lab, m.dcf(m.STRIP, m.CRACK, r=r), t, ret(t), tp, ret(tp)))
R = 0.07
base, plan = target(R), target(R, m.uplift)
print('\nbase: 12-month target $%.2f, return %.1f%% with the dividend' % (base, ret(base)))
buy_t = PX * (1 + R + 0.05) - DIV
print('BUY needs the target at $%.2f: %.0f%% of Chevron\'s plan' % (buy_t, 100 * (buy_t - base) / (plan - base)))
t_mkt = target(m.R_IMP)
print('HOLD levels: SELL above $%.2f (where even the price-implied rate gives under 2%%), BUY below $%.2f (12%% on the base)' % ((t_mkt + DIV) / 1.02, (base + DIV) / 1.12))
q25 = float(np.interp(0.25, cdf.cdf.values, cdf.brent.values))
r_pre = (4.85 + 0.53 * 4.41) / 100
down = target(r_pre, fixed_brent=q25)
print('downside: pre-war beta 0.53 (%.2f%%) and Dec 2028 Brent at the options market\'s 25th percentile ($%.2f): target $%.2f (%+.1f%%); the market puts 25%% on oil at or below that' % (100 * r_pre, q25, down, ret(down)))
up_q = float(np.interp(0.75, cdf.cdf.values, cdf.brent.values))
up = target(m.R_IMP, m.uplift, fixed_brent=up_q)
print('upside: price-implied rate, Chevron delivers its plan, Brent at the 75th percentile ($%.2f): target $%.2f (%+.1f%%)' % (up_q, up, ret(up)))
lo, hi = 40.0, 140.0
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if m.dcf({y: mid for y in m.YEARS}, m.CRACK, r=R) < PX else (lo, mid)
print('flat Brent from 2027 that makes $%.2f fair at %.2f%%: $%.2f' % (PX, 100 * R, mid))
