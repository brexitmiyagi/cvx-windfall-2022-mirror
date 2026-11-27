# Bridge from my Q4 2026 EPS ($5.28, q4_forecast.py) to consensus ($5.65, 20 analysts), in dollars.
# Pieces: (1) international realisations back at Q2 2026's discount to Dated instead of Q3's, (2) Chevron repeating
# the average amount by which it beat my quarterly fit in Q2-Q3 2026, (3) timing effects, which my forecast sets
# to zero but which sit inside Chevron's adjusted earnings.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); RS = os.path.join(HERE, '..', 'results')
SH = 1955.0                       # q4_forecast.py diluted shares (m)
mine, cons = 10317.0, 5.65 * SH
print('My Q4 adjusted earnings ex-timing $%.0fm ($%.2f); consensus needs $%.0fm ($5.65); gap $%.0fm ($%.2f a share)' % (mine, mine / SH, cons, cons - mine, (cons - mine) / SH))
# (1) realisation: Chevron international crude vs EIA Brent spot, Q2 -3.90 and Q3 -8.04 (regional_decomposition.py)
q2, q3 = -3.90, -8.04
vol = 1010.0                      # Q3 2026 international liquids, kbd (10-Q)
keep = 0.695                      # bottom_up_model.py: upstream earnings per $1 of upstream revenue
r1 = (q2 - q3) * vol * 1000 * 92 * keep / 1e6
print('(1) international realisations at Q2\'s discount to Dated instead of Q3\'s: $%.2f x %.0f kbd x 92 days x %.3f = +$%.0fm (+$%.2f)' % (q2 - q3, vol, keep, r1, r1 / SH))
fit = pd.read_csv(os.path.join(RS, 'earnings_fit.csv')).set_index('q')
beat = float((fit.loc[['2026Q2', '2026Q3'], 'adj_x'] - fit.loc[['2026Q2', '2026Q3'], 'fit']).mean())
print('(2) Q2-Q3 2026 average beat of my fit (adjusted earnings before timing): +$%.0fm (+$%.2f)' % (beat, beat / SH))
print('    both together: $%.2f, still $%.2f short of consensus' % ((mine + r1 + beat) / SH, cons / SH - (mine + r1 + beat) / SH))
timing = {'2026Q1': -2940.0, '2026Q2': 1540.0, '2026Q3': -1580.0}   # Chevron 2026 releases, downstream timing effects
print('(3) timing effects inside adjusted earnings in 2026: ' + ', '.join('%s %+.0fm ($%+.2f)' % (k, v, v / SH) for k, v in timing.items()))
print('So: the realisation question is worth about $%.2f a share in Q4. Timing effects have moved a quarter by -$1.50 to +$0.79 this year, so the EPS call is noisy; the realisation call is the cleaner one to score.' % (r1 / SH))
