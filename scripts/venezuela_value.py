# Rough value of Chevron's Venezuelan joint ventures per CVX share. Every input here is an assumption
# built from public statements; change them and rerun.
#  - gross JV output ~280 kb/d in 2026 rising to ~600 kb/d over five years (Chevron, Sep 2026, via press)
#  - Chevron share ~40% average (Petroindependencia 49%, Petropiar 30% per Chevron; Petroboscan stake and the output split I haven't verified)
#  - realised price = Brent strip less $18 (EIA landed Venezuelan crude ran $8.36 under WTI in 2026, and Brent averaged ~$10 over WTI in 9M 2026 per the 10-Q: $94 vs $84)
#  - total cost under $20/bbl (Chevron); I use $20
#  - government take on the margin: 50% (new terms not published), so this is the swing input
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
brent = {2027: 83.58, 2028: 73.89, 2029: 71.06, 2030: 69.50}
SH = 1965.42
def value(r, share=0.40, take=0.50, disc=18.0, cost=20.0, end_kbd=600):
    pv = 0.0
    for i, yr in enumerate(range(2027, 2061)):
        gross = min(end_kbd, 280 + (end_kbd-280)*(i+1)/5)
        b = brent.get(yr, 69.50)
        margin = max(b - disc - cost, 0) * (1-take)
        cf = gross*1000*share*margin*365/1e9
        pv += cf/(1+r)**(i+1)
    return pv
if __name__ == '__main__':
  for r in (0.0926, (4.85 + 0.642 * 4.41) / 100, 0.0690):
    v = value(r); lo = value(r, take=0.65, end_kbd=420); hi = value(r, take=0.35)
    print('r %.2f%%: central $%.1fbn = $%.2f/share; low $%.2f, high $%.2f' % (100*r, v, v/SH*1000, lo/SH*1000, hi/SH*1000))
