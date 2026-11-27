# The estimates table (2026E-2028E), buyback coverage with and without the Tengiz loan, a three-scenario
# valuation tied to the options market's odds for December 2028 Brent, and a peer table.
# Engine: bottom_up_model.py at the CME strip. Target method (rating_and_target.py): value at end-2027,
# half a DCF from 2028 and half 2028 free cash capitalised at Chevron's 2025 free-cash yield of 5.9%.
import os, sys, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m, rt = bu.m, bu.rt
PX, DIV, R = 213.60, 7.12, 0.07
SH = 10.4 / 5.28          # bn diluted shares implied by Q3 2026 adjusted earnings $10.4bn and $5.28 a share
earn = lambda y: bu.year(y, m.STRIP[y], m.CRACK[y]) - bu.DDA + m.capex(m.STRIP[y])
fcf = lambda y: bu.year(y, m.STRIP[y], m.CRACK[y])

# 2026E: nine months reported plus my Q4 (q4_forecast.py: adjusted earnings $10.317bn, EPS $5.28)
eps9 = 1.41 + 6.06 + 5.28                     # Chevron 1Q, 2Q, 3Q 2026 releases, adjusted EPS diluted
adj9 = 2.8 + 12.0 + 10.4                      # same releases, $bn
q4_e = 10.317; q4_brent = 97.68
cash9 = 43.379; capex9 = 12.612               # 10-Q: operating cash before working capital; capital expenditures
q4_cash = q4_e + bu.DDA / 4; q4_capex = m.capex(q4_brent) / 4
cons = {2026: 1.41 + 6.06 + 5.28 + 5.65, 2027: 16.50, 2028: 13.13}
rows = [(2026, eps9 + 5.28, (cash9 + q4_cash) / SH, cash9 + q4_cash - capex9 - q4_capex, cons[2026])]
for y in (2027, 2028):
    rows.append((y, earn(y) / SH, (earn(y) + bu.DDA) / SH, fcf(y), cons[y]))
print('ESTIMATES at the CME strip (diluted shares %.2fbn held flat; no buyback shrink assumed)' % SH)
print('  year   Brent   EPS    consensus EPS   cash flow/share   FCF $bn   FCF yield at $%.2f' % PX)
for y, e, c, f, k in rows:
    b = 'actual+Q4' if y == 2026 else '%.2f' % m.STRIP[y]
    print('  %d   %-9s  $%.2f   $%.2f           $%.2f            %.1f      %.1f%%' % (y, b, e, k, c, f, 100 * f / (SH * PX)))
print('  2026 consensus = 9M actual $%.2f + Q4 consensus $5.65. I could not source a free consensus for cash flow per share or FCF.' % eps9)

# Buyback coverage: free cash after the dividend, with and without the remaining Tengiz loan cash
dividend = SH * DIV
print('\nBUYBACK COVERAGE (dividend $%.1fbn a year; buyback pace $10-12bn):' % dividend)
loan = {2026: 2.0, 2027: 1.5, 2028: 0.0}
for y, e, c, f, k in rows:
    left = f - dividend
    print('  %d: FCF after dividend $%.1fbn -> covers %.1fx-%.1fx; with Tengiz loan cash ($%.1fbn) %.1fx-%.1fx'
          % (y, left, left / 12, left / 10, loan[y], (left + loan[y]) / 12, (left + loan[y]) / 10))

# Scenarios: buckets of the options-implied December 2028 Brent distribution, conditional mean in each
cdf = rt.cdf; probs = rt.probs
m.fcf = lambda y, b, c, uplift=0.0: bu.year(y, b, c) + uplift
# Three points on the distribution: the 25th percentile, the median and the 75th percentile, each standing for
# a quarter, a half and a quarter of the probability.
# Cost response for the bear case. My base capex rule is $18bn at $70 Brent rising to $21bn at $90, flat below $70.
# Chevron's own history says it cuts when oil is low: $13.4bn to $14.1bn in 2017-2019 (Brent $54 to $71) and
# $8.9bn in 2020 ($42), SEC XBRL. So below $70 I let capex fall in a straight line to $14bn at $50 and hold it
# there. I don't add an operating-cost cut: I have no filing-based number for how far Chevron's costs move with oil,
# so the bear case is still on the harsh side.
base_capex = m.capex
resp_capex = base_capex   # the response is now in the model itself (fair_value_target_scenarios.capex)
flat_capex = lambda b: 18.0 + 3.0 * min(max((b - 70.0) / 20.0, 0.0), 1.0)
cy = pd.read_csv(os.path.join(D, 'sec_xbrl_annual_cash_flows.csv')); cy = cy[(cy.ticker == 'CVX') & (cy.year.between(2016, 2021))]
print('\nChevron capex history ($bn): ' + ', '.join('%d %.1f' % (r.year, r.capex_musd / 1000) for r in cy.itertuples()))
print('\nSCENARIOS (December 2028 Brent from CME options; whole curve shifted to match; 7.0%% cost of equity):')
ev = {}
for label, cap in (('flat capex below $70 (old rule)', flat_capex), ('capex falls to $14bn at $50 (current rule)', resp_capex)):
    m.capex = cap; ev[label] = 0.0
    print('  ' + label)
    for name, q, p in (('Bear', 0.25, 0.25), ('Base', 0.50, 0.50), ('Bull', 0.75, 0.25)):
        b = float(np.interp(q, cdf.cdf.values, cdf.brent.values)); t = rt.target(R, fixed_brent=b); ev[label] += p * t
        print('    %-4s  weight %2.0f%%  Dec-2028 Brent $%.0f (%dth percentile)  target ~$%.0f  return with dividend %+.0f%%' % (name, 100 * p, b, int(100 * q), round(t / 5) * 5, 100 * ((t + DIV) / PX - 1)))
    print('    three-point weighted ~$%.0f; full-distribution target $%.2f' % (round(ev[label] / 5) * 5, rt.target(R)))
m.capex = base_capex

# Peer table, one definition for everyone: cash from operations before working capital, less plain capex
# (PP&E and intangibles additions), nine months of 2026 annualised. Oil was high in 2026, so these overstate a
# normal year.
p = pd.read_csv(os.path.join(D, 'peer_fcf_inputs_9m2026.csv'))
dw = pd.read_csv(os.path.join(HERE, '..', 'results', 'dated_weights.csv'))
wmap = {'CVX': 'Chevron', 'XOM': 'ExxonMobil', 'COP': 'ConocoPhillips', 'TTE': 'TotalEnergies'}
print('\nPEERS: (cash from operations before working capital - capex), 9M 2026 annualised, per US listing')
for r in p.itertuples():
    f = (r.cffo_ex_wc_9m2026_musd - r.capex_9m2026_musd) * 4 / 3; per = f / r.shares_m * r.shares_per_us_listing
    w = dw[dw.company == wmap.get(r.ticker, '')]
    ws = ', '.join('%.2f' % x for x in w.dated_weight) or 'not published'
    print('  %-4s price $%.2f  FCF $%.1fbn  per listing $%.2f  yield %.1f%%  Dated weight: %s' % (r.ticker, r.price_2026_11_27, f / 1000, per, 100 * per / r.price_2026_11_27, ws))
print('  Chevron here is nine months annualised (9.8%-type figure); the estimates table adds my Q4 for full-year 2026E.')
