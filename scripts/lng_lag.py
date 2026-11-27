# Chevron's international gas is mostly Australian LNG on oil-linked contracts, priced off oil with a
# lag. Which lag fits Chevron's own international gas realisation best, and what does it say about
# Q4 2026 and Q1 2027, after spot oil has fallen?
# Realisation: 10-Q Selected Operating Data, Q1-Q3 of each year (Q4 isn't in a 10-Q).
# Oil: EIA Brent spot monthly averages. Lag L = the oil average over the three months ending L months
# before the quarter's last month.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
b = pd.read_csv(os.path.join(D, 'eia_brent_monthly.csv')).set_index('month').brent_avg
months = list(b.index)
def lagged(q, L, series=b):
    y, n = int(q[:4]), int(q[-1]); end = pd.Period(f'{y}-{3 * n:02d}', 'M') - L
    return float(series[[str(end - k) for k in range(3)]].mean())
res = []
for L in range(0, 10):
    x = np.array([lagged(q, L) for q in v.quarter]); y = v.intl_gas_real.values
    A = np.column_stack([np.ones(len(x)), x]); co, *_ = np.linalg.lstsq(A, y, rcond=None)
    e = y - A @ co; r2 = 1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum()
    res.append((L, co[0], co[1], r2, np.sqrt((e ** 2).mean())))
    print('lag %d months: realisation = %.2f + %.4f x Brent, r2 %.2f, rms miss $%.2f/mcf' % (L, co[0], co[1], r2, np.sqrt((e ** 2).mean())))
best = max(res, key=lambda t: t[3]); L, a, s = best[0], best[1], best[2]
print('best lag: %d months (slope %.4f, i.e. $%.2f per mcf for each $10 of Brent)' % (L, s, 10 * s))
# leave-one-out check on the best lag
x = np.array([lagged(q, L) for q in v.quarter]); y = v.intl_gas_real.values; miss = []
for i in range(len(x)):
    k = np.arange(len(x)) != i; A = np.column_stack([np.ones(k.sum()), x[k]]); c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
    miss.append(y[i] - (c[0] + c[1] * x[i]))
print('leave-one-out rms miss at that lag: $%.2f/mcf' % np.sqrt(np.mean(np.square(miss))))
# forecasts: December 2026 held at November's average (spot through 24 Nov)
bb = b.copy(); bb['2026-12'] = bb['2026-11']
vol = float(v.intl_gas_mmcfd.iloc[-1])
q3 = float(v.intl_gas_real.iloc[-1])
for q, days in [('2026Q4', 92), ('2027Q1', 90)]:
    try:
        p = a + s * lagged(q, L, bb)
    except KeyError:
        print('%s: oil months not yet known at a %d-month lag' % (q, L)); continue
    dp = p - q3
    print('%s: oil input $%.2f, predicted realisation $%.2f/mcf vs Q3 $%.2f; at Q3 volume (%.0f mmcf/d) that is $%+.0fm of revenue vs Q3'
          % (q, lagged(q, L, bb), p, q3, vol, dp * vol * 1000 * days / 1e6))
    # what a no-lag reading would say if oil stayed at November's level
    p0 = a + s * float(bb['2026-11'])
    print('   same model with no lag at November oil ($%.2f): $%.2f/mcf, so the lag is worth $%+.0fm of revenue in %s'
          % (bb['2026-11'], p0, (p - p0) * vol * 1000 * days / 1e6, q))
