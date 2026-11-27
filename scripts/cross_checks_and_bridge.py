# Cross-checks on the DCF, the bridge to Street consensus, the sensitivity grid, the risk
# register sizes and the catalyst thresholds. Base discount rate 7.0% (Chevron's own 2016-2025
# median implied cost of equity).
import os, sys, io, contextlib, csv
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
    import rating_and_target as rt
    from venezuela_value import value as vz
PX, SH, DIV, R = 210.95, 1965.42, 7.12, 0.07
fv = m.dcf(m.STRIP, m.CRACK, r=R)
base = rt.target(R)
print('BASE: fair value $%.2f, 12-month target $%.2f' % (fv, base))

# 1) Standardized measure: market cap over the audited value of proved reserves, each December
sm = pd.read_csv(os.path.join(D, 'chevron_standardized_measure.csv')).set_index('year').standardized_measure_musd / 1000
a = pd.read_csv(os.path.join(D, 'sec_xbrl_annual_cash_flows.csv')); a = a[a.ticker == 'CVX'].set_index('year')
px = pd.read_csv(os.path.join(D, 'sa_month_end_total_return_us_majors.csv'))
dec = px[(px.ticker == 'CVX') & px.month.str.endswith('-12')].dropna(subset=['close']).assign(year=lambda x: x.month.str[:4].astype(int)).set_index('year').close
rat = {y: a.loc[y, 'cover_shares'] * dec[y] / 1e9 / sm[y] for y in sm.index if y in dec.index and pd.notna(a.loc[y, 'cover_shares'])}
for y, v in rat.items(): print('  %d: market cap / standardized measure %.2fx' % (y, v))
now_r = SH * PX / 1000 / sm[2025]
med = float(np.median(list(rat.values())))
print('now: %.2fx (on the 2025 measure); 2014-2025 median %.2fx, range %.2fx to %.2fx' % (now_r, med, min(rat.values()), max(rat.values())))
v_sm = med * sm[2025] / SH * 1000
print('value at the median multiple of the 2025 measure: $%.2f a share' % v_sm)

