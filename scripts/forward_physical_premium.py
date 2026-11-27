# What does the market expect the Dated-over-front-month premium to be, month by month?
# CME's Dated Brent (Platts) swap settles on the month's average Dated price; its Brent (ICE) calendar
# swap on the month's average ICE front-month price. The difference is the forward price of the same
# gap spot_vs_futures.py measures historically. CME shows about five trade dates of history, so I
# capture it going forward (capture_cme_swaps.js) to build the series.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
s = pd.read_csv(os.path.join(D, 'cme_dated_vs_front_month_swaps.csv'))
s['premium'] = s.dated_brent_platts_swap - s.brent_ice_calendar_swap
t = s.pivot(index='contract_month', columns='trade_date', values='premium')
order = ['NOV 26', 'DEC 26', 'JAN 27', 'FEB 27', 'MAR 27', 'APR 27', 'MAY 27']
print('Dated swap minus ICE calendar swap, $/bbl (forward Dated-over-front-month premium):')
print(t.loc[order].round(2).to_string())
last = s.trade_date.max(); x = s[s.trade_date == last].set_index('contract_month')
q4_dated = (123.93 + x.loc['NOV 26', 'dated_brent_platts_swap'] + x.loc['DEC 26', 'dated_brent_platts_swap']) / 3
q4_fut = (108.10 + x.loc['NOV 26', 'brent_ice_calendar_swap'] + x.loc['DEC 26', 'brent_ice_calendar_swap']) / 3
q4_fut_lag = (101.58 + 108.10 + x.loc['NOV 26', 'brent_ice_calendar_swap']) / 3
print('\nQ4 2026 benchmarks from October actuals (EIA Dated $123.93, ICE front month $108.10) and the %s swaps:' % last)
print('  Dated %.2f, front month %.2f, front month lagged one month %.2f; Q4 spot-future gap %+.2f' % (q4_dated, q4_fut, q4_fut_lag, q4_dated - q4_fut))
# Label check: EIA's series is "Europe Brent Spot Price FOB", not Platts Dated. The one month I can
# compare: CME's November Dated swap (mostly fixed by 25 Nov) against EIA's November average.
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent'])
nov = eia[(eia.date >= '2026-11-01')].brent.mean()
print('\nNovember 2026: EIA Brent spot average $%.2f (through %s) vs CME Dated swap $%.2f (25 Nov settlement): difference $%.2f'
      % (nov, eia.date.max().date(), x.loc['NOV 26', 'dated_brent_platts_swap'], nov - x.loc['NOV 26', 'dated_brent_platts_swap']))
