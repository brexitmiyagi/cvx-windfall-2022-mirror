# The implied-Brent test again, quarterly this time, on Chevron, Exxon and ConocoPhillips.
#
# Every quarter-end t:
#   trailing-12-month operating cash and capex from the 10-Q/10-K cash flow tags
#     (the tags are year-to-date, so each quarter is this YTD minus last)
#   fit trailing operating cash on trailing average Brent, using only quarters up to t
#     (at least 16 points; ConocoPhillips only from 2013, after the Phillips 66 spin)
#   market cap = quarter-end close x shares on the latest filing cover
#   required free cash yield = quarter-end 10-year + 1.83 (adjusted beta 0.642 x 4.41% - 1% growth)
#   implied Brent = flat Brent where (a + b*Brent - capex) / market cap = that yield
# and compare it with three stand-ins for "the curve":
#   trailing 12-month Brent, Brent spot at quarter-end, and a one-year-ish forward:
#   EIA's 4th-month WTI future plus the Brent-WTI spot spread (EIA stopped publishing
#   futures in April 2024, so that one ends there)
# Outcome: total return vs SPY over the 12 months starting two months after quarter-end
# (so the 10-Q is out). Windows overlap, so 4 consecutive quarters are close to one observation.
import os, csv
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
q = pd.read_csv(os.path.join(D, 'sec_xbrl_quarterly_cash_flows_us_majors.csv'))
px = pd.read_csv(os.path.join(D, 'sa_month_end_total_return_us_majors.csv'))
oil = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date'])
ust = pd.read_csv(os.path.join(D, 'treasury_10y_all_month_ends.csv')).set_index('month').ten_year
SPREAD = 0.642 * 4.41 - 1.0
tr = px.pivot(index='month', columns='ticker', values='total_return_close')
raw = px.dropna(subset=['close']).pivot(index='month', columns='ticker', values='close')
oil['q'] = oil.date.dt.year.astype(str) + 'Q' + ((oil.date.dt.month - 1) // 3 + 1).astype(str)
qbrent = oil.groupby('q').brent.mean()
qend = oil.dropna(subset=['brent']).groupby('q').last()
c4 = oil.dropna(subset=['wti_c4', 'wti_spot', 'brent']).groupby('q').last()
order = sorted(qbrent.index)

def add_months(m, k):
    y, mm = int(m[:4]), int(m[5:]) + k
    y += (mm - 1) // 12; mm = (mm - 1) % 12 + 1
    return f'{y}-{mm:02d}'

rows = []
for tk, g in q.groupby('ticker'):
    g = g.sort_values('quarter').reset_index(drop=True)
    if tk == 'COP': g = g[g.quarter >= '2013Q1'].reset_index(drop=True)
    g['ttm_cf'] = g.cffo_musd.rolling(4).sum() / 1000
    g['ttm_cx'] = g.capex_musd.rolling(4).sum() / 1000
    g['ttm_b'] = [qbrent[order[order.index(x) - 3: order.index(x) + 1]].mean() for x in g.quarter]
    for i in range(len(g)):
        h = g.iloc[:i + 1].dropna(subset=['ttm_cf'])
        r = g.iloc[i]
        if len(h) < 16 or pd.isna(r.ttm_cx) or pd.isna(r.cover_shares): continue
        b, a = np.polyfit(h.ttm_b, h.ttm_cf, 1)
        m = f'{r.quarter[:4]}-{int(r.quarter[-1]) * 3:02d}'
        if m not in raw.index or m not in ust.index: continue
        mcap = r.cover_shares * raw.loc[m, tk] / 1e9
        req = (ust[m] + SPREAD) / 100
        ib = (req * mcap + r.ttm_cx - a) / b
        fwd = c4.loc[r.quarter].wti_c4 + (c4.loc[r.quarter].brent - c4.loc[r.quarter].wti_spot) if r.quarter in c4.index else np.nan
        m0, m1 = add_months(m, 2), add_months(m, 14)
        ex = (tr.loc[m1, tk] / tr.loc[m0, tk]) / (tr.loc[m1, 'SPY'] / tr.loc[m0, 'SPY']) - 1 if m1 in tr.index else np.nan
        rows.append(dict(ticker=tk, quarter=r.quarter, implied=ib, ttm_brent=r.ttm_b, spot=qend.loc[r.quarter].brent,
                         fwd=fwd, excess_12m=100 * ex))
res = pd.DataFrame(rows)
res.round(2).to_csv(os.path.join(HERE, '..', 'results', 'backtest_quarterly.csv'), index=False)
done = res.dropna(subset=['excess_12m'])
print('signals %d, with a full 12-month outcome %d, from %s to %s' % (len(res), len(done), done.quarter.min(), done.quarter.max()))
for ref in ['ttm_brent', 'spot', 'fwd']:
    s = done.dropna(subset=[ref]).copy(); s['gap'] = s.implied - s[ref]
    rho = s[['gap', 'excess_12m']].corr(method='spearman').iloc[0, 1]
    hi = s[s.gap >= 10].excess_12m; lo = s[s.gap < 0].excess_12m
    print(f'vs {ref:9s}: n={len(s)}, Spearman {rho:+.2f}; gap >= +10: n={len(hi)}, avg {hi.mean():+.1f}%, median {hi.median():+.1f}%; gap < 0: n={len(lo)}, avg {lo.mean():+.1f}%, median {lo.median():+.1f}%')
# Relative version: each quarter, the most stretched of the three against the least stretched
s = done.copy(); s['gap'] = s.implied - s.ttm_brent
rel = []
for qq, g in s.groupby('quarter'):
    if len(g) == 3:
        g = g.sort_values('gap'); rel.append(g.excess_12m.iloc[-1] - g.excess_12m.iloc[0])
rel = np.array(rel)
print('relative: most stretched minus least stretched, next 12 months: %d quarters, average %+.1f points, median %+.1f, most stretched did worse in %d of %d'
      % (len(rel), rel.mean(), np.median(rel), (rel < 0).sum(), len(rel)))
now = res[res.quarter == res.quarter.max()]
for _, r in now.iterrows():
    print('latest (%s) %s: implied $%.1f vs trailing Brent $%.1f, spot $%.1f' % (r.quarter, r.ticker, r.implied, r.ttm_brent, r.spot))

# Overlap check: keep one quarter a year so the 12-month windows don't overlap.
s = done.dropna(subset=['fwd']).copy(); s['gap'] = s.implied - s.fwd
for qn in '1234':
    t = s[s.quarter.str.endswith('Q' + qn)]
    rho = t[['gap', 'excess_12m']].corr(method='spearman').iloc[0, 1]
    hi = t[t.gap >= 10].excess_12m
    print(f'vs forward, Q{qn} only: n={len(t)}, Spearman {rho:+.2f}, gap >= +10 n={len(hi)} avg {hi.mean():+.1f}%')
# and a shuffle test on the full forward sample: how often does random pairing give a correlation this negative?
rng = np.random.default_rng(7)
base = s[['gap', 'excess_12m']].corr(method='spearman').iloc[0, 1]
# shuffle whole years, not single quarters, to respect the overlap
s['yr'] = s.quarter.str[:4]
yrs = sorted(s.yr.unique()); hits = 0; N = 2000
ym = s.groupby(['yr', 'ticker']).excess_12m.mean().to_dict()
gap_rank = s.gap.rank().values
for _ in range(N):
    perm = dict(zip(yrs, rng.permutation(yrs)))
    ex = pd.Series([ym.get((perm[y], tk), np.nan) for y, tk in zip(s.yr, s.ticker)])
    ok = ex.notna().values
    c = pd.Series(gap_rank[ok]).corr(ex[ok].rank().reset_index(drop=True))
    hits += c <= base
print('year-shuffle test vs forward: Spearman %.2f; share of shuffles at least as negative: %.1f%%' % (base, 100 * hits / N))
