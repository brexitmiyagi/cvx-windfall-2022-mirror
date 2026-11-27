# Chevron's last plan against what happened. February 2023 investor day (Business Wire, 28 Feb 2023):
#   organic capex "$13 billion to $15 billion through 2027"
#   buyback rate "$17.5 billion" a year from Q2 2023
#   "annual free cash flow growth greater than 10% at $60 Brent"
# What happened, from the 10-K cash flow tags. Hess (closed July 2025) changes the base, so 2025
# isn't a clean test of the 2023 plan; 2023 and 2024 are.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
a = pd.read_csv(os.path.join(D, 'sec_xbrl_annual_cash_flows.csv'))
a = a[(a.ticker == 'CVX') & (a.year >= 2022)].set_index('year')
x = pd.read_csv(os.path.join(D, 'sec_xbrl_cash_flows.csv'))
bb = x[(x.concept == 'PaymentsForRepurchaseOfCommonStock') & x.start.str.endswith('-01-01') & x.end.str.endswith('-12-31')]
bb = bb.assign(year=bb.end.str[:4].astype(int)).groupby('year').usd.last() / 1e9
br = pd.read_csv(os.path.join(D, 'eia_brent_annual.csv')).set_index('year').brent
for y in range(2022, 2026):
    fcf = (a.loc[y, 'cffo_musd'] - a.loc[y, 'capex_musd']) / 1000
    print('%d: capex $%.1fbn (plan $13-15bn), buybacks $%.1fbn (plan rate $17.5bn), free cash $%.1fbn, Brent $%.2f'
          % (y, a.loc[y, 'capex_musd'] / 1000, bb.get(y, float('nan')), fcf, br[y]))
