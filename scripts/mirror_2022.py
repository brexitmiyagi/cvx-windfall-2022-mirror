# The 2022 mirror: Chevron's first nine months of 2022 against the first nine months of 2026,
# straight from the SEC XBRL cash flow tags, plus four years of payout ratios.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
x = pd.read_csv(os.path.join(HERE, '..', 'data', 'sec_xbrl_cash_flows.csv'))
def v(concept, end, start=None):
    r = x[(x.concept == concept) & (x.end == end)]
    if start: r = r[r.start == start]
    return float(r.usd.iloc[0])
CF, CAPEX, BB, DIV = ('NetCashProvidedByUsedInOperatingActivities', 'PaymentsToAcquireProductiveAssets',
                      'PaymentsForRepurchaseOfCommonStock', 'PaymentsOfDividendsCommonStock')
px = pd.read_csv(os.path.join(HERE, '..', 'data', 'sa_month_end_closes_cvx_spy.csv'), index_col=0)
brent = pd.read_csv(os.path.join(HERE, '..', 'data', 'eia_brent_daily.csv'), names=['d', 'b'], skiprows=1, na_values='.', parse_dates=['d'])
def yld(path, date):
    t = pd.read_csv(os.path.join(HERE, '..', 'data', path)); return float(t[t.Date == date]['10 Yr'].iloc[0])
print('Nine months to 30 Sep          2022        2026')
for y in (2022, 2026):
    end = f'{y}-09-30'; s = f'{y}-01-01'
    cf, cx = v(CF, end, s)/1e9, v(CAPEX, end, s)/1e9
    sh = v('EntityCommonStockSharesOutstanding', end)/1e6
    b = brent[(brent.d >= s) & (brent.d <= end)].b.mean()
    p = px.loc[end, 'cvx']
    ten = yld(f'treasury_par_yields_{y}.csv', f'09/30/{y}')
    print(f'{y}: CFFO ${cf:.2f}bn, capex ${cx:.2f}bn, FCF ${cf-cx:.2f}bn, shares {sh:.1f}m, FCF/share ${(cf-cx)/sh*1000:.2f}, '
          f'Brent avg ${b:.2f}, close 30 Sep ${p:.2f}, price/annualised FCF per share {p/((cf-cx)/sh*1000*4/3):.1f}x, 10y {ten:.2f}%')
print('\nFull years: shareholder payouts as a share of operating cash flow')
for y in (2022, 2023, 2024, 2025):
    s, e = f'{y}-01-01', f'{y}-12-31'
    cf, cx, bb, dv = (v(k, e, s)/1e9 for k in (CF, CAPEX, BB, DIV))
    b = brent[(brent.d >= s) & (brent.d <= e)].b.mean()
    print(f'{y}: CFFO ${cf:.2f}bn, FCF ${cf-cx:.2f}bn, buybacks ${bb:.2f}bn, dividends ${dv:.2f}bn, payout {100*(bb+dv)/cf:.1f}% of CFFO, Brent ${b:.2f}')
cf, bb, dv = (v(k, '2026-09-30', '2026-01-01')/1e9 for k in (CF, BB, DIV))
print(f'2026 9M: CFFO ${cf:.2f}bn, buybacks ${bb:.2f}bn, dividends ${dv:.2f}bn, payout {100*(bb+dv)/cf:.1f}% of CFFO')
q3 = (v(CF,'2026-09-30','2026-01-01')-v(CF,'2026-06-30','2026-01-01'), v(BB,'2026-09-30','2026-01-01')-v(BB,'2026-06-30','2026-01-01'), v(DIV,'2026-09-30','2026-01-01')-v(DIV,'2026-06-30','2026-01-01'))
print(f'2026 Q3 alone: CFFO ${q3[0]/1e9:.2f}bn, buybacks ${q3[1]/1e9:.2f}bn, dividends ${q3[2]/1e9:.2f}bn, payout {100*(q3[1]+q3[2])/q3[0]:.1f}%')
print(f"\nWhat came after 2022: close 30 Dec 2022 ${px.loc['2022-12-30','cvx']:.2f}, 29 Dec 2023 ${px.loc['2023-12-29','cvx']:.2f}")
print('\nFree cash flow yield on the same definition (CFFO less capex), avg SA closes, shares = adjusted earnings / adjusted EPS:')
for y, adj, eps, avgpx in [(2023, 24693, 13.13, 160.15), (2024, 18256, 10.05, 153.07), (2025, 13521, 7.29, 151.17)]:
    s, e = f'{y}-01-01', f'{y}-12-31'
    f_ = (v(CF, e, s) - v(CAPEX, e, s))/1e9; sh = adj/eps
    print(f'{y}: FCF ${f_:.2f}bn / ({sh:.0f}m x ${avgpx}) = {100*f_/(sh*avgpx/1000):.1f}%')
print('\nShare prices on capital allocation:')
print('2023 program to 30 Sep 2026: $46.5bn for 294m shares = $%.2f a share (10-Q)' % (46.5e9/294e6))
print('Q3 2026 buybacks: $2.5bn for 12.9m shares = $%.2f a share (10-Q)' % (2.5e9/12.9e6))
print('Hess closing 18 Jul 2025: 301.25m CVX shares issued; CVX closed that day at $150.04 (Seeking Alpha) = $%.1fbn of stock' % (301.25e6*150.04/1e9))
