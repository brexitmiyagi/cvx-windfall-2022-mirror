# The other side of the transfer. If refiners buying Dated-linked crude absorbed the premium, European
# refining margins should have been squeezed in the quarters the gap was widest. TotalEnergies'
# European Refining Margin Marker (ERM) against the EIA-spot-minus-front-month gap and the NY Harbor
# 2-1-1 crack (a US margin on WTI, which barely had a spot premium).
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
qm = lambda s, q: float(s[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean())
e = pd.read_csv(os.path.join(D, 'tte_european_refining_margin_marker.csv'))
s = pd.read_csv(os.path.join(D, 'chevron_quarterly_segments.csv')).set_index('q')
print('quarter  gap   ERM   NY 2-1-1')
for r in e.itertuples():
    print('%s  %+5.2f  %5.1f  %6.2f' % (r.quarter, qm(spot, r.quarter) - qm(fut, r.quarter), r.erm_usd_bbl, s.loc[r.quarter, 'ny211']))
print('European margins rose with the gap rather than falling: refiners passed the premium (and more) on to product buyers.')
