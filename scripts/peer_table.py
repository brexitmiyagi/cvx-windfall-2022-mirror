# Six majors on the same yardsticks, on operating cash before working capital AND on a
# replacement-cost basis. The Europeans report under IFRS on FIFO, so when oil rises their
# profit includes inventory holding gains that aren't cash, and working capital takes them
# back out. Stripping working capital alone would count those gains as cash (BP's 9M 2026
# would jump to $40.3bn), so I also take off each company's own pre-tax holding gain:
# BP $5.3bn (2026) and $2.8bn (2022), Shell's cost of supplies adjustment $3.2bn and $2.9bn.
# TotalEnergies reports this measure on replacement cost already. Chevron, Exxon and
# ConocoPhillips report on LIFO in the US, so there's nothing to take off.
#   P/cash: average January-September price over annualised nine-month cash per share
#   implied Brent: start from each company's 2026 run-rate (nine months annualised, Brent
#     averaged $93.15), move it with the slope of annual operating cash on Brent over
#     2015-2025, take off capex at the 2026 run-rate, and find the flat Brent where free
#     cash over market cap is 6.68% (10-year 4.85% + 0.642 x 4.41% - 1% growth).
#     Anchoring on 2026 keeps Hess and Pioneer in the scale; only the slope comes from history.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
cf = {(r['ticker'], r['period']): r for r in csv.DictReader(open(os.path.join(D, 'peer_nine_month_cash_flows.csv')))}
px = {r['ticker']: r for r in csv.DictReader(open(os.path.join(D, 'peer_price_points.csv')))}
daily = [float(r['DCOILBRENTEU']) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_daily.csv'))) if r['DCOILBRENTEU']]
dd = [(r['observation_date'], r['DCOILBRENTEU']) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_daily.csv'))) if r['DCOILBRENTEU']]
avg = lambda a, b: (lambda v: sum(v) / len(v))([float(x) for d, x in dd if a <= d <= b])
B26, B22 = avg('2026-01-01', '2026-09-30'), avg('2022-01-01', '2022-09-30')
brent = {int(r['year']): float(r['brent']) for r in csv.DictReader(open(os.path.join(D, 'eia_brent_annual.csv')))}
ann = {}
for r in csv.DictReader(open(os.path.join(D, 'annual_cffo_majors.csv'))):
    ann.setdefault(r['ticker'], {})[int(r['year'])] = float(r['cffo_musd']) / 1000
REQ = 0.0485 + 0.642 * 0.0441 - 0.01

def fit(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a = my - b * mx
    ss = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys)); st = sum((y - my) ** 2 for y in ys)
    return a, b, 1 - ss / st

def implied(tk, field):
    r26 = cf[(tk, '9M2026')]; k = float(r26['shares_per_us_listing'])
    mcap = float(px[tk]['close_2026_11_25']) * float(r26['weighted_shares_m']) / k / 1000
    capex = float(r26['capex_musd']) / 1000 * 4 / 3
    run = float(r26[field]) / 1000 * 4 / 3
    a, b, r2 = fit([brent[y] for y in range(2015, 2026)], [ann[tk][y] for y in range(2015, 2026)])
    return B26 + (REQ * mcap + capex - run) / b, mcap, capex, run, b, r2

rows = []
for tk in ['COP', 'XOM', 'CVX', 'TTE', 'SHEL', 'BP']:
    r22, r26 = cf[(tk, '9M2022')], cf[(tk, '9M2026')]
    k = float(r26['shares_per_us_listing'])
    ps = lambda r, f: float(r[f]) / (float(r['weighted_shares_m']) / k) * 4 / 3
    m22 = float(px[tk]['avg_close_jan_sep_2022']) / ps(r22, 'cffo_ex_wc_musd')
    m26 = float(px[tk]['avg_close_jan_sep_2026']) / ps(r26, 'cffo_ex_wc_musd')
    ib, mcap, capex, run, b, r2 = implied(tk, 'cffo_ex_wc_musd')
    ib_reported, *_ = implied(tk, 'cffo_musd')
    rows.append(dict(ticker=tk, cash_per_share_change_pct=round(100 * (ps(r26, 'cffo_ex_wc_musd') / ps(r22, 'cffo_ex_wc_musd') - 1), 1),
                     price_change_pct=round(100 * (float(px[tk]['avg_close_jan_sep_2026']) / float(px[tk]['avg_close_jan_sep_2022']) - 1), 1),
                     p_cash_2022=round(m22, 2), p_cash_2026=round(m26, 2), multiple_change_pct=round(100 * (m26 / m22 - 1), 1),
                     mcap_bn=round(mcap, 1), fcf_yield_run_rate_pct=round(100 * (run - capex) / mcap, 1),
                     slope_bn_per_dollar=round(b, 3), fit_r2=round(r2, 2), implied_brent=round(ib, 1),
                     implied_brent_on_reported_cash=round(ib_reported, 1)))
with open(os.path.join(HERE, '..', 'results', 'peer_table.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print(r)
us = [r['implied_brent'] for r in rows if r['ticker'] in ('COP', 'XOM', 'CVX')]
eu = [r['implied_brent'] for r in rows if r['ticker'] in ('TTE', 'SHEL', 'BP')]
mu = lambda ks, f: sum(r[f] for r in rows if r['ticker'] in ks) / len(ks)
print('Brent averaged $%.2f in Jan-Sep 2022 and $%.2f in Jan-Sep 2026' % (B22, B26))
print('average implied Brent: US three $%.1f, European three $%.1f, gap $%.1f' % (sum(us) / 3, sum(eu) / 3, sum(us) / 3 - sum(eu) / 3))
print('average P/cash: US 2022 %.2fx -> 2026 %.2fx; Europe %.2fx -> %.2fx' % (mu(('COP', 'XOM', 'CVX'), 'p_cash_2022'), mu(('COP', 'XOM', 'CVX'), 'p_cash_2026'), mu(('TTE', 'SHEL', 'BP'), 'p_cash_2022'), mu(('TTE', 'SHEL', 'BP'), 'p_cash_2026')))
print('Required free cash yield used for implied Brent: %.2f%%' % (100 * REQ))

# Check: 2026 is a war year and the Europeans run big trading desks, so a 2026 run-rate may
# flatter them. Anchor instead on each company's reported 2025 operating cash (Brent $69.14,
# before the war), same slope, same capex. Chevron's 2025 only has Hess from July, which
# makes Chevron look more expensive here than it is.
print('\nAnchored on 2025 reported operating cash instead of the 2026 run-rate:')
alt = {}
for tk in ['COP', 'XOM', 'CVX', 'TTE', 'SHEL', 'BP']:
    r26 = cf[(tk, '9M2026')]; k = float(r26['shares_per_us_listing'])
    mcap = float(px[tk]['close_2026_11_25']) * float(r26['weighted_shares_m']) / k / 1000
    capex = float(r26['capex_musd']) / 1000 * 4 / 3
    a, b, r2 = fit([brent[y] for y in range(2015, 2026)], [ann[tk][y] for y in range(2015, 2026)])
    alt[tk] = brent[2025] + (REQ * mcap + capex - ann[tk][2025]) / b
    print('  %s: implied Brent $%.1f (2025 cash $%.1fbn)' % (tk, alt[tk], ann[tk][2025]))
print('  average US three $%.1f, European three $%.1f, gap $%.1f' % (
    sum(alt[t] for t in ('COP', 'XOM', 'CVX')) / 3, sum(alt[t] for t in ('TTE', 'SHEL', 'BP')) / 3,
    sum(alt[t] for t in ('COP', 'XOM', 'CVX')) / 3 - sum(alt[t] for t in ('TTE', 'SHEL', 'BP')) / 3))
