# Chevron: long-term fair value, a 12-month target, scenarios, a simple sum of the parts,
# and the reconciliation with Chevron's own plan numbers.
#
# Cash engine: operating cash before working capital fitted on EIA spot Brent, the NY Harbor 2-1-1 crack
# and a post-Hess dummy (2023Q1-2026Q3), the same fit I used in the first version of this work.
# Three changes from my first version, after a review:
#   capex now moves with oil: $18bn at Brent $70 or below, $21bn at $90 or above, straight line
#     between (Chevron's own 2026-2030 range is $18-21bn)
#   production grows 2.5% a year to 2030 (Chevron guides 2-3%), applied to the upstream part of the
#     cash (everything except the crack term), then flat
#   house cost of equity 7.69%: 10-year 4.85% + adjusted beta 0.642 x 4.41%
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from venezuela_value import value as vz
from brent_futures_quarterly import quarter as fut_q
OUT = os.path.join(HERE, '..', 'results')
d = pd.read_csv(os.path.join(HERE, '..', 'data', 'chevron_quarterly_segments.csv')).dropna(subset=['cffo_xwc'])
d['hess'] = (d.q >= '2025Q3').astype(int)
# Brent regressor: EIA spot (Dated). Chevron's realisations track spot less a steady discount, so
# spot is the base; set BRENT_SERIES=futures to rerun on the ICE front month (spot_or_futures_fit.py).
d['fut'] = [fut_q(x) for x in d.q]
BRENT_SERIES = os.environ.get('BRENT_SERIES', 'spot')
X = np.column_stack([np.ones(len(d)), d.fut if BRENT_SERIES == 'futures' else d.brent, d.ny211, d.hess])
co, *_ = np.linalg.lstsq(X, d.cffo_xwc, rcond=None)

SH, PX, DIV = 1965.42, 210.95, 7.12
RF, ERP, BETA_ADJ, G = 4.85, 4.41, 0.642, 0.01
R = (RF + BETA_ADJ * ERP) / 100
YEARS = [2027, 2028, 2029, 2030]
STRIP = {2027: 83.58, 2028: 73.89, 2029: 71.06, 2030: 69.50}
CRACK = {2027: 44.75, 2028: 35.25, 2029: 32.0, 2030: 30.0}
DOWN_CAPEX = 1.0   # Chevron's 2026 budget: about $1bn downstream, about $17bn upstream

def capex(b):
    # $18bn at $70 Brent rising to $21bn at $90. Below $70 it falls to $14bn at $50 and holds: Chevron spent
    # $13.4-14.1bn in 2017-2019 (Brent $54-71) and $8.9bn in 2020 ($42), SEC XBRL. (Before 28 Nov 2026 the rule
    # was flat at $18bn below $70, which made low-oil cases too harsh.)
    if b >= 70.0:
        return 18.0 + 3.0 * min((b - 70.0) / 20.0, 1.0)
    return 18.0 - 4.0 * min((70.0 - b) / 20.0, 1.0)

def vol(y):
    return 1.025 ** (min(y, 2030) - 2026)

def parts(y, b, c, uplift=0.0):
    up = 4 * (co[0] + co[1] * b + co[3]) * vol(y) - (capex(b) - DOWN_CAPEX) + uplift
    dn = 4 * co[2] * c - DOWN_CAPEX
    return up, dn

def fcf(y, b, c, uplift=0.0):
    return sum(parts(y, b, c, uplift))

def dcf(path_b, path_c, r=R, g=G, uplift=None, start=2027):
    uplift = uplift or {}
    ys = [y for y in YEARS if y >= start]
    pv = sum(fcf(y, path_b[y], path_c[y], uplift.get(y, 0)) / (1 + r) ** (i + 1) for i, y in enumerate(ys))
    last = fcf(2030, path_b[2030], path_c[2030], uplift.get(2030, 0))
    tv = last * (1 + g) / (r - g) / (1 + r) ** len(ys)
    return (pv + tv) / SH * 1000

flat = lambda b: {y: b for y in YEARS}

