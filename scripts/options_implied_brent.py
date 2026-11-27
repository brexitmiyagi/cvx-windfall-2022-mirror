# What the options market says about oil in a year and in two years, instead of my guesses.
# CME WTI options (LO) on the December 2027 and December 2028 futures, settlements of 25 Nov 2026.
# CME's Brent options settle on only a handful of strikes that far out, so I read the shape
# from WTI and move it onto Brent with the futures spread (Dec 27 Brent $77.13 vs WTI $72.06,
# Dec 28 $72.12 vs $67.68). These are risk-neutral odds: they include whatever premium people
# pay to insure against a crash, so they lean a bit to the downside compared with real-world odds.
import os, math, csv
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
opt = [r for r in csv.DictReader(open(os.path.join(D, 'cme_wti_options_settlements_2026_11_25.csv')))]
fut = {r['contract']: float(r['settle']) for r in csv.DictReader(open(os.path.join(D, 'cme_futures_settlements_2026_11_25.csv')))}
# expiry about 17 Nov 2027 and 15 Nov 2028; discount at the 1- and 2-year Treasury on 25 Nov (4.56%, 4.61%)
SET = {'LOZ27': (fut['WTI Dec 2027'], 357 / 365, 0.0456, fut['Brent Dec 2027'] - fut['WTI Dec 2027']),
       'LOZ28': (fut['WTI Dec 2028'], 721 / 365, 0.0461, fut['Brent Dec 2028'] - fut['WTI Dec 2028'])}
N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))

def black(F, K, T, df, vol, call):
    s = vol * math.sqrt(T); d1 = (math.log(F / K) + s * s / 2) / s; d2 = d1 - s
    return df * (F * N(d1) - K * N(d2)) if call else df * (K * N(-d2) - F * N(-d1))

def ivol(F, K, T, df, price, call):
    lo, hi = 0.01, 3.0
    for _ in range(100):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if black(F, K, T, df, m, call) < price else (lo, m)
    return m

out = {}
for c, (F, T, r, spread) in SET.items():
    df = math.exp(-r * T)
    pts = []
    for o in opt:
        if o['contract'] != c: continue
        K, call, p = float(o['strike']), o['type'] == 'Call', float(o['settle'])
        if (call and K >= F * 0.97) or (not call and K <= F * 1.03):   # out of the money only
            intrinsic = df * max((F - K) if call else (K - F), 0)
            if p > intrinsic + 0.02:
                pts.append((math.log(K / F), ivol(F, K, T, df, p, call)))
    x = np.array([a for a, b in pts]); y = np.array([b for a, b in pts])
    w = np.exp(-2 * x * x)                                   # weight the middle of the smile more
    coef = np.polyfit(x, y, 3, w=w)
    vol = lambda K: float(np.polyval(coef, math.log(K / F)))
    atm = vol(F)
    # risk-neutral CDF from the smile: P(S < K) = d(put)/dK / df, numerically
    def cdf(K, h=0.25):
        pu = lambda k: black(F, k, T, df, max(vol(k), 0.05), False)
        return min(max((pu(K + h) - pu(K - h)) / (2 * h) / df, 0.0), 1.0)
    out[c] = dict(F=F, T=T, spread=spread, atm=atm, cdf=cdf, n=len(pts))
    print(f'{c}: WTI future ${F:.2f}, {len(pts)} out-of-the-money settlements, at-the-money implied vol {100*atm:.1f}%, Brent-WTI spread ${spread:.2f}')
    for brent in (50, 55, 60, 65, 70, 75, 80, 85, 90, 100, 110):
        p = cdf(brent - spread)
        print(f'   P(Brent below ${brent}) = {100*p:.1f}%')

# Bucket probabilities for December 2028 Brent, used for the scenario weights
c = out['LOZ28']; cd = lambda b: c['cdf'](b - c['spread'])
edges = [0, 62.5, 80, 1e9]
labels = ['bear (under $62.50)', 'middle ($62.50 to $80)', 'bull (over $80)']
probs = [cd(edges[1]), cd(edges[2]) - cd(edges[1]), 1 - cd(edges[2])]
with open(os.path.join(HERE, '..', 'results', 'options_implied_buckets.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh); wr.writerow(['bucket', 'probability'])
    for l, p in zip(labels, probs):
        wr.writerow([l, round(p, 4)]); print(f'Dec 2028 Brent {l}: {100*p:.1f}%')
# a fine grid for the target integral
grid = np.arange(30.0, 160.01, 1.0)
cdfs = [cd(b) for b in grid]
with open(os.path.join(HERE, '..', 'results', 'options_implied_cdf_dec2028.csv'), 'w', newline='') as fh:
    wr = csv.writer(fh); wr.writerow(['brent', 'cdf'])
    for b, p in zip(grid, cdfs): wr.writerow([b, round(p, 5)])
mean = sum((grid[i] + 0.5) * (cdfs[i + 1] - cdfs[i]) for i in range(len(grid) - 1)) + grid[0] * cdfs[0]
print(f'mean of the Dec 2028 Brent distribution from the grid: ${mean:.2f} (futures ${fut["Brent Dec 2028"]:.2f})')
print('Dec 2028 Brent above $80: %.1f%%, above $100: %.1f%%' % (100 * (1 - cd(80)), 100 * (1 - cd(100))))
