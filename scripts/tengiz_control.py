# Does Chevron's international discount to Dated widen in Q3 2026 once Tengiz is taken out?
# Tengizchevroil (TCO) is ~40% of Chevron's international oil and sells ~$12 under Brent, so its volume swings
# move the average by themselves. Chevron's 10-Q doesn't give TCO volumes, so I back them out:
#   TCO quarterly sales (100%, 10-Q Note on TCO, quarters by differencing year-to-date figures)
#   x 50% Chevron share x k (the share of TCO sales that is crude, calibrated each year on the 10-K:
#     affiliates' crude volume x TCO's Table IV crude price / half of TCO sales)
#   / TCO's crude price, taken as Dated (EIA Brent spot) plus TCO's discount to it (CPC Blend proxy: TCO's own
#     10-K discount, -$12.26 in 2025; I also run -$10 and -$15)
# then remove TCO from Chevron's international liquids (volume x realisation) and price what's left.
# Not adjusted: Venezuela, which entered as an equity affiliate for one month of Q3 2026 at a heavy-crude discount.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
qm = lambda s, q: float(s[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean())
days = lambda q: {1: 90, 2: 91, 3: 92, 4: 92}[int(q[-1])] + (1 if q in ('2024Q1',) else 0)
s = pd.read_csv(os.path.join(D, 'tco_quarterly_sales.csv')).set_index('period').tco_sales_100pct_musd
sales = {}
for y in ('2024', '2025', '2026'):
    sales[y + 'Q1'] = s[y + 'Q1']; sales[y + 'Q2'] = s[y + 'H1'] - s[y + 'Q1']; sales[y + 'Q3'] = s[y + '_9M'] - s[y + 'H1']
    if y + 'FY' in s: sales[y + 'Q4'] = s[y + 'FY'] - s[y + '_9M']
reg = pd.read_csv(os.path.join(D, 'chevron_10k_regional_crude_prices_volumes.csv'))
tco = reg[reg.region == 'TCO (affiliates)'].set_index('year')
fy = {2023: 19578, 2024: 18872, 2025: 21986}   # 2025 10-K
k = {y: tco.loc[y, 'net_crude_production_kbd'] * (366 if y == 2024 else 365) * tco.loc[y, 'crude_price_usd_bbl'] / 1000 / (0.5 * fy[y]) for y in fy}
print('k (crude share of Chevron\'s half of TCO sales): ' + ', '.join('%d %.2f' % (y, v) for y, v in k.items()))
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv')).set_index('quarter')
out = []
for disc in (-12.26, -10.0, -15.0):
    rows = []
    for q in [q for q in v.index if q >= '2024']:
        dated = qm(spot, q); kk = k[2025] if q >= '2026' else k[int(q[:4])]
        p_tco = dated + disc
        v_tco = kk * 0.5 * sales[q] * 1000 / (p_tco * days(q))
        V, P = v.loc[q, 'intl_liq_kbd'], v.loc[q, 'intl_liq_real']
        p_rest = (V * P - v_tco * p_tco) / (V - v_tco)
        rows.append((q, dated, v_tco, v_tco / V, P - dated, p_rest - dated))
    out.append((disc, rows))
for disc, rows in out:
    print('\nTCO at Dated %+.2f:' % disc)
    print('  quarter  Dated   TCO kbd  TCO share  all intl liquids vs Dated  ex-TCO vs Dated')
    for q, dd, vt, sh, a, b in rows:
        print('  %s  %6.2f  %6.0f   %4.0f%%      %+6.2f                  %+6.2f' % (q, dd, vt, 100 * sh, a, b))
    r = pd.DataFrame(rows, columns=['q', 'dated', 'vt', 'sh', 'all', 'ex'])
    pre = r[r.q < '2025Q3']; post = r[r.q >= '2026']
    print('  ex-TCO averages: 2024Q1-2025Q2 %+.2f; 2026Q1 %+.2f, Q2 %+.2f, Q3 %+.2f' % (pre.ex.mean(), *post.ex.values))

# Same test on a crude-only basis, to match the rest of the piece: Chevron's international crude price (10-Q,
# liftings basis) and crude volume = international liquids production less international NGL sales.
cr = pd.read_csv(os.path.join(D, 'chevron_intl_crude_quarterly.csv')).set_index('quarter').intl_crude_usd_bbl
ngl = pd.read_csv(os.path.join(D, 'chevron_intl_ngl_sales_quarterly.csv')).set_index('quarter').intl_ngl_sales_kbd
for disc in (-12.26, -10.0, -15.0):
    rows = []
    for q in [q for q in v.index if q >= '2024' and q in ngl.index]:
        dated = qm(spot, q); kk = k[2025] if q >= '2026' else k[int(q[:4])]
        p_tco = dated + disc; v_tco = kk * 0.5 * sales[q] * 1000 / (p_tco * days(q))
        V = v.loc[q, 'intl_liq_kbd'] - ngl[q]; P = cr[q]
        rows.append((q, v_tco / V, P - dated, (V * P - v_tco * p_tco) / (V - v_tco) - dated))
    r = pd.DataFrame(rows, columns=['q', 'sh', 'all', 'ex'])
    pre = r[r.q < '2025Q3']; post = r[r.q >= '2026'].set_index('q')
    print('\nCRUDE BASIS, TCO at Dated %+.2f: pre (2024Q1-2025Q2) all %+.2f, ex-TCO %+.2f, TCO share %.0f%%-%.0f%%' % (disc, pre['all'].mean(), pre.ex.mean(), 100 * pre.sh.min(), 100 * pre.sh.max()))
    for q in post.index: print('  %s  TCO share %.0f%%  all %+.2f  ex-TCO %+.2f' % (q, 100 * post.sh[q], post['all'][q], post.ex[q]))
