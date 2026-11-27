# Resampling that varies the judgment calls too, not just fit error. 1,000 joint draws of:
#   fit error in the upstream and downstream fits (residual bootstrap, as before)
#   Chevron's international quality discount to spot: normal around -$9.55, sd $1.79 (2023-2025 spread)
#   US liquids discount to WTI: normal around -$18.73, sd $2.14 (2023-2025 spread)
#   US gas realisation: uniform over the 2023-2026 quarterly range
#   the capex rule: shifted by up to $1.5bn a year either way
#   cash conversion: earnings + DD&A vs reported operating cash before working capital ran
#     from -$5.2bn to +$1.3bn a year in 2023-2025 (equity affiliates' earnings vs dividends, deferred tax);
#     drawn uniformly from the yearly values observed, applied every year
#   cost of equity: uniform from 6.26% (price-implied) to 7.68% (CAPM)
# Depreciation itself is non-cash in this model, so its uncertainty enters through cash conversion.
import os, sys, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m, rt = bu.m, bu.rt
s = pd.read_csv(os.path.join(D, 'chevron_quarterly_segments.csv')); s['yr'] = s.q.str[:4]
DDA_Y = {'2023': 17.326, '2024': 17.282, '2025': 20.132}   # SEC XBRL DepreciationDepletionAndAmortization
conv = {}
for y, dda in DDA_Y.items():
    g = s[s.yr == y]
    conv[y] = g.cffo_xwc.sum() - (g.adj.sum() / 1000 + dda)
g = s[s.q.isin(['2026Q1', '2026Q2', '2026Q3'])]
conv['2026 (9M, annualised)'] = (g.cffo_xwc.sum() - (g.adj.sum() / 1000 + 18.162)) * 4 / 3
print('cash conversion (reported cash before working capital minus adjusted earnings plus DD&A), $bn: '
      + ', '.join('%s %+.1f' % kv for kv in conv.items()))
print('Chevron 10-K: distributions minus income from equity affiliates 2023 -$0.89bn, 2024 -$0.37bn, 2025 +$2.28bn; TCO completed its Future Growth Project in 2025')
SET = os.environ.get('CONV', 'post')
pool = [conv['2025'], conv['2026 (9M, annualised)']] if SET == 'post' else [conv['2023'], conv['2024'], conv['2025'], conv['2026 (9M, annualised)']]
print('cash conversion drawn from: %s' % ('2025 and 2026, after TCO\'s expansion (base)' if SET == 'post' else '2023 to 2026, including TCO\'s build years'))
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
gas_lo, gas_hi = float(v.us_gas_real.min()), float(v.us_gas_real.max())
base = dict(INTL=bu.INTL_DISC, US=bu.US_DISC, GAS=bu.us_gas)
cu0, cd0 = bu.cu.copy(), bu.cd.copy()
ru = bu.d.up.values / 1000 - bu.X @ cu0; rd = bu.rd.values
cap0 = m.capex
rng = np.random.default_rng(2027)
PX27, DIV = 213.60, 7.12
T, F, Rs = [], [], []
for i in range(1000):
    bu.cu[:] = np.linalg.lstsq(bu.X, bu.X @ cu0 + rng.choice(ru, len(ru)), rcond=None)[0]
    bu.cd[:] = np.linalg.lstsq(bu.Xd, bu.Xd @ cd0 + rng.choice(rd, len(rd)), rcond=None)[0]
    bu.INTL_DISC = rng.normal(-9.55, 1.79); bu.US_DISC = rng.normal(-18.73, 2.14); bu.us_gas = rng.uniform(gas_lo, gas_hi)
    shift = rng.uniform(-1.5, 1.5); m.capex = lambda b, sh=shift: cap0(b) + sh
    cc = rng.choice(pool)
    m.fcf = lambda y, b, c, uplift=0.0, cc=cc: bu.year(y, b, c) + cc + uplift
    r = rng.uniform(0.0626, 0.0768)
    F.append(m.dcf(m.STRIP, m.CRACK, r=r)); T.append(rt.target(r)); Rs.append(r)
T, F = np.array(T), np.array(F); ret = 100 * ((T + DIV) / PX27 - 1)
print('FULL UNCERTAINTY (1,000 joint draws): fair value median $%.2f, 90%% range $%.2f to $%.2f' % (np.median(F), *np.percentile(F, [5, 95])))
print('  12-month target median $%.2f, 90%% range $%.2f to $%.2f' % (np.median(T), *np.percentile(T, [5, 95])))
print('  from $%.2f: negative return %.0f%% of draws; below +2%% (old SELL line) %.0f%%; below -5%% (new SELL line) %.0f%%; above +12%% (BUY) %.0f%%'
      % (PX27, 100 * (ret < 0).mean(), 100 * (ret < 2).mean(), 100 * (ret < -5).mean(), 100 * (ret > 12).mean()))
# which judgment call matters most: rerun holding each one at base
