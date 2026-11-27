# How much of the Dated-minus-futures gap is just time? Dated Brent prices cargoes loading 10 days to a month
# ahead; the ICE front month prices a later delivery month. In a backwardated market the earlier barrel is worth
# more for that reason alone. There's no free history of the Brent second month, so the historical gap can't be
# split. CME's settlements do give the forward curve for the same dates, so the forward gap can be:
#   time effect ~ k x (calendar swap month M - calendar swap month M+1), with k between 1.0 and 1.5 months of
#   time difference (my assumption; it depends on loading windows and the futures roll).
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
c = pd.read_csv(os.path.join(D, 'cme_dated_vs_front_month_swaps.csv'))
order = lambda m: pd.to_datetime('01 ' + m, format='%d %b %y')
c['m'] = c.contract_month.map(order)
for d, g in c.groupby('trade_date'):
    g = g[g.m > pd.to_datetime(d).to_period('M').to_timestamp()].sort_values('m').reset_index(drop=True)   # skip the month already pricing
    print('Trade date', d)
    for i in range(len(g) - 1):
        if i > 5: break
        gap = g.dated_brent_platts_swap[i] - g.brent_ice_calendar_swap[i]; spr = g.brent_ice_calendar_swap[i] - g.brent_ice_calendar_swap[i + 1]
        lo, hi = 1.0 * spr, 1.5 * spr
        print('  %s: Dated minus calendar %+.2f | one-month calendar spread %+.2f | time effect %+.2f to %+.2f | left for physical %+.2f to %+.2f'
              % (g.contract_month[i], gap, spr, lo, hi, gap - hi, gap - lo))

print('\nSummary for the last trade date: share of the Dated-minus-futures gap that is time, k = 1.0 to 1.5')
g = c[c.trade_date == c.trade_date.max()]; g = g[g.m > pd.to_datetime(g.trade_date.iloc[0]).to_period('M').to_timestamp()].sort_values('m').reset_index(drop=True)
for i in range(min(5, len(g) - 1)):
    gap = g.dated_brent_platts_swap[i] - g.brent_ice_calendar_swap[i]; spr = g.brent_ice_calendar_swap[i] - g.brent_ice_calendar_swap[i + 1]
    print('  %s: %.0f%% to %.0f%%' % (g.contract_month[i], 100 * spr / gap, 100 * 1.5 * spr / gap))