print('Cash fit per quarter: const %.2f, Brent %.3f, crack %.3f, Hess %.2f ($bn)' % tuple(co))
print('house cost of equity %.2f%%, growth after 2030 %.0f%%' % (100 * R, 100 * G))
print('\nfree cash flow at the strip ($bn): ' + ', '.join('%d %.1f (capex %.1f)' % (y, fcf(y, STRIP[y], CRACK[y]), capex(STRIP[y])) for y in YEARS))

# 1. Long-term fair value, and the grid
fv = dcf(STRIP, CRACK)
print('\nFAIR VALUE at the strip, house rate: $%.2f' % fv)
rates = [0.0690, R, (RF + BETA_ADJ * 5.81) / 100, 0.0926]
grid = []
for b in [None, 60, 65, 70, 75, 80, 85, 90, 95]:
    row = {'brent': 'strip' if b is None else b}
    for r in rates:
        row['coe_%.2f' % (100 * r)] = round(dcf(STRIP if b is None else flat(b), CRACK, r=r), 2)
    grid.append(row)
grid = pd.DataFrame(grid)
grid.to_csv(os.path.join(OUT, 'fair_value_grid.csv'), index=False)
print(grid.to_string(index=False))
for r in rates:
    lo, hi = 40.0, 140.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if dcf(flat(m), CRACK, r=r) < PX else (lo, m)
    print('flat Brent that makes fair value = $%.2f at %.2f%%: $%.2f' % (PX, 100 * r, m))
br = pd.read_csv(os.path.join(HERE, '..', 'data', 'eia_brent_daily.csv'), names=['d', 'v'], skiprows=1, na_values='.', parse_dates=['d'])
print('EIA Brent averaged $%.2f over 2023-2025' % br[(br.d >= '2023-01-01') & (br.d <= '2025-12-31')].v.mean())

# 2. Simple sum of the parts at the strip, house rate
def piece_value(which):
    pv = 0
    for i, y in enumerate(YEARS):
        pv += parts(y, STRIP[y], CRACK[y])[which] / (1 + R) ** (i + 1)
    last = parts(2030, STRIP[2030], CRACK[2030])[which]
    pv += last * (1 + G) / (R - G) / (1 + R) ** 4
    return pv / SH * 1000
up_v, dn_v = piece_value(0), piece_value(1)
print('\nSUM OF THE PARTS (strip, %.2f%%): upstream and corporate $%.2f, downstream and chemicals $%.2f, total $%.2f' % (100 * R, up_v, dn_v, up_v + dn_v))
c9 = d[d.q.isin(['2026Q1', '2026Q2', '2026Q3'])]
print('  check on the split: crack term gave $%.2fbn of cash in 9M 2026; reported downstream earnings were $%.2fbn plus about $1.0bn of downstream DD&A'
      % (co[2] * c9.ny211.sum(), c9.dn.sum() / 1000))
TCO_ANNUAL = 2.309 / 3 * 4
vg = (vz(R) - vz(R, end_kbd=280)) / SH * 1000
print('  memo, inside upstream: Chevron\'s half of TCO earned $%.2fbn annualised in 2026. Venezuela growth beyond today\'s volumes, NOT in the value: $%.2f a share at %.2f%%' % (TCO_ANNUAL, vg, 100 * R))

# 3. Chevron's own numbers against mine
print('\nRECONCILIATION WITH CHEVRON')
div_bn = DIV * SH / 1000
for y, c in [(2027, 35.25), (2030, 30.0), (2030, 26.0)]:
    lo, hi = 20.0, 120.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if fcf(y, m, c) < div_bn else (lo, m)
    print('  my Brent to cover capex plus the $%.1fbn dividend, %d volumes, crack $%.2f: $%.2f (Chevron says under $50 through 2030)' % (div_bn, y, c, m))
x26 = c9.cffo_xwc.sum() * 4 / 3
b26, k26 = c9.brent.mean(), c9.ny211.mean()
for c in (k26, 35.25):
    m = b26 - (x26 - 4 * co[2] * (k26 - c) - 18.0 - div_bn) / 0.6
    print('  using Chevron\'s own $0.6bn per $1 on the 2026 run-rate ($%.1fbn at Brent $%.2f), crack $%.2f, capex $18bn: $%.2f' % (x26, b26, c, m))
