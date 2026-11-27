# What are holders paying for the war hedge, and what would the same money buy in options?
# Premium = price minus fair value at the curve with the pre-war beta (2023-2025 weekly beta 0.53,
# beta_robustness_weekly_daily.csv), same cash model. Then compare with at-the-money calls on
# the December 2027 future (WTI LO, strike $72 vs future $72.06, settle $9.17 on 25 Nov 2026),
# per barrel of Chevron's oil-equivalent production (3.97m boe/d, 10-Q, 9M 2026).
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
PX, SH = 210.95, 1965.42
beta_pre = 0.53
r = (4.85 + beta_pre * 4.41) / 100
fv = m.dcf(m.STRIP, m.CRACK, r=r)
prem = PX - fv
print('pre-war beta %.2f -> cost of equity %.2f%%, fair value at the curve $%.2f; premium over it $%.2f a share, $%.1fbn' % (beta_pre, 100 * r, fv, prem, prem * SH / 1000))
CALL, PROD = 9.17, 3.97e6 * 365
per_share_bbl = PROD / (SH * 1e6)
cost_year = per_share_bbl * CALL
print('one year of at-the-money calls on all of Chevron\'s production: %.3f boe a share x $%.2f = $%.2f a share' % (per_share_bbl, CALL, cost_year))
print('the premium buys that cover for %.1f years' % (prem / cost_year))
fv_house = m.dcf(m.STRIP, m.CRACK, r=(4.85 + 0.642 * 4.41) / 100)
print('at my house rate the premium is $%.2f, %.1f years of cover' % (PX - fv_house, (PX - fv_house) / cost_year))
