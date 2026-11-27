# Writes the Q4 2026 pre-registration to preregistration/q4_2026.json and prints its SHA-256.
# Post the hash publicly (a commit, a tweet) before the first company reports, and the file can't be
# quietly edited afterwards without the hash changing.
import os, json, hashlib, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..')
FUT, GAP = 97.68, 7.62   # Q4 inputs: October actuals plus CME's 25 November swaps (forward_physical_premium.py)
forecasts = {  # from dated_weights.py, PRE-REGISTERED block: (point, 68% low, 68% high)
    ('ConocoPhillips', 'Alaska crude'): (108.62, 105.56, 111.67),
    ('ConocoPhillips', 'EMENA crude'): (106.06, 103.09, 109.03),
    ('ConocoPhillips', 'Asia Pacific crude'): (110.04, 106.40, 113.68),
    ('BP', 'Europe liquids'): (104.47, 98.93, 110.01),
    ('BP', 'Rest of World liquids'): (97.34, 91.55, 103.14),
    ('TotalEnergies', 'average liquids (consolidated)'): (94.48, 92.14, 96.81),
    ('ExxonMobil', 'non-US crude'): (93.66, 91.89, 95.44),
    ('Equinor', 'E&P Norway liquids'): (106.60, 102.34, 110.86),
    ('Equinor', 'E&P International liquids'): (92.72, 90.24, 95.21),
    ('Chevron', 'international liquids'): (96.07, 93.32, 98.82)}
w = pd.read_csv(os.path.join(R, 'results', 'dated_weights.csv')).set_index(['company', 'series']).dated_weight
lines = []
for (co, se), (pt, lo, hi) in forecasts.items():
    wt = round(float(w[(co, se)]), 3)
    lines.append(dict(company=co, series=se, forecast=pt, range68_low=lo, range68_high=hi, dated_weight=wt,
                      level_vs_front_month=round(pt - FUT - wt * GAP, 3)))
doc = dict(title='Q4 2026 realised liquids prices, pre-registered', author='Sameer Shahzad',
           inputs=dict(q4_front_month=FUT, q4_spot_minus_front_month=GAP, basis='October 2026 actuals plus CME swaps settled 25 November 2026'),
           method='realised = front month + level (2025-26 intercept, Chevron post-Hess) + Dated weight x (EIA Brent spot - front month)',
           scoring='Point error vs the reported Q4 figure; hit if inside the 68% range (expect about 7 of 10). Also re-scored with the actual Q4 front month and gap, which separates the oil-price miss from the model miss.',
           chevron_q4_adjusted_eps=dict(forecast=5.28, range68_low=4.99, range68_high=5.57, consensus_at_registration=5.65, consensus_analysts=20),
           lines=lines)
blob = json.dumps(doc, indent=1, sort_keys=True)
os.makedirs(os.path.join(R, 'preregistration'), exist_ok=True)
open(os.path.join(R, 'preregistration', 'q4_2026.json'), 'w').write(blob + '\n')
print('SHA-256 of preregistration/q4_2026.json:', hashlib.sha256((blob + '\n').encode()).hexdigest())
