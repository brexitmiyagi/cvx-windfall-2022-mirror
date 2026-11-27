# Stress tests on the earnings fit, because 15 quarters is not a lot:
#  1. fit on 2023-2025 only (no 2026 high-price quarters, no timing adjustment needed) and predict 2026 out of sample
#  2. swap the NY Harbor crack for the Gulf Coast 2-1-1 (Chevron's refineries are Gulf and West Coast)
#  3. leave-one-out errors
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, '..', 'data', 'chevron_quarterly_segments.csv')).dropna(subset=['adj']).copy()
timing = {'2026Q1': -2940.0, '2026Q2': 1540.0, '2026Q3': -1580.0}
d['y'] = d.adj - d.q.map(timing).fillna(0)
d['hess'] = (d.q >= '2025Q3').astype(int)
def fit(df, crack):
    X = np.column_stack([np.ones(len(df)), df.brent, df[crack], df.hess]); co, *_ = np.linalg.lstsq(X, df.y, rcond=None); return co
def pred(co, df, crack): return co[0] + co[1]*df.brent + co[2]*df[crack] + co[3]*df.hess
tr, te = d[d.q < '2026Q1'], d[d.q >= '2026Q1']
co = fit(tr, 'ny211')
print('1) fit on 2023-25 only: $%.0fm/yr per $1 Brent, $%.0fm per $1 crack' % (4*co[1], 4*co[2]))
for _, r in te.iterrows():
    p = pred(co, r.to_frame().T, 'ny211').iloc[0]
    print('   %s actual ex-timing $%.0fm, predicted $%.0fm, miss %+.0f%%' % (r.q, r.y, p, 100*(p/r.y-1)))
full_ny, full_gc = fit(d, 'ny211'), fit(d, 'gc211')
for nm, c in (('NY 2-1-1', full_ny), ('Gulf Coast 2-1-1', full_gc)):
    res = d.y - pred(c, d, 'ny211' if nm.startswith('NY') else 'gc211'); r2 = 1 - (res**2).sum()/((d.y-d.y.mean())**2).sum()
    print('2) full fit with %s: $%.0fm per $1 Brent, $%.0fm per $1 crack, r2 %.2f' % (nm, 4*c[1], 4*c[2], r2))
errs = []
for i in range(len(d)):
    c = fit(d.drop(d.index[i]), 'ny211'); errs.append(d.y.iloc[i] - pred(c, d.iloc[[i]], 'ny211').iloc[0])
print('3) leave-one-out: mean absolute miss $%.0fm a quarter, worst $%.0fm' % (np.mean(np.abs(errs)), np.max(np.abs(errs))))
# 2028 EPS at the strip under the Gulf crack fit; Gulf strip assumed = NY strip less the 2023-26 average NY-Gulf gap
gap = (d.ny211 - d.gc211).mean()
sh = 1965.42*0.973**2
e = 4*(full_gc[0] + full_gc[1]*73.89 + full_gc[2]*(35.25-gap) + full_gc[3])/sh
print('   2028 EPS at the strip with the Gulf fit (Gulf crack = NY less %.2f avg gap): $%.2f' % (gap, e))
print('note: the Q2 2026 release text said about $1.4bn of favourable timing; the Q3 release table shows $1,540m for Q2, which I use')
# The 2028 strip ($73.89 Brent, $35.25 crack) sits inside the 2023-25 price range, so the 2023-25-only fit is a fair check
for lab, B, C, s in (('2027', 83.58, 44.75, 1965.42*0.973), ('2028', 73.89, 35.25, 1965.42*0.973**2)):
    print('   %s EPS at the strip, 2023-25-only fit: $%.2f (full fit: see earnings_model.py)' % (lab, 4*(co[0]+co[1]*B+co[2]*C+co[3])/s))
