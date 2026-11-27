# The test that decides the thesis: has the market ever priced Chevron at a cost of equity as
# low as it does now? Same simple method every quarter-end since 2013, for CVX, XOM and COP.
#   cash = trailing-12-month operating cash and capex (10-Q/10-K tags)
#   oil  = moved from the trailing-12-month Brent to a reference price with the company's
#          own slope of trailing cash on trailing Brent, fitted on past quarters only
#   implied cost of equity = (cash at the reference price - capex) / market cap + 1% growth
# Two reference prices: (a) trailing Brent itself, i.e. "this year's cash forever";
# (b) a forward proxy, EIA's 4th-month WTI future plus the Brent-WTI spread, to April 2024.
# Neither is the full curve, which I don't have historically. Today's reading uses the same
# two definitions, with the 25 Nov 2026 price, so it's comparable with the history and NOT
# with the full model's price-implied rate (6.26% on the spot fit, 6.67% on the futures fit).
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
q = pd.read_csv(os.path.join(D, 'sec_xbrl_quarterly_cash_flows_us_majors.csv'))
px = pd.read_csv(os.path.join(D, 'sa_month_end_total_return_us_majors.csv'))
raw = px.dropna(subset=['close']).pivot(index='month', columns='ticker', values='close')
oil = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date'])
oil['q'] = oil.date.dt.year.astype(str) + 'Q' + ((oil.date.dt.month - 1) // 3 + 1).astype(str)
qb = oil.groupby('q').brent.mean(); order = sorted(qb.index)
c4 = oil.dropna(subset=['wti_c4', 'wti_spot', 'brent']).groupby('q').last()
NOW_PX = {'CVX': 210.95, 'XOM': 158.08, 'COP': 135.02}
rows = []
for tk, g in q.groupby('ticker'):
    g = g.sort_values('quarter').reset_index(drop=True)
    if tk == 'COP': g = g[g.quarter >= '2013Q1'].reset_index(drop=True)
    g['cf'] = g.cffo_musd.rolling(4).sum() / 1000; g['cx'] = g.capex_musd.rolling(4).sum() / 1000
    g['b'] = [qb[order[order.index(x) - 3: order.index(x) + 1]].mean() for x in g.quarter]
    for i in range(len(g)):
        h = g.iloc[:i + 1].dropna(subset=['cf']); r = g.iloc[i]
        if len(h) < 16 or pd.isna(r.cx) or pd.isna(r.cover_shares): continue
        slope = np.polyfit(h.b, h.cf, 1)[0]
        m = f'{r.quarter[:4]}-{int(r.quarter[-1]) * 3:02d}'
        if m not in raw.index: continue
        for when, price in [('quarter-end', raw.loc[m, tk])] + ([('25 Nov 2026', NOW_PX[tk])] if r.quarter == '2026Q3' else []):
            mcap = r.cover_shares * price / 1e9
            coe_ttm = 100 * ((r.cf - r.cx) / mcap + 0.01)
            fwd = c4.loc[r.quarter].wti_c4 + c4.loc[r.quarter].brent - c4.loc[r.quarter].wti_spot if r.quarter in c4.index else np.nan
            coe_fwd = 100 * ((r.cf + slope * (fwd - r.b) - r.cx) / mcap + 0.01) if not np.isnan(fwd) else np.nan
            rows.append(dict(ticker=tk, quarter=r.quarter, priced=when, ttm_brent=round(r.b, 2), coe_on_trailing=round(coe_ttm, 2), coe_on_forward=round(coe_fwd, 2) if not np.isnan(coe_fwd) else None))
o = pd.DataFrame(rows)
o.to_csv(os.path.join(HERE, '..', 'results', 'implied_cost_of_equity_history.csv'), index=False)
for tk in ['CVX', 'XOM', 'COP']:
    s = o[(o.ticker == tk) & (o.priced == 'quarter-end')]
    now = o[(o.ticker == tk) & (o.priced == '25 Nov 2026')].iloc[0]
    hist = s[s.quarter < '2026Q1']
    pct = (hist.coe_on_trailing < now.coe_on_trailing).mean() * 100
    print(f'{tk}: on trailing cash, implied cost of equity 2013-2025: median {hist.coe_on_trailing.median():.1f}%, low {hist.coe_on_trailing.min():.1f}% ({hist.loc[hist.coe_on_trailing.idxmin(), "quarter"]}), high {hist.coe_on_trailing.max():.1f}%; now (25 Nov 2026) {now.coe_on_trailing:.1f}%, higher than {pct:.0f}% of past quarters')
    f = s.dropna(subset=['coe_on_forward'])
    print(f'     on the forward proxy (to 2024Q1): median {f.coe_on_forward.median():.1f}%, low {f.coe_on_forward.min():.1f}%, high {f.coe_on_forward.max():.1f}%')
for qq in ['2014Q4', '2015Q4', '2019Q4', '2022Q2', '2022Q4', '2023Q4', '2024Q4', '2025Q4', '2026Q3']:
    s = o[(o.ticker == 'CVX') & (o.quarter == qq) & (o.priced == 'quarter-end')]
    if len(s): print('CVX %s: trailing Brent $%.2f, implied cost of equity on trailing cash %.1f%%' % (qq, s.ttm_brent.iloc[0], s.coe_on_trailing.iloc[0]))

# Like-for-like with the full model's price-implied rate (6.26% on the spot fit, 6.67% on the futures fit): the full model uses curve cash. Trailing cash only
# equals curve cash when the curve is roughly flat, so look at quarters where the forward proxy
# was within $5 of trailing Brent, and at 2016-2025 (after the 2013-15 capex boom, when capex
# ran far above cash and the measure goes negative).
for tk in ['CVX', 'XOM', 'COP']:
    s = o[(o.ticker == tk) & (o.priced == 'quarter-end')].copy()
    flat = s.dropna(subset=['coe_on_forward'])
    oil2 = oil.dropna(subset=['wti_c4', 'wti_spot', 'brent']).groupby('q').last()
    flat = flat[[abs((oil2.loc[x].wti_c4 + oil2.loc[x].brent - oil2.loc[x].wti_spot) - b) < 5 for x, b in zip(flat.quarter, flat.ttm_brent)]]
    late = s[(s.quarter >= '2016Q1') & (s.quarter < '2026Q1')]
    print(f'{tk}: flat-curve quarters n={len(flat)}, median implied cost of equity {flat.coe_on_trailing.median():.1f}% (range {flat.coe_on_trailing.min():.1f}% to {flat.coe_on_trailing.max():.1f}%); 2016-2025 median {late.coe_on_trailing.median():.1f}%, quartiles {late.coe_on_trailing.quantile(.25):.1f}% to {late.coe_on_trailing.quantile(.75):.1f}%')

# The closest like-for-like I can run without paid historical curves: today's trailing cash moved
# to the CME curve's 2027-2030 average Brent ($74.51) with the same slope method, against the
# history moved to its forward proxy. Same method both sides; only the reference price differs in
# how far out it looks (4 months historically, 1-4 years today). A full-curve history needs ICE or
# CME DataMine settlement archives.
CURVE_AVG = (83.58 + 73.89 + 71.06 + 69.50) / 4
for tk in ['CVX']:
    g = q[q.ticker == tk].sort_values('quarter').reset_index(drop=True)
    g['cf'] = g.cffo_musd.rolling(4).sum() / 1000; g['cx'] = g.capex_musd.rolling(4).sum() / 1000
    g['b'] = [qb[order[order.index(x) - 3: order.index(x) + 1]].mean() for x in g.quarter]
    h = g.dropna(subset=['cf']); r = g.iloc[-1]
    slope = np.polyfit(h.b, h.cf, 1)[0]
    mcap = r.cover_shares * NOW_PX[tk] / 1e9
    now_curve = 100 * ((r.cf + slope * (CURVE_AVG - r.b) - r.cx) / mcap + 0.01)
    f = o[(o.ticker == tk) & (o.priced == 'quarter-end')].dropna(subset=['coe_on_forward'])
    f16 = f[f.quarter >= '2016Q1']
    print('LIKE-FOR-LIKE %s: today, trailing cash moved to the curve average $%.2f: %.1f%%; history on its forward proxy 2016-2024Q1: median %.1f%%, middle half %.1f%% to %.1f%%; today is higher than %.0f%% of those quarters'
          % (tk, CURVE_AVG, now_curve, f16.coe_on_forward.median(), f16.coe_on_forward.quantile(.25), f16.coe_on_forward.quantile(.75), 100 * (f16.coe_on_forward < now_curve).mean()))
