# A bottom-up valuation engine, so the cash regression becomes a cross-check rather than the foundation.
# Built from what Chevron's filings disclose, segment by segment:
#   international liquids: volume x (Dated Brent + Chevron's pre-war discount to it, -$9.55), because
#     its barrels track spot (peer_realisations_quarterly.py); spot and the future converge, so the
#     strip stands in for future spot
#   international gas: volume x the oil-linked realisation at a three-month lag (lng_lag.py)
#   US liquids: volume x (WTI + Chevron's 2023-2025 discount to WTI spot, -$18.73); WTI = Brent strip
#     less the CME Brent-WTI spread for that December
#   US gas: held at the 2026 average realisation (I don't have a Henry Hub strip I can cite)
#   upstream earnings = fitted on upstream revenue built the same way from each 10-Q (12 quarters)
#   downstream: earnings before timing effects fitted on the NY Harbor and Gulf Coast cracks
#   corporate and other: the 2025-2026 average
#   cash = earnings + DD&A (9M 2026 annualised, SEC XBRL) - capex (my $18-21bn rule)
# Asset-level unit costs (Permian, TCO, Australian LNG, Guyana, Gulf of Mexico) aren't disclosed, so this
# is a regional build, not an asset build. Chemicals sit inside downstream and can't be separated.
import os, sys, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
    import rating_and_target as rt
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
s = pd.read_csv(os.path.join(D, 'chevron_quarterly_segments.csv'))
d = v.merge(s.rename(columns={'q': 'quarter'}), on='quarter')
days = {1: 90, 2: 91, 3: 92}
d['days'] = [days[int(x[-1])] + (1 if x[:4] == '2024' and x[-1] == '1' else 0) for x in d.quarter]
d['rev'] = d.days * (d.us_liq_kbd * d.us_liq_real + d.us_gas_mmcfd * d.us_gas_real + d.intl_liq_kbd * d.intl_liq_real + d.intl_gas_mmcfd * d.intl_gas_real) / 1e6
d['hess'] = (d.quarter >= '2025Q3').astype(int)
X = np.column_stack([np.ones(len(d)), d.rev, d.hess]); cu, *_ = np.linalg.lstsq(X, d.up / 1000, rcond=None)
print('upstream earnings = %.2f + %.3f x revenue %+.2f post-Hess ($bn a quarter), %d quarters' % (*cu, len(d)))
# downstream before timing effects
timing = {'2026Q1': -2940.0, '2026Q2': 1540.0, '2026Q3': -1580.0}
s['dn_x'] = (s.dn - s.q.map(timing).fillna(0)) / 1000
Xd = np.column_stack([np.ones(len(s)), s.ny211, s.gc211]); cd, *_ = np.linalg.lstsq(Xd, s.dn_x, rcond=None)
rd = s.dn_x - Xd @ cd; r2d = 1 - (rd ** 2).sum() / ((s.dn_x - s.dn_x.mean()) ** 2).sum()
print('downstream earnings before timing = %.2f + %.4f x NY crack + %.4f x Gulf Coast crack ($bn a quarter), r2 %.2f' % (*cd, r2d))
s['other'] = (s.adj - s.up - s.dn) / 1000
other = float(s[s.q >= '2025'].other.mean())
print('corporate and other: %.2f a quarter (2025-2026 average)' % other)
DDA = 18.162 / 3 * 4
print('DD&A: $%.1fbn a year (9M 2026 $18.162bn annualised, SEC XBRL)' % DDA)
last = v[v.quarter.isin(['2026Q1', '2026Q2', '2026Q3'])]
vol = {k: float(last[k].mean()) for k in ['us_liq_kbd', 'us_gas_mmcfd', 'intl_liq_kbd', 'intl_gas_mmcfd']}
us_gas = float(last.us_gas_real.mean())
LNG_A, LNG_S = 2.17, 0.0668          # lng_lag.py, three-month lag
INTL_DISC, US_DISC = -9.55, -18.73   # spot_or_futures_fit.py, fit_diagnostics.py (2023-2025 means)
BW = {2027: 77.13 - 72.06, 2028: 72.12 - 67.68, 2029: 72.12 - 67.68, 2030: 72.12 - 67.68}   # CME Dec settlements, 25 Nov
GC_OVER_NY = float((s.gc211 - s.ny211)[s.q >= '2023'].mean())
def year(y, b, c, show=False):
    g = 1.025 ** (min(y, 2030) - 2026)
    rev = 365 * g * (vol['intl_liq_kbd'] * (b + INTL_DISC) + vol['intl_gas_mmcfd'] * (LNG_A + LNG_S * b)
                     + vol['us_liq_kbd'] * (b - BW[y] + US_DISC) + vol['us_gas_mmcfd'] * us_gas) / 1e6
    up = 4 * cu[0] + cu[1] * rev + 4 * cu[2]
    dn = 4 * (cd[0] + cd[1] * c + cd[2] * (c + GC_OVER_NY))
    # Operating-cost response below $70 Brent: Chevron's operating costs fell $5.4bn as Brent went from $99 (2014) to
    # $44 (2016) and $1.1bn from $64 (2019) to $42 (2020) (SEC XBRL OperatingCostsAndExpenses). I use the middle of
    # those, $0.075bn of pre-tax cost per $1 of Brent below $70, kept at 70% after tax.
    earn = up + dn + 4 * other + 0.7 * 0.075 * max(70.0 - b, 0.0)
    f = earn + DDA - m.capex(b)
    if show:
        print('  %d: Brent $%.2f, crack $%.2f -> upstream revenue $%.1fbn, upstream $%.1fbn, downstream $%.1fbn, other $%.1fbn, earnings $%.1fbn, +DD&A -capex $%.1fbn = free cash $%.1fbn (regression: $%.1fbn)'
              % (y, b, c, rev, up, dn, 4 * other, earn, DDA - m.capex(b), f, m.fcf(y, b, c)))
    return f
