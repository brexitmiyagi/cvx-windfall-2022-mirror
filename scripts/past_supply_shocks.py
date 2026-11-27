# Has this happened before, and what happened when the shock faded?
# Rule, set before looking at outcomes: a "war-hedge" month is one where Brent is up more than 30%
# on a year earlier AND the 12-month correlation between SPY and Brent monthly returns is below zero
# (oil up, stocks down). Contiguous months (gaps under 6 months) form one episode. The episode's
# oil peak is the highest monthly average Brent inside it. Then, from that peak:
#   Brent over the next 12 months
#   Chevron and Exxon total return against SPY over the next 12 months (and 24)
#   Chevron's beta in the 24 months before the peak against the 24 months after
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
px = pd.read_csv(os.path.join(D, 'sa_month_end_total_return_us_majors.csv')).pivot(index='month', columns='ticker', values='total_return_close')
br = pd.read_csv(os.path.join(D, 'eia_brent_monthly.csv')).set_index('month')
r = px.pct_change()
r['BRENT'] = br.brent_last.pct_change().reindex(r.index)
df = pd.DataFrame(index=r.index)
df['brent_yoy'] = br.brent_avg.pct_change(12).reindex(df.index)
df['corr12'] = r.SPY.rolling(12).corr(r.BRENT)
flag = (df.brent_yoy > 0.30) & (df.corr12 < 0)
months = list(df.index[flag])
eps, cur = [], []
for m in months:
    if cur and (pd.Period(m) - pd.Period(cur[-1])).n > 6:
        eps.append(cur); cur = []
    cur.append(m)
if cur: eps.append(cur)
def beta(a, b): return np.cov(a, b)[0, 1] / np.var(b, ddof=1)
idx = list(px.index)
out = []
for e in eps:
    lo = idx.index(e[0]); hi = idx.index(e[-1])
    window = idx[max(lo - 6, 0): hi + 1]
    peak = br.brent_avg.reindex(window).idxmax()
    i = idx.index(peak)
    row = dict(episode=f'{e[0]} to {e[-1]}', flagged_months=len(e), oil_peak=peak, brent_at_peak=round(br.brent_avg[peak], 2))
    for h in (12, 24):
        if i + h < len(idx):
            j = idx[i + h]
            row[f'brent_{h}m_pct'] = round(100 * (br.brent_avg[j] / br.brent_avg[peak] - 1), 1)
            row[f'spy_{h}m_pct'] = round(100 * (px.loc[j, 'SPY'] / px.loc[peak, 'SPY'] - 1), 1)
            for tk in ('CVX', 'XOM'):
                row[f'{tk.lower()}_vs_spy_{h}m'] = round(100 * ((px.loc[j, tk] / px.loc[peak, tk]) / (px.loc[j, 'SPY'] / px.loc[peak, 'SPY']) - 1), 1)
    b0 = r.iloc[max(i - 23, 1): i + 1]; b1 = r.iloc[i + 1: i + 25]
    row['cvx_beta_24m_before'] = round(beta(b0.CVX, b0.SPY), 2)
    row['cvx_beta_24m_after'] = round(beta(b1.CVX, b1.SPY), 2) if len(b1) >= 12 else None
    row['months_after'] = len(b1)
    out.append(row)
o = pd.DataFrame(out)
o.to_csv(os.path.join(HERE, '..', 'results', 'past_supply_shocks.csv'), index=False)
pd.set_option('display.width', 250)
print(o.to_string(index=False))

# Split by what the market did next: a fade with stocks rising (risk-on) vs stocks falling.
done = o.dropna(subset=['cvx_vs_spy_12m'])
for lab, g in [('stocks up over the next 12 months', done[done.spy_12m_pct > 0]), ('stocks down', done[done.spy_12m_pct <= 0])]:
    print('%s: %d episodes (%s); Chevron vs SPY 12m average %+.1f%%, Exxon %+.1f%%; Brent %+.1f%%; Chevron beta before %.2f, after %.2f'
          % (lab, len(g), ', '.join(g.oil_peak), g.cvx_vs_spy_12m.mean(), g.xom_vs_spy_12m.mean(), g.brent_12m_pct.mean(), g.cvx_beta_24m_before.mean(), g.cvx_beta_24m_after.mean()))
print('lowest 24-month Chevron beta at any past peak: %.2f; now: %.2f' % (done.cvx_beta_24m_before.min(), o.cvx_beta_24m_before.iloc[-1]))
