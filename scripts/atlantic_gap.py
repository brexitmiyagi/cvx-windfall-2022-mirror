# Is the Atlantic gap my discount rate, and has it closed before?
# 1) Own betas: 60-month and long-run betas against SPY for all six (Seeking Alpha total-return
#    month-ends, computed in beta_regime.py style; values in data/peer_betas.csv).
#    Their cash and their US listings are in dollars, so a dollar discount rate is the consistent
#    one; the open question is the beta and premium, so I swap in each company's own beta.
# 2) Turn it around: at the CME curve (flat $73.89, the 2028 strip) what cost of equity does each
#    price imply? That needs no discount-rate choice from me at all.
# 3) History: TotalEnergies (the one European with a full price and share history in my data)
#    against the three Americans, operating cash yield each December 2017-2025, and what the gap
#    did next.
import os, csv, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
cf = {(r['ticker'], r['period']): r for r in csv.DictReader(open(os.path.join(D, 'peer_nine_month_cash_flows.csv')))}
px = {r['ticker']: r for r in csv.DictReader(open(os.path.join(D, 'peer_price_points.csv')))}
betas = pd.read_csv(os.path.join(D, 'peer_betas.csv')).set_index('ticker')
dd = [(r['observation_date'], float(r['DCOILBRENTEU'])) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_daily.csv'))) if r['DCOILBRENTEU']]
B26 = np.mean([v for d, v in dd if '2026-01-01' <= d <= '2026-09-30'])
brent = {int(r['year']): float(r['brent']) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_annual.csv')))}
ann = {}
for r in csv.DictReader(open(os.path.join(D, 'annual_cffo_majors.csv'))):
    ann.setdefault(r['ticker'], {})[int(r['year'])] = float(r['cffo_musd']) / 1000
RF, ERP, G = 4.85, 4.41, 0.01
def slope(tk):
    x = [brent[y] for y in range(2015, 2026)]; y = [ann[tk][t] for t in range(2015, 2026)]
    return np.polyfit(x, y, 1)[0]
rows = []
for tk in ['COP', 'XOM', 'CVX', 'TTE', 'SHEL', 'BP']:
    r26 = cf[(tk, '9M2026')]; k = float(r26['shares_per_us_listing'])
    mcap = float(px[tk]['close_2026_11_25']) * float(r26['weighted_shares_m']) / k / 1000
    capex = float(r26['capex_musd']) / 1000 * 4 / 3
    run = float(r26['cffo_ex_wc_musd']) / 1000 * 4 / 3
    b = slope(tk)
    implied = lambda req: B26 + (req * mcap + capex - run) / b
    row = dict(ticker=tk, beta_60m=betas.loc[tk, 'beta_60m'], beta_long=betas.loc[tk, 'beta_since_2011'])
    row['implied_house'] = implied((RF + 0.642 * ERP) / 100 - G)
    row['implied_own_beta'] = implied((RF + (0.67 * row['beta_60m'] + 0.33) * ERP) / 100 - G)
    row['implied_own_long_beta'] = implied((RF + row['beta_long'] * ERP) / 100 - G)
    fcf_curve = run + b * (73.89 - B26) - capex
    row['implied_cost_of_equity_at_curve'] = 100 * (fcf_curve / mcap + G)
    rows.append(row)
o = pd.DataFrame(rows).round(2)
o.to_csv(os.path.join(HERE, '..', 'results', 'atlantic_gap.csv'), index=False)
print(o.to_string(index=False))
for col in ['implied_house', 'implied_own_beta', 'implied_own_long_beta', 'implied_cost_of_equity_at_curve']:
    us = o[o.ticker.isin(['COP', 'XOM', 'CVX'])][col].mean(); eu = o[o.ticker.isin(['TTE', 'SHEL', 'BP'])][col].mean()
    print('%-32s US %.2f  Europe %.2f  gap %.2f' % (col, us, eu, eu - us if 'cost' in col else us - eu))

# 3) history, December operating-cash yields
m = pd.read_csv(os.path.join(D, 'sa_month_end_prices_majors.csv'))
dec = m[m.month.str.endswith('-12')].copy(); dec['year'] = dec.month.str[:4].astype(int)
raw = dec.pivot(index='year', columns='ticker', values='close'); trr = dec.pivot(index='year', columns='ticker', values='total_return_close')
us_sh = pd.read_csv(os.path.join(D, 'sec_xbrl_annual_cash_flows.csv')).pivot(index='year', columns='ticker', values='cover_shares')
tte_sh = pd.read_csv(os.path.join(D, 'tte_year_end_shares.csv')).set_index('year').shares
hist = []
for y in range(2017, 2026):
    yl = {t: ann[t][y] / (us_sh.loc[y, t] * raw.loc[y, t] / 1e9) for t in ('CVX', 'XOM', 'COP')}
    tte = ann['TTE'][y] / (tte_sh[y] * raw.loc[y, 'TTE'] / 1e9)
    us = np.mean(list(yl.values()))
    nxt = None
    if y + 1 in trr.index:
        us_ret = np.mean([trr.loc[y + 1, t] / trr.loc[y, t] for t in ('CVX', 'XOM', 'COP')])
        nxt = 100 * ((trr.loc[y + 1, 'TTE'] / trr.loc[y, 'TTE']) / us_ret - 1)
    hist.append(dict(year=y, us_cash_yield=100 * us, tte_cash_yield=100 * tte, tte_minus_us=100 * (tte - us), tte_vs_us_next_year=nxt))
h = pd.DataFrame(hist).round(1)
h.to_csv(os.path.join(HERE, '..', 'results', 'atlantic_gap_history.csv'), index=False)
print(h.to_string(index=False))
v = h.dropna()
print('correlation of the December gap with TotalEnergies vs the US three the next year: %.2f (n=%d)' % (v.tte_minus_us.corr(v.tte_vs_us_next_year), len(v)))
