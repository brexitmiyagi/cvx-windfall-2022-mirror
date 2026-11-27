# The war hedge in Chevron, priced against a Brent call spread a PM could actually buy.
# 1) Chevron's oil sensitivity this year: weekly total returns regressed on weekly EIA Brent
#    returns, 2026 to 25 Nov, turned into dollars per share per $1 of Brent at today's levels.
# 2) The hedge a holder is paying for in the share price: price minus fair value at the pre-war beta (hedge_premium.py),
#    a one-off amount that goes when the regime goes.
# 3) The same protection bought outright: a December 2027 Brent 85/110 call spread
#    (CME Brent options, 25 Nov settlements: 85 call $7.22, 110 call $2.48), sized so that
#    between $85 and $110 it pays what Chevron's share would gain per $1 of Brent.
# 4) Oil barrels only: Chevron's 2026 liquids production (10-Q volumes), not oil equivalent.
import os, sys, io, contextlib, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
c = pd.read_csv(os.path.join(D, 'cvx_weekly_2026.csv'), parse_dates=['date']).set_index('date').cvx_total_return_close
b = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
bw = b.reindex(c.index, method='ffill')
# the last row (25 Nov) has no EIA print yet; EIA's last is 24 Nov, which ffill uses
# Size on the ICE front-month future, because the hedge is an option on a future. EIA spot shown
# as a check.
PX = 210.95
f = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_daily_2026.csv'), parse_dates=['date']).set_index('date').co1_close
def fit(series, label):
    w = series.reindex(c.index, method='ffill'); rs = w.pct_change().dropna(); rcs = c.pct_change().loc[rs.index]
    e = np.cov(rcs, rs)[0, 1] / np.var(rs, ddof=1); rho = rcs.corr(rs); n = len(rs)
    se = e * np.sqrt((1 - rho ** 2) / (rho ** 2 * (n - 2))); lvl = float(w.iloc[-1])
    print('2026 weekly, %s: Chevron moves %.2f%% per 1%% of Brent (correlation %.2f, r2 %.2f, %d weeks), standard error %.3f; '
          'at $%.2f and Brent $%.2f that is $%.2f a share per $1, 95%% range $%.2f to $%.2f'
          % (label, e, rho, rho ** 2, n, se, PX, lvl, e * PX / lvl, (e - 1.96 * se) * PX / lvl, (e + 1.96 * se) * PX / lvl))
    return e * PX / lvl
per_dollar = fit(f, 'ICE front-month future')
fit(bw, 'EIA spot (check)')
opt = pd.read_csv(os.path.join(D, 'cme_brent_options_dec2027_2026_11_25.csv'))
call = lambda k: float(opt[(opt.strike == k) & (opt.type == 'Call')].settle.iloc[0])
spread = call(85) - call(110)
cost = per_dollar * spread
print('Dec 2027 Brent 85/110 call spread: $%.2f a barrel; sized at %.2f barrels per share it costs $%.2f a share and pays up to $%.2f a share'
      % (spread, per_dollar, cost, per_dollar * 25))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
PREM = 210.95 - m.dcf(m.STRIP, m.CRACK, r=(4.85 + 0.53 * 4.41) / 100)
print('premium in the share price $%.2f, %.1f times the call spread' % (PREM, PREM / cost))
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
liq = v[v.quarter.isin(['2026Q1', '2026Q2', '2026Q3'])][['us_liq_kbd', 'intl_liq_kbd']].sum(axis=1).mean()
bbl_share = liq * 1000 * 365 / 1965.42e6
print('oil only: Chevron produced %.0f thousand barrels a day of liquids in 2026, %.3f barrels a share a year; a year of the 85/110 spread on all of it costs $%.2f a share'
      % (liq, bbl_share, bbl_share * spread))
print('the premium buys %.1f years of that' % (PREM / (bbl_share * spread)))

# Relative-value sizing: dollars of an equal-weight European basket (Shell, TotalEnergies, BP)
# per $1 of Chevron so the pair carries the same cash sensitivity to Brent (annual operating cash
# per $1 Brent over market cap, slopes from peer_table.py's 2015-2025 fits).
pt = pd.read_csv(os.path.join(HERE, '..', 'results', 'peer_table.csv')).set_index('ticker')
sens = (pt.slope_bn_per_dollar / pt.mcap_bn)
eu = sens[['SHEL', 'TTE', 'BP']].mean()
print('cash sensitivity to $1 Brent per $1 of market cap: Chevron %.3f%%, European basket %.3f%%; oil-neutral pair: $%.2f of the basket per $1 of Chevron'
      % (100 * sens['CVX'], 100 * eu, sens['CVX'] / eu))
