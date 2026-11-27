# Chevron's upstream built from barrels, as a check on the top-down fit.
# Volumes and realised prices by region come from each 10-Q's "Selected Operating Data"
# (Q1-Q3 of 2023-2026; Q4s are only in the 10-K as full-year numbers, so I leave them out).
#   revenue = days x (US liquids x US liquids price + US gas x US gas price + same international)
#   1) how much of each $1 of Brent reaches Chevron's realised liquids price, US and international
#   2) how much of each $1 of upstream revenue reaches upstream earnings (after royalties, tax, costs)
#   3) the sensitivity those two imply per $1 of Brent per year, against the top-down numbers
#   4) upstream earnings at the strip, built bottom-up with 2.5% volume growth
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
s = pd.read_csv(os.path.join(D, 'chevron_quarterly_segments.csv'))[['q', 'up', 'brent']].rename(columns={'q': 'quarter'})
d = v.merge(s, on='quarter')
days = {1: 90, 2: 91, 3: 92}
d['days'] = [days[int(x[-1])] + (1 if x[:4] == '2024' and x[-1] == '1' else 0) for x in d.quarter]
d['rev'] = d.days * (d.us_liq_kbd * d.us_liq_real + d.us_gas_mmcfd * d.us_gas_real
                     + d.intl_liq_kbd * d.intl_liq_real + d.intl_gas_mmcfd * d.intl_gas_real) / 1e6   # $bn
d['up_bn'] = d.up / 1000
d['hess'] = (d.quarter >= '2025Q3').astype(int)
bu, au = np.polyfit(d.brent, d.us_liq_real, 1)
bi, ai = np.polyfit(d.brent, d.intl_liq_real, 1)
print('realised liquids per $1 of Brent: US $%.2f, international $%.2f (US liquids include a lot of NGLs)' % (bu, bi))
X = np.column_stack([np.ones(len(d)), d.rev, d.hess])
co, *_ = np.linalg.lstsq(X, d.up_bn, rcond=None)
res = d.up_bn - X @ co; r2 = 1 - (res ** 2).sum() / ((d.up_bn - d.up_bn.mean()) ** 2).sum()
print('upstream earnings = %.2f + %.3f x revenue + %.2f post-Hess ($bn a quarter), r2 %.2f, %d quarters' % (co[0], co[1], co[2], r2, len(d)))
last = d[d.quarter.isin(['2026Q1', '2026Q2', '2026Q3'])]
us_l, in_l = last.us_liq_kbd.mean(), last.intl_liq_kbd.mean()
sens = 365 * (us_l * bu + in_l * bi) / 1e6 * co[1]
print('2026 liquids volumes: US %.0f kb/d, international %.0f kb/d' % (us_l, in_l))
print('bottom-up: each $1 of Brent moves upstream earnings about $%.0fm a year' % (1000 * sens))
print('top-down earnings fit: about $460m a year (Brent term; the crack term picks up part of it); Chevron 10-Q: about $600m (earnings and cash flow)')
# 4) upstream earnings at the strip, bottom-up, with gas prices held at the 2026 average
gas_us, gas_in = last.us_gas_real.mean(), last.intl_gas_real.mean()
gus, gin = last.us_gas_mmcfd.mean(), last.intl_gas_mmcfd.mean()
STRIP = {2027: 83.58, 2028: 73.89, 2029: 71.06, 2030: 69.50}
for y, b in STRIP.items():
    g = 1.025 ** (y - 2026)
    rev = 365 * g * (us_l * (au + bu * b) + gus * gas_us + in_l * (ai + bi * b) + gin * gas_in) / 1e6
    e = 4 * co[0] + co[1] * rev + 4 * co[2]
    print('%d at Brent $%.2f: upstream revenue $%.1fbn, upstream earnings $%.1fbn' % (y, b, rev, e))
print('2026 Q1-Q3 actual upstream earnings: $%.1fbn (annualised $%.1fbn) at Brent $%.2f' % (last.up_bn.sum(), last.up_bn.sum() * 4 / 3, last.brent.mean()))
