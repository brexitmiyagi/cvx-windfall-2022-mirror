# Is the 2022 comparison a cherry-picked date? Redo it on nine-month average prices, add Exxon,
# and ask what someone who paid the 2022 average price actually got once the windfall ended.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
px = pd.read_csv(os.path.join(HERE, '..', 'data', 'sa_price_points.csv')).set_index(['ticker', 'label']).value
x = pd.read_csv(os.path.join(HERE, '..', 'data', 'sec_xbrl_cash_flows.csv'))
def v(c, e, s=None):
    r = x[(x.concept == c) & (x.end == e)]
    if s: r = r[r.start == s]
    return float(r.usd.iloc[0])
cvx = {}
for y in (2022, 2026):
    f = (v('NetCashProvidedByUsedInOperatingActivities', f'{y}-09-30', f'{y}-01-01') - v('PaymentsToAcquireProductiveAssets', f'{y}-09-30', f'{y}-01-01'))
    cvx[y] = f / v('EntityCommonStockSharesOutstanding', f'{y}-09-30') * 4/3      # annualised FCF per share
xo = pd.read_csv(os.path.join(HERE, '..', 'data', 'peer_xom_cash_flows.csv')).set_index('period')
xom = {y: (xo.loc[f'9M {y}', 'cffo_musd'] - xo.loc[f'9M {y}', 'ppe_additions_musd']) / xo.loc[f'9M {y}', 'shares_end_m'] * 4/3 for y in (2022, 2026)}
print('Price / annualised 9M free cash flow per share')
for t, d in (('CVX', cvx), ('XOM', xom)):
    a22, a26 = px[(t, 'avg Jan-Sep 2022')]/d[2022], px[(t, 'avg Jan-Sep 2026')]/d[2026]
    now = px[(t, 'close 2026-11-25')]/d[2026]
    print(f'{t}: FCF/share annualised 2022 ${d[2022]:.2f}, 2026 ${d[2026]:.2f} ({100*(d[2026]/d[2022]-1):+.1f}%); '
          f'on Jan-Sep average prices {a22:.1f}x -> {a26:.1f}x ({100*(a26/a22-1):+.0f}%); on 30 Sep closes '
          f"{px[(t,'close 2022-09-30')]/d[2022]:.1f}x -> {px[(t,'close 2026-09-30')]/d[2026]:.1f}x; on 25 Nov {now:.1f}x")
for p in ('9M 2022', '9M 2026'):
    r = xo.loc[p]; print(f'XOM {p}: payout {100*(r.buybacks_musd+r.dividends_musd)/r.cffo_musd:.1f}% of CFFO, capex ${r.ppe_additions_musd/1000:.2f}bn')
# what 2022 buyers got: 2022 average price, 2022 average diluted shares (adj earnings 36,542 / adj EPS 18.83), 2023 actual FCF
sh22 = 36542/18.83
f23 = (v('NetCashProvidedByUsedInOperatingActivities', '2023-12-31', '2023-01-01') - v('PaymentsToAcquireProductiveAssets', '2023-12-31', '2023-01-01'))/1e9
mcap22 = px[('CVX', 'avg 2022')]*sh22/1000
print(f'2022 buyer at the average ${px[("CVX","avg 2022")]:.2f} (${mcap22:.1f}bn) got 2023 FCF of ${f23:.2f}bn: {100*f23/mcap22:.1f}% yield')
# Same comparison on operating cash flow (before capex), so higher reinvestment isn't counted against the company
cf = {('CVX',2022): (37104e6, 1933.6386e6), ('CVX',2026): (41161e6, 1965.4217e6),
      ('XOM',2022): (59176e6, 4118.29e6), ('XOM',2026): (57910e6, 4079.22e6)}
print('\nPrice / annualised 9M operating cash flow per share (Jan-Sep average prices; 25 Nov close)')
for t in ('CVX', 'XOM'):
    a = {y: cf[(t,y)][0]/cf[(t,y)][1]*4/3 for y in (2022, 2026)}
    m22, m26 = px[(t,'avg Jan-Sep 2022')]/a[2022], px[(t,'avg Jan-Sep 2026')]/a[2026]
    print(f'{t}: CFFO/share ${a[2022]:.2f} -> ${a[2026]:.2f}; {m22:.2f}x -> {m26:.2f}x ({100*(m26/m22-1):+.0f}%); 25 Nov {px[(t,"close 2026-11-25")]/a[2026]:.2f}x')
print('(same January-September window both years, so seasonality is the same on both sides of the ratio)')
# What the rise in rates alone should have done to a cash-flow multiple: 1/(r-g) with r-g = 5.9% today
d10 = 5.29 - 3.83
print(f'10y up {d10:.2f} points Sep-22 to Sep-26: at r-g 5.90% the fair multiple is {1/0.059:.1f}x; {d10:.2f} points lower it would be {1/(0.059-d10/100):.1f}x, so rates alone justify a {100*(1-(0.059-d10/100)/0.059):.0f}% lower multiple today')
