# Does a high "implied Brent" warn you about the next year's return?
# Annual test on Chevron, Exxon and ConocoPhillips, the three majors with
# US 10-K cash flow data back to 2007.
#
# For each company and fiscal year y:
#   fit operating cash flow = a + b * Brent on every year up to y (no peeking)
#   market cap = December y close x shares on the 10-K cover
#   required free cash flow yield = December 10-year + 1.83 points
#     (adjusted beta 0.642 x 4.41% premium, less 1% growth)
#   implied Brent = the flat Brent where (a + b*Brent - capex_y) / market cap
#     equals that required yield
#   gap = implied Brent minus the average Brent of year y
#   outcome = total return over SPY from end-February y+1 to end-February y+2
#
# I don't have free historical futures curves, so the trailing year's average
# Brent stands in for "the curve". That's the big caveat.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')

brent = {int(r['year']): float(r['brent']) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_annual.csv')))}
ten = {r['month']: float(r['ten_year']) for r in csv.DictReader(open(os.path.join(D, 'treasury_10y_month_end.csv')))}
px = {}
for r in csv.DictReader(open(os.path.join(D, 'sa_month_end_prices_majors.csv'))):
    px[(r['ticker'], r['month'])] = (float(r['total_return_close']), float(r['close']) if r['close'] else None)
cf = {}
for r in csv.DictReader(open(os.path.join(D, 'sec_xbrl_annual_cash_flows.csv'))):
    cf[(r['ticker'], int(r['year']))] = r

START = {'CVX': 2007, 'XOM': 2007, 'COP': 2012}   # COP spun off Phillips 66 in 2012
MIN_YEARS = 6
SPREAD = 0.642 * 4.41 - 1.0

def fit(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b

rows = []
for tk in ['CVX', 'XOM', 'COP']:
    for y in range(START[tk] + MIN_YEARS - 1, 2026):
        yrs = list(range(START[tk], y + 1))
        a, b = fit([brent[t] for t in yrs], [float(cf[(tk, t)]['cffo_musd']) / 1000 for t in yrs])
        r = cf[(tk, y)]
        if not r['capex_musd'] or not r['cover_shares']:
            continue
        capex = float(r['capex_musd']) / 1000
        mcap = float(r['cover_shares']) * px[(tk, f'{y}-12')][1] / 1e9
        req = (ten[f'{y}-12'] + SPREAD) / 100
        implied = (req * mcap + capex - a) / b
        gap = implied - brent[y]
        f0, f1 = f'{y+1}-02', f'{y+2}-02'
        if (tk, f1) in px:
            ex = (px[(tk, f1)][0] / px[(tk, f0)][0]) / (px[('SPY', f1)][0] / px[('SPY', f0)][0]) - 1
        else:
            ex = None
        rows.append(dict(ticker=tk, year=y, slope_bn_per_dollar=round(b, 3), mcap_bn=round(mcap, 1),
                         implied_brent=round(implied, 1), brent_year=brent[y], gap=round(gap, 1),
                         excess_return_next_year=None if ex is None else round(100 * ex, 1)))

out = os.path.join(HERE, '..', 'results', 'backtest_implied_brent.csv')
with open(out, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

done = [r for r in rows if r['excess_return_next_year'] is not None]
print(f'{len(done)} company-years with a full next-year return ({min(r["year"] for r in done)} to {max(r["year"] for r in done)} signals)')
for r in rows:
    print(r['ticker'], r['year'], 'implied', r['implied_brent'], 'brent', r['brent_year'], 'gap', r['gap'], 'next yr vs SPY', r['excess_return_next_year'])

def rank(v):
    s = sorted(range(len(v)), key=lambda i: v[i]); rk = [0] * len(v)
    for k, i in enumerate(s): rk[i] = k
    return rk
g = [r['gap'] for r in done]; e = [r['excess_return_next_year'] for r in done]
rg, re_ = rank(g), rank(e); n = len(g)
rho = 1 - 6 * sum((x - y) ** 2 for x, y in zip(rg, re_)) / (n * (n * n - 1))
print(f'Spearman rank correlation, gap vs next-year excess return: {rho:.2f} (n={n})')
for lo, hi, lab in [(-999, -10, 'gap below -10'), (-10, 0, 'gap -10 to 0'), (0, 10, 'gap 0 to +10'), (10, 999, 'gap above +10')]:
    b_ = [r['excess_return_next_year'] for r in done if lo <= r['gap'] < hi]
    if b_:
        hits = sum(1 for x in b_ if x < 0)
        print(f'{lab}: n={len(b_)}, average next-year excess {sum(b_)/len(b_):.1f}%, median {sorted(b_)[len(b_)//2]:.1f}%, lagged SPY {hits} of {len(b_)}')

# Same thing over two and three years, in case a year is too short.
for h in (2, 3):
    pairs = []
    for r in rows:
        f0, f1 = f'{r["year"]+1}-02', f'{r["year"]+1+h}-02'
        if (r['ticker'], f1) in px:
            tk = r['ticker']
            ex = (px[(tk, f1)][0] / px[(tk, f0)][0]) / (px[('SPY', f1)][0] / px[('SPY', f0)][0]) - 1
            pairs.append((r['gap'], 100 * ex))
    a_, b_ = [p[0] for p in pairs], [p[1] for p in pairs]
    ra, rb = rank(a_), rank(b_); n = len(a_)
    rho = 1 - 6 * sum((x - y) ** 2 for x, y in zip(ra, rb)) / (n * (n * n - 1))
    hi = [p[1] for p in pairs if p[0] >= 10]; lo = [p[1] for p in pairs if p[0] < 0]
    print(f'{h}-year: Spearman {rho:.2f} (n={n}); gap >= +10 averaged {sum(hi)/len(hi):.1f}% vs SPY (n={len(hi)}), gap < 0 averaged {sum(lo)/len(lo):.1f}% (n={len(lo)})')

# The 2025 readings are still live: return from end-February 2026 to November 25.
for r in rows:
    if r['year'] == 2025:
        tk = r['ticker']
        ex = (px[(tk, '2026-11')][0] / px[(tk, '2026-02')][0]) / (px[('SPY', '2026-11')][0] / px[('SPY', '2026-02')][0]) - 1
        print(f'{tk} 2025 reading: gap {r["gap"]:+.1f}, since end-February 2026 vs SPY {100*ex:+.1f}%')
