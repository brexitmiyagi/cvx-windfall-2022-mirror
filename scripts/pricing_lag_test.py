# Does Chevron's international crude price off the same quarter's Dated, or a later/earlier window?
# realised(q) = a + b x Dated averaged over the quarter's months shifted by L months, L in {-1, -0.5, 0, +0.5, +1, +2}
# (+1 = each month's cargoes priced at the NEXT month's Dated, i.e. priced at delivery; -1 = the month before).
# Half-month shifts average the two neighbouring whole-month windows. Chevron 10-Q international crude,
# 2023Q1-2026Q3 (12 quarters, Q4 not in 10-Qs), with a step for Hess from 2025Q3. Same for Exxon's non-US crude.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
def win(q, L):
    y, n = int(q[:4]), int(q[-1]); vals = []
    for mth in range(3 * n - 2, 3 * n + 1):
        for k, wgt in (((int(np.floor(L)), 1 - (L - np.floor(L))), (int(np.ceil(L)), L - np.floor(L))) if L != int(L) else ((int(L), 1.0),)):
            mm = mth + k; yy = y + (mm - 1) // 12; mm = (mm - 1) % 12 + 1
            vals.append((spot[f'{yy}-{mm:02d}'], wgt))
    return sum(v * w for v, w in vals) / sum(w for _, w in vals)
cvx = pd.read_csv(os.path.join(D, 'chevron_intl_crude_quarterly.csv')).set_index('quarter').intl_crude_usd_bbl
x = pd.concat([pd.read_csv(os.path.join(D, f)) for f in ('peer_realised_liquids_quarterly.csv', 'peer_realised_liquids_quarterly_2023_2024.csv')])
xom = x[(x.company == 'ExxonMobil')].drop_duplicates('quarter').set_index('quarter').realised_usd_bbl.sort_index()
LAGS = (-1, -0.5, 0, 0.5, 1, 2)
def fit(series, hess):
    out = {}
    for L in LAGS:
        q = series.index; d = np.array([win(z, L) for z in q])
        cols = [np.ones(len(q)), d] + ([(q >= '2025Q3').astype(float)] if hess else [])
        X = np.column_stack(cols); b, *_ = np.linalg.lstsq(X, series.values, rcond=None); e = series.values - X @ b
        out[L] = (np.sqrt((e ** 2).mean()), b[1], d)
    return out
for name, s, hess in (('Chevron international crude', cvx, True), ('Exxon non-US crude', xom, False)):
    s = s[s.index >= '2023']
    f = fit(s, hess)
    print('%s, %d quarters: RMS error by lag (months), slope on Dated' % (name, len(s)))
    for L in LAGS: print('   lag %+4.1f: RMS $%.2f, slope %.2f' % (L, f[L][0], f[L][1]))
    best = min(f, key=lambda k: f[k][0]); print('   best fit: lag %+.1f' % best)
    for L in sorted({0, best}):
        disc = s.values - f[L][2]; dd = pd.Series(disc, index=s.index)
        pre = dd[(dd.index >= '2024') & (dd.index <= '2025Q2')].mean()
        print('   lag %+.1f: discount to Dated, 2024Q1-2025Q2 avg %+.2f; 2026Q1 %+.2f, Q2 %+.2f, Q3 %+.2f' % (L, pre, dd['2026Q1'], dd['2026Q2'], dd['2026Q3']))

# Residuals of the same-month fit: what each quarter did beyond what its Dated level alone predicts
# (the slope below 1 means part of any dollar discount moves with the price level by itself).
print('\nResiduals of the lag-0 fit ($/bbl; + = sold better than the fit predicts):')
for name, s, hess in (('Chevron', cvx, True), ('Exxon', xom, False)):
    s = s[s.index >= '2023']; q = s.index; d = np.array([win(z, 0) for z in q])
    cols = [np.ones(len(q)), d] + ([(q >= '2025Q3').astype(float)] if hess else [])
    X = np.column_stack(cols); b, *_ = np.linalg.lstsq(X, s.values, rcond=None); e = pd.Series(s.values - X @ b, index=q)
    print('  %s (intercept %.2f, slope %.2f%s): ' % (name, b[0], b[1], ', Hess step %+.2f' % b[2] if hess else '') + ', '.join('%s %+.2f' % (k, v) for k, v in e.items()))
# Fit on pre-2026 only, then predict 2026 blind
print('\nFit on 2023-2025 only (lag 0), predict 2026:')
for name, s, hess in (('Chevron', cvx, True), ('Exxon', xom, False)):
    s = s[s.index >= '2023']; tr = s[s.index < '2026']; te = s[s.index >= '2026']
    mk = lambda q: np.column_stack([np.ones(len(q)), [win(z, 0) for z in q]] + ([(q >= '2025Q3').astype(float)] if hess else []))
    b, *_ = np.linalg.lstsq(mk(tr.index), tr.values, rcond=None); pr = mk(te.index) @ b
    print('  %s: ' % name + ', '.join('%s actual %.2f vs predicted %.2f (%+.2f)' % (q, a, p, a - p) for q, a, p in zip(te.index, te.values, pr)))
