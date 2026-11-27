# How Chevron traded around its December capital budget announcements.
# Two-day window, close the day before to close the day after, because some releases come
# after the bell. Total-return closes from Seeking Alpha; returns in data/capex_budget_day_returns.csv.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, '..', 'data', 'capex_budget_day_returns.csv'))
d['vs_xle'] = d.cvx_pct - d.xle_pct
print(d[['budget_for', 'announced', 'cvx_pct', 'xle_pct', 'vs_xle']].to_string(index=False))
print('average move vs XLE %.2f points, average size %.2f points, biggest %.2f' % (d.vs_xle.mean(), d.vs_xle.abs().mean(), d.vs_xle.abs().max()))
