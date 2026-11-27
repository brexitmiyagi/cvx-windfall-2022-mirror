# Checking the inferred numbers against published primary figures.
# 1) Tengiz: Kazakhstan's energy ministry gives Tengiz crude output in tonnes (FY2025 39 Mt, H1 2026 16.6 Mt,
#    Jan-Sep 2026 26.7 Mt). Q3 = Jan-Sep less H1. Convert to Chevron's 50% in kbd and calibrate to 2025, where
#    Chevron's 10-K gives affiliates' crude at 398 kbd; the calibration cancels the barrels-per-tonne factor.
# 2) Guyana: the Bank of Guyana's Natural Resource Fund received $466.71m of profit oil in Q1 2026 from seven
#    cargoes of about 1 million barrels. Receipts lag liftings by roughly a month, so compare with Dated Dec-Feb.
import os, subprocess, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
x = pd.read_csv(os.path.join(D, 'kazakh_tengiz_output_and_guyana_nrf.csv'))
g = lambda i, p: float(x[(x['item'] == i) & (x.period == p)].value.iloc[0])
BPT = 7.9   # barrels per tonne, Tengiz light crude (assumption; cancels in the calibration)
kbd = lambda mt, days: mt * 1e6 * BPT / days / 1000 * 0.5
cal = 398 / kbd(g('tengiz_crude_output', 'FY2025'), 365)
h1 = kbd(g('tengiz_crude_output', 'H1 2026'), 181) * cal
q3mt = g('tengiz_crude_output', 'Jan-Sep 2026') - g('tengiz_crude_output', 'H1 2026')
q3 = kbd(q3mt, 92) * cal
print('Tengiz, Chevron share, calibrated to the 2025 10-K (factor %.3f):' % cal)
print('  H1 2026 from ministry %.0f kbd vs my backed-out figure %.0f kbd (Q1 251, Q2 428, day-weighted)' % (h1, (251 * 90 + 428 * 91) / 181))
print('  Q3 2026 from ministry (%.1f Mt) %.0f kbd vs my backed-out figure 402 kbd' % (q3mt, q3))
# Re-run the Q3 ex-Tengiz discount with the ministry-based volume
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean(); dated = spot[['2026-07', '2026-08', '2026-09']].mean()
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv')).set_index('quarter')
V, P = v.loc['2026Q3', 'intl_liq_kbd'], v.loc['2026Q3', 'intl_liq_real']
for disc in (-12.26, -10.0, -15.0):
    pt = dated + disc; rest = (V * P - q3 * pt) / (V - q3)
    print('  Q3 2026 without Tengiz (ministry volume, Tengiz at Dated %+.2f): %+.2f vs Dated' % (disc, rest - dated))
# Guyana
m = pd.read_csv(os.path.join(D, 'eia_brent_monthly.csv')).set_index('month').brent_avg
per = g('guyana_profit_oil_inflows', 'Q1 2026') / g('guyana_profit_oil_lifts', 'Q1 2026')
print('\nGuyana Q1 2026: $%.2fm per ~1m-barrel cargo, about $%.2f a barrel; Dated Dec 2025-Feb 2026 averaged $%.2f, Jan-Mar 2026 $%.2f'
      % (per, per, m[['2025-12', '2026-01', '2026-02']].mean(), m[['2026-01', '2026-02', '2026-03']].mean()))
print('  Cargo sizes are "approximately" 1m barrels, so this is a rough check, not a price.')