# 2) Mid-cycle free cash yield ($70 Brent, $30 crack) against Exxon and ConocoPhillips at the same oil
cf = {(r['ticker'], r['period']): r for r in csv.DictReader(open(os.path.join(D, 'peer_nine_month_cash_flows.csv')))}
ppx = {r['ticker']: r for r in csv.DictReader(open(os.path.join(D, 'peer_price_points.csv')))}
brent = {int(r['year']): float(r['brent']) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_annual.csv')))}
ann = {}
for r in csv.DictReader(open(os.path.join(D, 'annual_cffo_majors.csv'))): ann.setdefault(r['ticker'], {})[int(r['year'])] = float(r['cffo_musd']) / 1000
dd = [(r['observation_date'], float(r['DCOILBRENTEU'])) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_daily.csv'))) if r['DCOILBRENTEU']]
B26 = np.mean([v for d, v in dd if '2026-01-01' <= d <= '2026-09-30'])
ys = {}
for tk in ['XOM', 'COP']:
    r26 = cf[(tk, '9M2026')]
    mcap = float(ppx[tk]['close_2026_11_25']) * float(r26['weighted_shares_m']) / 1000
    b = np.polyfit([brent[y] for y in range(2015, 2026)], [ann[tk][y] for y in range(2015, 2026)], 1)[0]
    f70 = float(r26['cffo_ex_wc_musd']) / 1000 * 4 / 3 + b * (70 - B26) - float(r26['capex_musd']) / 1000 * 4 / 3
    ys[tk] = f70 / mcap
cvx70 = m.fcf(2027, 70, 30)
peer_y = np.mean(list(ys.values()))
v_mid = cvx70 / peer_y / SH * 1000
print('peer average yield %.2f%%' % (100 * peer_y))
print('mid-cycle free cash yield at $70: Exxon %.1f%%, ConocoPhillips %.1f%%, Chevron %.1f%% (my model, $%.1fbn); Chevron at the peers\' average yield: $%.2f a share'
      % (100 * ys['XOM'], 100 * ys['COP'], 100 * cvx70 / (SH * PX / 1000), cvx70, v_mid))
print('three methods: DCF fair value $%.2f, reserves multiple $%.2f, mid-cycle peer yield $%.2f; average $%.2f' % (fv, v_sm, v_mid, (fv + v_sm + v_mid) / 3))

# 3) Bridge to the Street: average target $241.63; 2027/2028 consensus EPS $16.50/$13.13 needs Brent
#    a Brent deck I solve from my earnings fit at my cracks (earnings_model.py). Put that deck into
#    my target, then solve the discount rate that covers the rest.
ST = 241.625
_ec = pd.read_csv(os.path.join(HERE, '..', 'results', 'earnings_coefs.csv'), index_col=0).iloc[:, 0]
def brent_for_eps(eps, crack, sh):
    return (eps * sh / 4 - _ec['const'] - _ec['crack'] * crack - _ec['hess']) / _ec['brent']
b27, b28 = brent_for_eps(16.50, m.CRACK[2027], SH * 0.973), brent_for_eps(13.13, m.CRACK[2028], SH * 0.973 ** 2)
print('Brent the Street\'s EPS needs at my cracks: 2027 $%.2f, 2028 $%.2f' % (b27, b28))
shift27, shift28 = b27 - m.STRIP[2027], b28 - m.STRIP[2028]
def target_deck(r, s27, s28):
    def one(bx):
        pb = {2027: m.STRIP[2027] + s27}
        for y in (2028, 2029, 2030): pb[y] = max(m.STRIP[y] + s28 + bx - 72.12, 1.0)
        aa = m.dcf(pb, m.CRACK, r=r, start=2028); cc = m.fcf(2028, pb[2028], m.CRACK[2028]) / 0.059 / SH * 1000
        return max((aa + cc) / 2, 0.0)
    return sum(p * one(bx) for bx, p in zip(rt.cdf.brent.values, rt.probs))
t_oil = target_deck(R, shift27, shift28)
lo, hi = 0.05, 0.15
for _ in range(50):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if target_deck(mid, shift27, shift28) > ST else (lo, mid)
print('BRIDGE: my target $%.2f; with the oil the Street\'s 2027-28 EPS needs (2027 +$%.2f, 2028 on +$%.2f) $%.2f (+$%.2f), which is $%.2f above the Street\'s $%.2f; that oil at a %.2f%% discount rate gives the Street\'s target'
      % (base, shift27, shift28, t_oil, t_oil - base, t_oil - ST, 241.63, 100 * mid))
lo, hi = 0.0, 20.0
for _ in range(50):
    mid2 = (lo + hi) / 2
    lo, hi = (mid2, hi) if target_deck(R, mid2, mid2) < ST else (lo, mid2)
print('or, at my 7.00%%, the Street\'s target needs the whole curve $%.2f higher' % mid2)

# 4) Sensitivity grid: 12-month target by whole-curve shift and discount rate; capex and crack
rows = []
for sh in (-15, -10, -5, 0, 5, 10, 15):
    row = {'curve_shift': sh}
    for r in (m.R_IMP, 0.07, (4.85 + 0.642 * 4.41) / 100):
        row['r_%.2f' % (100 * r)] = round(target_deck(r, sh, sh), 2)
    rows.append(row)
g = pd.DataFrame(rows); g.to_csv(os.path.join(HERE, '..', 'results', 'target_sensitivity_grid.csv'), index=False)
print(g.to_string(index=False))
per_capex = (1 / (R - 0.01) / SH * 1000 + 1 / 0.059 / SH * 1000) / 2
crack_up = {y: m.CRACK[y] + 5 for y in m.YEARS}
d_crack = (m.dcf(m.STRIP, crack_up, r=R) - fv)
print('each $1bn a year of capex moves the target about $%.2f; +$5 on the crack path moves fair value $%.2f' % (per_capex, d_crack))

# 5) Risk register sizes at 7.0%
r2 = R - 0.01
for cfx in (1.5, 2.0):
    print('TCO cash $%.1fbn a year lost after 2033: $%.2f a share' % (cfx, cfx / r2 / (1 + R) ** 7 / SH * 1000))
print('Karachaganak award $2-4bn at Chevron\'s 18%%: $%.2f to $%.2f a share' % (2 * 0.18 / SH * 1000, 4 * 0.18 / SH * 1000))
print('Venezuela, all of it if the licence went (inside 2026 cash today): about $%.2f a share; growth not in my value: $%.2f'
      % (vz(R, end_kbd=280) / SH * 1000, (vz(R) - vz(R, end_kbd=280)) / SH * 1000))
crack_25 = {y: 25.65 for y in m.YEARS}
print('refining margins back to the 2025 average crack ($25.65) from 2027: fair value %+.2f a share' % (m.dcf(m.STRIP, crack_25, r=R) - fv))

# 6) Catalyst thresholds: what moves the rating at the 7.0% base (SELL below 2%, BUY above 12%)
hold_t = PX * 1.02 - DIV; buy_t = PX * 1.12 - DIV
per_curve = target_deck(R, 1, 1) - base
if base < hold_t:
    print('HOLD needs the target up $%.2f: curve +$%.2f, or capex $%.2fbn a year lower' % (hold_t - base, (hold_t - base) / per_curve, (hold_t - base) / per_capex))
else:
    print('SELL if the target falls $%.2f: curve -$%.2f, or capex $%.2fbn a year higher' % (base - hold_t, (base - hold_t) / per_curve, (base - hold_t) / per_capex))
print('BUY needs the target up $%.2f: curve +$%.2f, or capex $%.2fbn a year lower' % (buy_t - base, (buy_t - base) / per_curve, (buy_t - base) / per_capex))
print('price levels: SELL above $%.2f, BUY below $%.2f' % ((base + DIV) / 1.02, (base + DIV) / 1.12))
