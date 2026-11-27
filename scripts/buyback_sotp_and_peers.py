# Three things a desk asks a SELL to answer: is the buyback funded at the strip, what are the parts
# worth, and is Chevron expensive against its peers or is the whole group?
import os, sys, io, contextlib
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
R = 0.07
NET_DEBT, TOTAL_DEBT = 20.730, 33.534     # $bn, 30 Sep 2026, Chevron Q3 2026 release, Attachment 2
BUYBACK_Q4 = (2.5, 3.0)                   # $bn, Chevron's Q4 2026 guidance, Q3 2026 10-Q
div = m.DIV * m.SH / 1000
print('1) BUYBACK COVER AT THE STRIP (my free cash = operating cash before working capital less capex; spot fit)')
print('   dividend $%.2fbn a year ($%.2f x %.1fm shares); Q4 buyback guidance $%.1f-%.1fbn, $%.0f-%.0fbn annualised'
      % (div, m.DIV, m.SH, *BUYBACK_Q4, 4 * BUYBACK_Q4[0], 4 * BUYBACK_Q4[1]))
for y in m.YEARS:
    f = m.fcf(y, m.STRIP[y], m.CRACK[y])
    print('   %d: Brent $%.2f, crack $%.2f, free cash $%.1fbn, after the dividend $%.1fbn -> covers %s of a $10-12bn buyback'
          % (y, m.STRIP[y], m.CRACK[y], f, f - div, '%.0f-%.0f%%' % (100 * (f - div) / 12, 100 * (f - div) / 10)))
print('   net debt $%.1fbn (total debt $%.1fbn) at 30 Sep 2026; operating lease payments are already inside operating cash'
      % (NET_DEBT, TOTAL_DEBT))
print('   the DCF discounts cash after interest, so it is an equity value; net debt is not subtracted again')

print('\n2) SUM OF THE PARTS at the strip, %.1f%% (a split of the cash fit, not segment accounts)' % (100 * R))
def piece(which):
    pv = sum(m.parts(y, m.STRIP[y], m.CRACK[y])[which] / (1 + R) ** (i + 1) for i, y in enumerate(m.YEARS))
    last = m.parts(2030, m.STRIP[2030], m.CRACK[2030])[which]
    return (pv + last * (1 + m.G) / (R - m.G) / (1 + R) ** 4) / m.SH * 1000
up, dn = piece(0), piece(1)
tco = 2.309 / 3 * 4
print('   upstream and corporate $%.2f, downstream and chemicals $%.2f, total $%.2f a share' % (up, dn, up + dn))
print('   inside upstream: Chevron\'s half of TCO earned $%.2fbn annualised in 9M 2026; Guyana (30%% of Stabroek) is in the post-Hess term and the 2.5%% growth' % tco)

print('\n3) AGAINST PEERS (my six-major ruler: run-rate operating cash before working capital, replacement cost for the Europeans)')
g = pd.read_csv(os.path.join(HERE, '..', 'results', 'atlantic_gap.csv'))
g = g[['ticker', 'implied_house', 'implied_cost_of_equity_at_curve']].sort_values('implied_cost_of_equity_at_curve')
for r in g.itertuples():
    print('   %-5s flat Brent the price needs %.2f, cost of equity the price implies at the curve %.2f%%' % (r.ticker, r.implied_house, r.implied_cost_of_equity_at_curve))
us = g[g.ticker.isin(['CVX', 'XOM', 'COP'])]
print('   Chevron ranks %d of 3 US majors on implied cost of equity (higher = cheaper) and %d of 6 overall'
      % (int((us.implied_cost_of_equity_at_curve >= float(g[g.ticker == 'CVX'].implied_cost_of_equity_at_curve.iloc[0])).sum()),
         int((g.implied_cost_of_equity_at_curve >= float(g[g.ticker == 'CVX'].implied_cost_of_equity_at_curve.iloc[0])).sum())))
