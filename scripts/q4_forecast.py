# Q4 2026 adjusted EPS from the quarterly fit: EIA daily Brent and NY Harbor products through 24 Nov,
# the rest of the quarter held at the 24 Nov spot levels. Excludes timing effects (can't forecast them).
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
co = pd.read_csv(os.path.join(HERE,'..','results','earnings_coefs.csv'), index_col=0).iloc[:,0]
d = pd.read_csv(os.path.join(HERE,'..','data','eia_daily_brent_wti_nyh.csv'), parse_dates=['date'])
d = d[d.date >= '2026-10-01'].dropna(subset=['DCOILBRENTEU','DGASNYH','DDFUELNYH','DCOILWTICO'])
d['crack'] = (d.DGASNYH*42 + d.DDFUELNYH*42)/2 - d.DCOILWTICO
last = d.iloc[-1]
rest = pd.bdate_range(last.date + pd.Timedelta(days=1), '2026-12-31')
rest = [x for x in rest if x.strftime('%m-%d') not in ('11-26','12-25')]   # US holidays
n = len(d) + len(rest)
brent = (d.DCOILBRENTEU.sum() + len(rest)*last.DCOILBRENTEU)/n
crack = (d.crack.sum() + len(rest)*last.crack)/n
q = co['const'] + co['brent']*brent + co['crack']*crack + co['hess']
diluted = 1955.0   # approx Q4 diluted shares: 1,965m at 30 Sep less ~13m bought in Q4 (guide $2.5-3.0bn at ~$210)
fit = pd.read_csv(os.path.join(HERE,'..','results','earnings_fit.csv'))
sd = np.sqrt(((fit.adj_x-fit.fit)**2).sum()/(len(fit)-4))
print('days actual %d, assumed %d; Q4 Brent %.2f, NY 2-1-1 %.2f' % (len(d), len(rest), brent, crack))
print('Q4 adjusted earnings ex-timing $%.0fm -> EPS $%.2f; 1 sd range $%.2f to $%.2f' % (q, q/diluted, (q-sd)/diluted, (q+sd)/diluted))
