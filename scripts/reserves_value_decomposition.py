# Chevron's audited reserves value (standardized measure, 10-K Table VII) fell from $145.0bn at the
# end of 2023 to $111.8bn at the end of 2025, a period in which it bought Hess. Where did it go?
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
t = pd.read_csv(os.path.join(D, 'chevron_standardized_measure_changes.csv')).set_index('item') / 1000
two = t[['2024', '2025']].sum(axis=1)
chg = t.loc['end of year', '2025'] - t.loc['start of year', '2024']
print('standardized measure: $%.1fbn (end 2023) -> $%.1fbn (end 2025), change $%.1fbn' % (t.loc['start of year', '2024'], t.loc['end of year', '2025'], chg))
for k in [i for i in t.index if i not in ('start of year', 'end of year')]:
    print('  %-55s %+7.1f' % (k, two[k]))
check = sum(two[k] for k in t.index if k not in ('start of year', 'end of year'))
print('  sum of changes %+.1f (ties: %s)' % (check, abs(check - chg) < 0.05))
r = pd.read_csv(os.path.join(D, 'chevron_proved_reserves.csv')).set_index('year_end').proved_reserves_bn_boe
sm = {2023: t.loc['end of year', '2023'], 2024: t.loc['end of year', '2024'], 2025: t.loc['end of year', '2025']}
for y in (2023, 2024, 2025):
    print('%d: proved reserves %.1fbn BOE, standardized measure $%.1fbn, $%.2f per BOE' % (y, r[y], sm[y], sm[y] / r[y]))
quantity = two['purchases of reserves'] + two['sales of reserves'] + two['extensions discoveries and improved recovery'] + two['revisions of previous quantity estimates']
print('quantity items (purchases, sales, extensions, revisions): %+.1f; price and cost changes: %+.1f; produced and sold: %+.1f; development spent: %+.1f; accretion %+.1f; tax %+.1f'
      % (quantity, two['net changes in prices development and production costs'], two['sales of oil and gas produced net of production costs'],
         two['development costs incurred'], two['accretion of discount'], two['net change in income tax']))
HESS_STOCK, HESS_DEBT = 45.2, 8.8   # buyback_round_trip.py; Hess debt assumed, 10-Q
print('Hess: 2025 purchases of reserves $%.1fbn of standardized measure, against $%.1fbn of stock plus $%.1fbn of debt assumed: %.0f%%'
      % (t.loc['purchases of reserves', '2025'], HESS_STOCK, HESS_DEBT, 100 * t.loc['purchases of reserves', '2025'] / (HESS_STOCK + HESS_DEBT)))
# Price or quantity? Split the fall into barrels and value per barrel (log shares, so they add up).
r = pd.read_csv(os.path.join(HERE, '..', 'data', 'chevron_proved_reserves.csv')).set_index('year_end').proved_reserves_bn_boe
sm23, sm25 = 145.0, 111.8
tot = np.log(sm25 / sm23); q_part = np.log(r[2025] / r[2023]); p_part = tot - q_part
print('fall split: barrels %.0f%% (%.1f to %.1fbn BOE), value per barrel %.0f%% ($%.2f to $%.2f)'
      % (100 * q_part / tot, r[2023], r[2025], 100 * p_part / tot, sm23 / r[2023], sm25 / r[2025]))
