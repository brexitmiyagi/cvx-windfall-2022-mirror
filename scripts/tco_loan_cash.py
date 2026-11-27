# Tengizchevroil pays Chevron two ways: dividends (operating cash flow) and repayments of the loan Chevron
# made for the expansion project (investing cash flow, "net repayment of loans by equity affiliates").
# Chevron is open about this: it guides the repayments ($2bn in 2026, Q1 and Q3), books them in investing,
# and counts them in its own "adjusted free cash flow". What it hasn't guided is the balance after 2026 or the
# end date. The 10-K balance gives that, and the step-down from 2026 is what this script measures.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
x = pd.read_csv(os.path.join(D, 'chevron_tco_loan_and_affiliate_cash.csv'))
g = lambda item, per: float(x[(x.item == item) & (x.period == per)].musd.iloc[0])
print('TCO loan principal: ' + ', '.join('%s $%.0fm' % (p[:4], g('tco_loan_principal_balance', p)) for p in ('2022-12-31', '2023-12-31', '2024-12-31', '2025-12-31')))
print('Principal repaid in 2025: $%.0fm (net affiliate loan inflow $%.0fm, "mainly" TCO)' % (g('tco_loan_principal_balance', '2024-12-31') - g('tco_loan_principal_balance', '2025-12-31'), g('net_repayment_of_loans_by_equity_affiliates', 'FY2025')))
gross = g('gross_repayment_of_loans_by_equity_affiliates', '9M2026'); net = g('net_repayment_of_loans_by_equity_affiliates', '9M2026')
left_lo = g('tco_loan_principal_balance', '2025-12-31') - gross; left_hi = g('tco_loan_principal_balance', '2025-12-31') - net * 0.75
print('First nine months of 2026: gross affiliate loan repayments $%.0fm, net $%.0fm, "mainly" TCO' % (gross, net))
print('TCO loan left at 30 September 2026: about $%.0fm if all the gross repayments were TCO, $%.0fm if three quarters of the net was'
      % (left_lo, left_hi))
pace = gross / 9 * 12
print('At the 2026 pace ($%.0fm a year) the loan is repaid in %.1f to %.1f more years' % (pace, left_lo / pace, left_hi / pace))
d26 = g('distributions_from_equity_affiliates', '9M2026'); i26 = g('income_from_equity_affiliates', '9M2026')
print('\nCash from all equity affiliates, first nine months of 2026: dividends $%.0fm (income $%.0fm) plus loan repayments $%.0fm = $%.0fm'
      % (d26, i26, net, d26 + net))
print('Loan repayments were %.0f%% of that, and sit below the operating line' % (100 * net / (d26 + net)))
shares = 1968.833
print('\nIn my valuation: the bottom-up model builds cash from earnings plus depreciation less capex, so loan principal is not in it.')
print('The remaining balance (about $%.0fm to $%.0fm) is worth $%.2f to $%.2f a share, undiscounted, on %.0fm shares.'
      % (left_lo, left_hi, left_lo / shares, left_hi / shares, shares))

# Balance after the three $1bn repayments Chevron has confirmed (Q3 2025, Q1 2026, Q3 2026)
rep = x[x.item == 'tco_loan_repayment_received']
after = g('tco_loan_principal_balance', '2024-12-31') - rep.musd.sum()
print('\nConfirmed TCO repayments: ' + ', '.join('%s $%.0fm' % (r.period, r.musd) for r in rep.itertuples()) + '; balance left on that basis: $%.0fm' % after)
print('(10-K check: $4,500m end-2024 less the Q3 2025 $1,000m = $3,500m end-2025, which matches the filing.)')
afcf = g('chevron_adjusted_fcf', '9M2026')
print('TCO loan principal in Chevron\'s 9M 2026 adjusted free cash flow: $%.0fm of $%.0fm (%.1f%%)' % (2000, afcf, 200000 / afcf))
print('Bridge, TCO loan principal inside adjusted free cash flow: 2026 $2,000m (guided), 2027 at most $%.0fm (the balance; timing not guided), 2028 $0m' % after)
print('Step-down 2026 to 2028: $2,000m, against a $10,000m-$12,000m buyback pace = %.0f%% to %.0f%% of it' % (2000 / 12000 * 100, 2000 / 10000 * 100))
print('Not in the filings: whether TCO cash that stops going to the loan comes back as dividends (Chevron owns 50%), and whether other partners lent too.')
