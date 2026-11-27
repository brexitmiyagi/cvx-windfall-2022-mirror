# Risk matrix: dollars per share, how I'd size the odds (my judgment, labelled as such), and what to watch.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
SH = 1965.42
t3 = pd.read_csv(os.path.join(D, 'chevron_10k_table3_results_of_operations.csv'))
tco = t3[(t3.year == 2025) & (t3.region == 'TCO (affiliate)')].iloc[0]
cash = tco.pre_tax + tco.dd_and_a - tco.income_tax                      # $m a year, Chevron's share, 2025
month = cash / 12
print('Tengiz cash to Chevron in 2025 (10-K Table III: pre-tax %.0f + DD&A %.0f - tax %.0f): $%.0fm a year, $%.0fm a month, $%.2f a share a month'
      % (tco.pre_tax, tco.dd_and_a, tco.income_tax, cash, month, month / SH))
R = 0.07
lic = [(cf, cf / (R - 0.01) / (1 + R) ** 7 / SH * 1000) for cf in (1.5, 2.0)]
print('Concession not renewed after 2033, losing $1.5-2.0bn a year: $%.2f to $%.2f a share at 7%%' % (lic[0][1], lic[1][1]))
ven_q = 470.0
print('Venezuela: Q3 2026 international earnings had +$%.0fm from higher Venezuelan liftings ($%.2f a share in the quarter)' % (ven_q, ven_q / SH))
per_capex = 7.81
print('Capex: each $1bn a year above my rule is $%.2f a share' % per_capex)
rows = [
 ('Tengiz concession (ends 2033)', '$%.0f-%.0f a share if lost' % (lic[0][1], lic[1][1]), 'low for outright loss; moderate for worse terms (my judgment)', 'Chevron said in May it would update "later this year"; any term sheet'),
 ('Tengiz outage', '$%.2f a share per month of lost output (cash, not value)' % (month / SH), 'has happened twice in 2026 (January transformer fire, May incident)', 'Kazakh ministry monthly output; TCO notices'),
 ('CPC pipeline / Novorossiysk', 'same as a Tengiz outage: ~$%.2f a share per month' % (month / SH), 'moderate for short stoppages; low for an extended shut-in (Chevron\'s view too)', 'number of moorings in service (2 of 3 in July); Black Sea incidents'),
 ('Venezuela authorisations', 'about $%.2f a share of earnings a quarter at Q3 rates' % (ven_q / SH), 'policy-driven, can\'t size from filings', 'US licence changes; Chevron liftings commentary'),
 ('2027 capex budget', '$%.2f a share per $1bn a year above my rule' % per_capex, 'December announcement', 'budget vs my $18-21bn rule at the strip'),
]
print('\nRISK MATRIX')
for r in rows: print('  %s | %s | %s | %s' % r)