# check: 9M 2026 at actual prices against reported cash before working capital
chk = d[d.quarter.isin(['2026Q1', '2026Q2', '2026Q3'])]
print('check, 9M 2026: adjusted earnings $%.1fbn + DD&A $18.2bn = $%.1fbn vs operating cash before working capital $%.1fbn'
      % (chk.adj.sum() / 1000, chk.adj.sum() / 1000 + 18.162, chk.cffo_xwc.sum()))
print('\nfree cash at the strip, bottom-up vs the regression:')
for y in m.YEARS: year(y, m.STRIP[y], m.CRACK[y], show=True)
orig = m.fcf
m.fcf = lambda y, b, c, uplift=0.0: year(y, b, c) + uplift
R = 0.07; PX27, DIV = 213.60, 7.12
fv = m.dcf(m.STRIP, m.CRACK, r=R); t = rt.target(R)
print('\nBOTTOM-UP at 7.0%%: fair value $%.2f, 12-month target $%.2f, return from $%.2f %+.1f%%' % (fv, t, PX27, 100 * ((t + DIV) / PX27 - 1)))
for r in (0.0626, (4.85 + 0.642 * 4.41) / 100):
    print('  at %.2f%%: fair value $%.2f, target $%.2f' % (100 * r, m.dcf(m.STRIP, m.CRACK, r=r), rt.target(r)))
m.fcf = orig
print('regression (spot fit) at 7.0%%: fair value $%.2f, target $%.2f' % (m.dcf(m.STRIP, m.CRACK, r=R), rt.target(R)))

if __name__ == '__main__':
    # How sure: resample the residuals of the upstream and downstream fits 1,000 times, refit, revalue.
    rng = np.random.default_rng(2026)
    ru = d.up.values / 1000 - X @ cu; cu0, cd0 = cu.copy(), cd.copy()
    tg = []; fvs = []
    m.fcf = lambda y, b, c, uplift=0.0: year(y, b, c) + uplift
    for _ in range(1000):
        cu[:] = np.linalg.lstsq(X, X @ cu0 + rng.choice(ru, len(ru)), rcond=None)[0]
        cd[:] = np.linalg.lstsq(Xd, Xd @ cd0 + rng.choice(rd.values, len(rd)), rcond=None)[0]
        fvs.append(m.dcf(m.STRIP, m.CRACK, r=R)); tg.append(rt.target(R))
    cu[:], cd[:] = cu0, cd0; m.fcf = orig
    tg, fvs = np.array(tg), np.array(fvs); ret = 100 * ((tg + DIV) / PX27 - 1)
    print('\nBOOTSTRAP of the bottom-up build (1,000 runs): fair value 90%% range $%.2f to $%.2f; target median $%.2f, 90%% range $%.2f to $%.2f'
          % (*np.percentile(fvs, [5, 95]), np.median(tg), *np.percentile(tg, [5, 95])))
    print('  from $%.2f: return below 0 in %.0f%% of runs; SELL band (under 2%%) %.0f%%, HOLD %.0f%%, BUY %.0f%%'
          % (PX27, 100 * (ret < 0).mean(), 100 * (ret < 2).mean(), 100 * ((ret >= 2) & (ret <= 12)).mean(), 100 * (ret > 12).mean()))

    # Rating triggers for "Neutral, negative skew": SELL if the base 12-month return falls below -5%,
    # BUY if it rises above +12% (the old BUY band at 7.0%). In curve dollars and in price.
    m.fcf = lambda y, b, c, uplift=0.0: year(y, b, c) + uplift
    base = rt.target(R); s0 = dict(m.STRIP)
    for k in m.STRIP: m.STRIP[k] = s0[k] + 1
    per = rt.target(R) - base
    m.STRIP.update(s0)
    for k in m.STRIP: m.STRIP[k] = s0[k]
    cap0 = m.capex; m.capex = lambda b: cap0(b) + 1; per_cap = base - rt.target(R); m.capex = cap0
    m.fcf = orig
    sell_t, buy_t = 0.95 * PX27 - DIV, 1.12 * PX27 - DIV
    print('\nTRIGGERS (bottom-up, 7.0%%): $1 on the whole curve moves the target $%.2f, $1bn a year of capex $%.2f' % (per, per_cap))
    print('  SELL if the target falls $%.2f (curve -$%.2f, or capex +$%.2fbn a year), or the price rises above $%.2f'
          % (base - sell_t, (base - sell_t) / per, (base - sell_t) / per_cap, (base + DIV) / 0.95))
    print('  BUY if the target rises $%.2f (curve +$%.2f, or capex -$%.2fbn a year), or the price falls below $%.2f'
          % (buy_t - base, (buy_t - base) / per, (buy_t - base) / per_cap, (base + DIV) / 1.12))
