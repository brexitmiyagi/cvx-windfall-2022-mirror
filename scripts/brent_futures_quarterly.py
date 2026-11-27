# Quarterly average of the ICE Brent front-month future (Seeking Alpha CO1:COM daily closes,
# averaged by month). Used for the futures version of the cash and earnings fits, the check
# against the spot base (spot_or_futures_fit.py).
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
_fm = pd.read_csv(os.path.join(HERE, '..', 'data', 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
def quarter(q):
    y, n = int(q[:4]), int(q[-1])
    return float(_fm[[f'{y}-{mm:02d}' for mm in range(3 * n - 2, 3 * n + 1)]].mean())
