# The valuation, laid open. 12-month target = value at end-2027 = half (a) + half (b):
#   (a) DCF of free cash 2028-2030 at the CME strip, plus a terminal value growing 1% a year after 2030, at 7.0%
#   (b) 2028 free cash capitalised at 5.9%, the free-cash yield Chevron traded on in 2025
# Both legs here are at the strip; the published target weights every December 2028 Brent outcome by the options
# odds, which is why it differs from this single-path figure.
import os, sys, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m = bu.m; R, G = 0.07, m.G
f = {y: bu.year(y, m.STRIP[y], m.CRACK[y]) for y in m.YEARS}
ys = [2028, 2029, 2030]
pv = sum(f[y] / (1 + R) ** (i + 1) for i, y in enumerate(ys))
tv = f[2030] * (1 + G) / (R - G); pv_tv = tv / (1 + R) ** len(ys)
dcf_ps = (pv + pv_tv) / m.SH * 1000; yld_ps = f[2028] / 0.059 / m.SH * 1000
print('Free cash at the strip ($bn): ' + ', '.join('%d %.1f (Brent $%.2f, capex $%.1fbn)' % (y, f[y], m.STRIP[y], m.capex(m.STRIP[y])) for y in m.YEARS))
print('(a) DCF at end-2027: PV of 2028-2030 $%.1fbn + PV of terminal value $%.1fbn (terminal = 2030 FCF x 1.01 / (7.0%% - 1%%) = $%.1fbn) = $%.1fbn, $%.2f a share; terminal is %.0f%% of it'
      % (pv, pv_tv, tv, pv + pv_tv, dcf_ps, 100 * pv_tv / (pv + pv_tv)))
print('(b) 2028 FCF $%.1fbn / 5.9%% = $%.1fbn, $%.2f a share' % (f[2028], f[2028] / 0.059, yld_ps))
print('Single-path target at the strip: $%.2f (shares %.0fm)' % ((dcf_ps + yld_ps) / 2, m.SH))
# where 5.9% comes from: Chevron's 2025 free cash flow over its 2025 average market value
cf = pd.read_csv(os.path.join(D, 'sec_xbrl_annual_cash_flows.csv')); c = cf[(cf.ticker == 'CVX') & (cf.year == 2025)].iloc[0]
px = pd.read_csv(os.path.join(D, 'sa_month_end_closes_cvx_spy.csv')); px = px[px.date.str.startswith('2025')]
sh = float(pd.read_csv(os.path.join(D, 'cvx_2025_diluted_shares.csv')).value.iloc[0])
fcf25 = (c.cffo_musd - c.capex_musd) / 1000; mv = px.cvx.mean() * sh / 1e9
print('Check on 5.9%%: 2025 cash from operations $%.1fbn - capex $%.1fbn = $%.1fbn; average 2025 month-end close $%.2f (%d months) x %.0fm weighted diluted shares = $%.0fbn; yield %.1f%%'
      % (c.cffo_musd / 1000, c.capex_musd / 1000, fcf25, px.cvx.mean(), len(px), sh / 1e6, mv, 100 * fcf25 / mv))
