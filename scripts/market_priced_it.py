# Did the market price the physical premium? Weekly 2026: when Dated spot rose against the front-month
# future, did the Dated-linked majors (Chevron, ConocoPhillips, BP) beat the futures-linked ones
# (Exxon, TotalEnergies)? Controls for the oil move itself (front-month return) and the market (SPY).
# Seeking Alpha Friday closes (not dividend-adjusted; dividends are a small share of a weekly move).
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
w = pd.read_csv(os.path.join(D, 'sa_weekly_closes_majors_2026.csv'), parse_dates=['date']).set_index('date')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_daily_2026.csv'), parse_dates=['date']).set_index('date').co1_close
spot_w = eia.reindex(w.index, method='ffill'); fut_w = fut.reindex(w.index, method='ffill')
df = pd.DataFrame({'gap': spot_w - fut_w, 'fut': fut_w}).join(w).dropna()
r = np.log(df[['cvx', 'cop', 'bp', 'xom', 'tte', 'shel', 'spy', 'fut']]).diff()
r['dgap'] = df.gap.diff()
r = r.dropna()
r['dated'] = r[['cvx', 'cop', 'bp']].mean(axis=1); r['paper'] = r[['xom', 'tte']].mean(axis=1); r['ls'] = r.dated - r.paper
def ols(y, cols):
    X = np.column_stack([np.ones(len(r))] + [r[c] for c in cols]); b, *_ = np.linalg.lstsq(X, r[y], rcond=None)
    e = r[y] - X @ b; s2 = (e ** 2).sum() / (len(r) - X.shape[1]); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return b, se
print('%d weekly observations, %s to %s; weekly change in the spot-future gap: sd $%.2f' % (len(r), r.index[0].date(), r.index[-1].date(), r.dgap.std()))
b, se = ols('ls', ['dgap', 'fut', 'spy'])
print('Dated-linked minus futures-linked weekly return = %.4f + %.4f x change in gap ($) + %.3f x oil return + %.3f x SPY return' % tuple(b))
print('  per $1 of gap: %+.2f%% a week (t = %.2f); per $10: %+.2f%%' % (100 * b[1], b[1] / se[1], 1000 * b[1]))
print('each stock on the gap change, controlling for the oil move and SPY (per $1 of gap, % a week, t-stat):')
for c in ['cvx', 'cop', 'bp', 'xom', 'tte', 'shel']:
    b, se = ols(c, ['dgap', 'fut', 'spy'])
    print('  %-5s %+.3f%% (t %.2f)' % (c.upper(), 100 * b[1], b[1] / se[1]))
# the cash at stake for comparison: Chevron $0.37bn a year per $1 of premium (peer note) vs market cap
mc = 213.60 * 1965.42 / 1000
print('cash at stake: a $1 premium held for a year is about %.2f%% of Chevron\'s market cap before tax' % (100 * 0.37 / mc))


# Two less noisy versions. Friday prints pick up roll-day noise, so:
#  (a) weekly, with the gap as the average of that week's daily EIA-spot-minus-front-month readings
#  (b) monthly: month-end returns on the change in the monthly-average gap
dd = pd.DataFrame({'spot': eia, 'fut': fut}).dropna(); dd['gap'] = dd.spot - dd.fut
wk = dd.gap.groupby(pd.Grouper(freq='W-FRI')).mean()
r2 = r.copy(); r2['dgap'] = wk.reindex(r2.index).diff().reindex(r2.index); r2 = r2.dropna()
def ols2(df, y, cols):
    X = np.column_stack([np.ones(len(df))] + [df[c] for c in cols]); b, *_ = np.linalg.lstsq(X, df[y], rcond=None)
    e = df[y] - X @ b; s2 = (e ** 2).sum() / (len(df) - X.shape[1]); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X))); return b, se
b, se = ols2(r2, 'ls', ['dgap', 'fut', 'spy'])
print('\n(a) weekly, gap averaged over the week (sd of weekly change $%.2f, %d weeks): %+.3f%% per $1 (t %.2f), 95%% interval %+.2f%% to %+.2f%%'
      % (r2.dgap.std(), len(r2), 100 * b[1], b[1] / se[1], 100 * (b[1] - 2.02 * se[1]), 100 * (b[1] + 2.02 * se[1])))
m = df.resample('ME').last(); mg = dd.gap.resample('ME').mean()
rm = np.log(m[['cvx', 'cop', 'bp', 'xom', 'tte', 'spy', 'fut']]).diff(); rm['dgap'] = mg.diff().reindex(rm.index)
rm['ls'] = rm[['cvx', 'cop', 'bp']].mean(axis=1) - rm[['xom', 'tte']].mean(axis=1); rm = rm.dropna()
b, se = ols2(rm, 'ls', ['dgap', 'fut', 'spy'])
print('(b) monthly (%d months): %+.3f%% per $1 of monthly-average gap (t %.2f), 95%% interval %+.2f%% to %+.2f%%'
      % (len(rm), 100 * b[1], b[1] / se[1], 100 * (b[1] - 2.57 * se[1]), 100 * (b[1] + 2.57 * se[1])))
print('low power: with this little data the test can only rule out large effects, not small ones')
