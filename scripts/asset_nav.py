# An asset-by-region valuation, built on Chevron's own discounted cash flows for its proved reserves
# (10-K Table VI, the SEC "standardized measure"), so it can be set against the cash regression.
# Steps for each region:
#   1. move future cash inflows from the SEC price (the 2025 average, about $69 Brent; I use EIA's 2025 average)
#      to the CME strip, averaged over the next ten years with 2030's price held flat after 2030;
#   2. keep Chevron's own production and development costs; re-apply the region's own income-tax rate;
#   3. re-discount from 10% to my 7%, using the average timing implied by Chevron's own 10% discount.
# Proved reserves only: no probable resources, no exploration, no growth beyond what's booked. Then add
# downstream (mid-cycle earnings capitalised), corporate costs, the Tengiz loan, and take off net debt.
import os, sys, io, contextlib, numpy as np, pandas as pd
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m = bu.m; R = 0.07; PX = 213.60
t = pd.read_csv(os.path.join(D, 'chevron_10k_table6_by_region_2025.csv'))
sec = 69.14                                                      # EIA Brent 2025 average, proxy for the SEC price
path = [m.STRIP[y] for y in m.YEARS] + [m.STRIP[2030]] * 6     # 2027-2036
scale = np.mean(path) / sec
print('Strip, 2027-2036 average $%.2f vs SEC price ~$%.2f: inflows x %.3f' % (np.mean(path), sec, scale))
rows = []
for r in t.itertuples():
    pre = r.future_cash_inflows + r.future_production_costs + r.future_development_costs
    tax = -r.future_income_taxes / pre if pre > 0 else 0
    pre2 = r.future_cash_inflows * scale + r.future_production_costs + r.future_development_costs
    und2 = pre2 * (1 - tax)
    ratio = r.standardized_measure / r.undiscounted_net
    tm = brentq(lambda x: 1.1 ** -x - ratio, 0.01, 60)            # average timing in years
    v = und2 * 1.07 ** -tm
    rows.append((r.region, r.standardized_measure, tm, tax, v))
    print('  %-17s SEC measure $%6.0fm | timing %.1f yrs | tax %.0f%% | at strip and 7%%: $%6.0fm ($%.2f a share)' % (r.region, r.standardized_measure, tm, 100 * tax, v, v / m.SH))
up = sum(x[4] for x in rows)
# Downstream: earnings before timing at a mid-cycle crack (2025's $25.65 NY Harbor 2-1-1), capitalised at 7%,
# assuming capex roughly equals depreciation in this segment.
c = 25.65; dn = 4 * (bu.cd[0] + bu.cd[1] * c + bu.cd[2] * (c + bu.GC_OVER_NY))
dn_v = dn / R
corp = 4 * bu.other / R
net_debt, loan = 20.7, 1.5   # 30 Sep 2026 net debt (10-Q); Tengiz loan left after 2026
nav = up / 1000 + dn_v + corp - net_debt + loan
print('\nUpstream, proved reserves only: $%.1fbn ($%.2f a share)' % (up / 1000, up / m.SH))
print('Downstream: $%.1fbn a year at a $%.2f crack, capitalised at 7%%: $%.1fbn ($%.2f a share)' % (dn, c, dn_v, dn_v / m.SH * 1000))
print('Corporate and other: $%.1fbn a year: $%.1fbn ($%.2f a share)' % (4 * bu.other, corp, corp / m.SH * 1000))
print('Net debt -$%.1fbn, Tengiz loan +$%.1fbn' % (net_debt, loan))
print('Proved-only NAV: $%.1fbn, $%.2f a share' % (nav, nav / m.SH * 1000))
print('At $%.2f the market value is $%.0fbn, so the price carries $%.0fbn ($%.2f a share) for everything not yet booked as proved: probable resources, exploration, Guyana growth beyond bookings, Venezuela.'
      % (PX, PX * m.SH / 1000, PX * m.SH / 1000 - nav, PX - nav / m.SH * 1000))
m.fcf = lambda y, b, c, uplift=0.0: bu.year(y, b, c) + uplift
fv = m.dcf(m.STRIP, m.CRACK, r=R)
print('Cross-check: my cash-model fair value at 7%% is $%.2f a share (bottom_up_model.py). The gap to the proved-only NAV, $%.2f, is the value of Chevron replacing its reserves at the capex in my rule.' % (fv, fv - nav / m.SH * 1000))
