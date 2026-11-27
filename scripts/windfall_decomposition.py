# Where the 2026 windfall came from (upstream vs refining), and how fast each side fades on the futures curve.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, '..', 'data', 'chevron_quarterly_segments.csv'))
co = pd.read_csv(os.path.join(HERE, '..', 'results', 'earnings_coefs.csv'), index_col=0).iloc[:, 0]
def nine(y): return d[d.q.isin([f'{y}Q1', f'{y}Q2', f'{y}Q3'])]
a, b = nine(2025), nine(2026)
du, dd = b.up.sum() - a.up.sum(), b.dn.sum() - a.dn.sum()
print('9M segment earnings ($m): upstream %.0f -> %.0f (+%.0f), downstream %.0f -> %.0f (+%.0f)' % (a.up.sum(), b.up.sum(), du, a.dn.sum(), b.dn.sum(), dd))
print('downstream share of the upstream+downstream increase: %.1f%%' % (100*dd/(du+dd)))
# 2026 average Brent and crack: Q1-Q3 actual (EIA), Q4 from q4_forecast inputs (EIA to 24 Nov, then flat)
q4b, q4c = 103.70, 53.11
b26 = (b.brent.sum() + q4b)/4; c26 = (b.ny211.sum() + q4c)/4
for lab, B, C in [('2027 strip', 83.58, 44.75), ('2028 strip', 73.89, 35.25)]:
    print('%s: Brent %.2f vs 2026 %.2f (%.0f%%), crack %.2f vs 2026 %.2f (%.0f%%)' % (lab, B, b26, 100*(B/b26-1), C, c26, 100*(C/c26-1)))
db, dc = 4*co['brent']*(b26-73.89)/1000, 4*co['crack']*(c26-35.25)/1000
print('2026 -> 2028 earnings drop in my fit: Brent $%.1fbn, crack $%.1fbn; refining share %.0f%%' % (db, dc, 100*dc/(db+dc)))