f70 = {y: fcf(y, 70, 30) for y in [2026] + YEARS}
print('  my free cash at flat $70, crack $30: ' + ', '.join('%d $%.1fbn' % (y, v) for y, v in f70.items())
      + '; growth 2026-2030 %.1f%% a year (Chevron: over 10%%)' % (100 * ((f70[2030] / f70[2026]) ** 0.25 - 1)))
plan_2030 = f70[2026] * 1.10 ** 4
gap = plan_2030 - f70[2030]
uplift = {y: gap * (i + 1) / 4 for i, y in enumerate(YEARS)}
plan_v = dcf(STRIP, CRACK, uplift=uplift)
print('  if Chevron delivers 10%% a year at $70, 2030 free cash is $%.1fbn, $%.1fbn above mine; adding that ramp at the strip: fair value $%.2f' % (plan_2030, gap, plan_v))
print('  the plan adds $%.2f a share to fair value at the strip' % (plan_v - fv))

# 4. Scenarios, probabilities and a 12-month target
# Target method: one year forward, the average of (a) the DCF from 2028 onwards at the house rate
# and (b) 2028 free cash at the 5.9% yield the stock traded on in 2025. Expected return adds the $7.12 dividend.
def target(path_b, path_c, upl=None):
    upl = upl or {}
    a = dcf(path_b, path_c, uplift=upl, start=2028)
    b = fcf(2028, path_b[2028], path_c[2028], upl.get(2028, 0)) / 0.059 / SH * 1000
    return (a + b) / 2, a, b
scen = [
    ('Bear: Brent flat $60, crack $28', 0.20, flat(60), {y: 28.0 for y in YEARS}, None),
    ('Base: the strip', 0.40, STRIP, CRACK, None),
    ('Plan: strip plus Chevron delivering its >10% growth', 0.20, STRIP, CRACK, uplift),
    ('Bull: Brent flat $85, crack $40', 0.20, flat(85), {y: 40.0 for y in YEARS}, None),
]
rows = []
for name, p, pb, pc, up in scen:
    t, a, b = target(pb, pc, up)
    v = dcf(pb, pc, uplift=up)
    rows.append(dict(scenario=name, probability=p, brent_2028=pb[2028], fair_value=round(v, 2), dcf_one_year_out=round(a, 2),
                     yield_2028=round(b, 2), target_12m=round(t, 2), return_with_dividend_pct=round(100 * ((t + DIV) / PX - 1), 1)))
sc = pd.DataFrame(rows)
sc.to_csv(os.path.join(OUT, 'scenarios.csv'), index=False)
print('\nSCENARIOS')
print(sc.to_string(index=False))
tw = (sc.probability * sc.target_12m).sum(); fw = (sc.probability * sc.fair_value).sum()
bw = (sc.probability * sc.brent_2028).sum()
er = (tw + DIV) / PX - 1
print('probability-weighted 12-month target $%.2f, return with dividend %.1f%%; weighted fair value $%.2f' % (tw, 100 * er, fw))
print('my weighted 2028 Brent $%.2f vs the strip $%.2f' % (bw, STRIP[2028]))
base_t = sc.target_12m[1]
print('base-case 12-month target $%.2f, return %.1f%%' % (base_t, 100 * ((base_t + DIV) / PX - 1)))
lo, hi = R - 0.05, R + 0.05
print('rating bands at %.2f%% +/- 5: SELL below %.2f%% expected return, BUY above %.2f%%' % (100 * R, 100 * lo, 100 * hi))
print('price levels on the weighted target: SELL above $%.2f, BUY below $%.2f' % ((tw + DIV) / (1 + lo), (tw + DIV) / (1 + hi)))
print('$1 on the whole Brent curve moves the weighted target about $%.2f; $1bn of annual capex about $%.2f'
      % ((target({y: STRIP[y] + 1 for y in YEARS}, CRACK)[0] - target(STRIP, CRACK)[0]),
         (1 / (R - G) / SH * 1000 + 1 / 0.059 / SH * 1000) / 2))

