# Two price checks on the assumptions in tengiz_control.py.
# 1) Tengiz: KazMunayGas reports the average KEBCO price (Kazakh export blend through CPC, Platts) next to Dated.
#    If KEBCO's gap to Dated barely moved, a constant Tengiz discount (mostly transport and fees) is fair for those periods.
# 2) Guyana: oil-fund profit-oil receipts per ~1m-barrel cargo, against Dated in the same quarter and one month earlier
#    (receipts lag liftings by roughly a month).
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
k = pd.read_csv(os.path.join(D, 'kmg_kebco_vs_dated.csv'))
print('KEBCO (CPC export blend) minus Dated, Platts via KazMunayGas:')
for r in k.itertuples(): print('  %s: KEBCO $%.2f vs Dated $%.2f -> %+.2f' % (r.period, r.kebco_avg, r.dated_brent_avg, r.kebco_avg - r.dated_brent_avg))
h1_26, q1_26 = 92.44 - 92.31, 81.11 - 81.13
print('  Q2 2026 implied (H1 x2 - Q1, equal weights): about %+.2f' % (2 * h1_26 - q1_26))
m = pd.read_csv(os.path.join(D, 'eia_brent_monthly.csv')).set_index('month').brent_avg
x = pd.read_csv(os.path.join(D, 'kazakh_tengiz_output_and_guyana_nrf.csv'))
g = lambda i, p: float(x[(x['item'] == i) & (x.period == p)].value.iloc[0])
print('\nGuyana profit oil per cargo (~1m barrels) vs EIA Brent spot:')
for q, same, lag in (('Q1 2026', ['2026-01', '2026-02', '2026-03'], ['2025-12', '2026-01', '2026-02']),
                     ('Q2 2026', ['2026-04', '2026-05', '2026-06'], ['2026-03', '2026-04', '2026-05'])):
    per = g('guyana_profit_oil_inflows', q) / g('guyana_profit_oil_lifts', q)
    print('  %s: $%.2f a barrel; vs same-quarter Dated $%.2f (%+.2f); vs one-month-earlier window $%.2f (%+.2f)'
          % (q, per, m[same].mean(), per - m[same].mean(), m[lag].mean(), per - m[lag].mean()))
print('  Cargo sizes are approximate and the payment lag isn\'t published, so this brackets Guyana near Dated; it can\'t date it.')