# What it takes to get to HOLD (expected return at the bottom of the band)
need = PX * (1 + lo) - DIV - tw
per_curve = target({y: STRIP[y] + 1 for y in YEARS}, CRACK)[0] - target(STRIP, CRACK)[0]
per_capex = (1 / (R - G) / SH * 1000 + 1 / 0.059 / SH * 1000) / 2
print('HOLD needs the weighted target up $%.2f: whole curve +$%.2f, or capex $%.2fbn a year below my rule' % (need, need / per_curve, need / per_capex))
shift = 0.10 * (sc.target_12m[3] - sc.target_12m[0])
print('moving 10 points of probability from bear to bull adds $%.2f: target $%.2f, return %.1f%%' % (shift, tw + shift, 100 * ((tw + shift + DIV) / PX - 1)))

# 5. Replace my scenario weights with the options market's.
# Read the risk-neutral distribution of December 2028 Brent (options_implied_brent.py) and
# move the whole 2028-2030 strip up or down by (that price - the Dec 2028 future, $72.12).
# Crack path held at the strip. Then take the probability-weighted 12-month target.
cdf = pd.read_csv(os.path.join(OUT, 'options_implied_cdf_dec2028.csv'))
DEC28 = 72.12
probs = np.diff(np.concatenate([[0.0], cdf.cdf.values]))
probs[-1] += 1 - probs.sum()                      # tail above the grid goes on the top bucket
def target_shift(b, upl=None):
    pb = {y: (STRIP[y] if y == 2027 else max(STRIP[y] + b - DEC28, 1.0)) for y in YEARS}
    return max(target(pb, CRACK, upl)[0], 0.0)
mkt = sum(p * target_shift(b) for b, p in zip(cdf.brent.values, probs))
mkt_plan = sum(p * target_shift(b, uplift) for b, p in zip(cdf.brent.values, probs))
print('\nOPTIONS-WEIGHTED 12-MONTH TARGET')
print('market odds on Dec 2028 Brent, my model, no plan: $%.2f, return with dividend %.1f%%' % (mkt, 100 * ((mkt + DIV) / PX - 1)))
print('same, with Chevron hitting its plan in every state: $%.2f, return %.1f%%' % (mkt_plan, 100 * ((mkt_plan + DIV) / PX - 1)))
for wp in (0.25, 0.5):
    t = (1 - wp) * mkt + wp * mkt_plan
    print('  plan credited at %.0f%%: $%.2f, return %.1f%%' % (100 * wp, t, 100 * ((t + DIV) / PX - 1)))
lo_b, hi_b = R - 0.05, R + 0.05
print('rating levels on the options-weighted target: SELL above $%.2f, BUY below $%.2f' % ((mkt + DIV) / (1 + lo_b), (mkt + DIV) / (1 + hi_b)))
need = PX * (1 + lo_b) - DIV - mkt
print('HOLD needs the options-weighted target up $%.2f: whole curve +$%.2f, or capex $%.2fbn a year below my rule' % (need, need / per_curve, need / per_capex))
print('share of Chevron\'s plan you have to believe for HOLD: %.0f%%' % (100 * need / (mkt_plan - mkt)))
# what the price needs at Chevron's long-run beta (0.94 on 2011-2026 total-return months, beta_regime.py)
r_lr = (RF + 0.94 * ERP) / 100
lo, hi = 40.0, 140.0
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if dcf(flat(m), CRACK, r=r_lr) < PX else (lo, m)
print('at the long-run beta of 0.94 (cost of equity %.2f%%) the price needs flat Brent of $%.2f' % (100 * r_lr, m))

# Discount rate today's price implies at the curve (used as the first of the three rating rates)
_lo, _hi = 0.04, 0.12
for _ in range(80):
    _mid = (_lo + _hi) / 2
    _lo, _hi = (_mid, _hi) if dcf(STRIP, CRACK, r=_mid) > PX else (_lo, _mid)
R_IMP = round(_mid, 4)
print('\ncost of equity that makes $%.2f fair at the curve: %.2f%%' % (PX, 100 * R_IMP))
