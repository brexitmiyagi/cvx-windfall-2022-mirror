# Scores the locked Q4 2026 pre-registration against what the companies report.
# Fill data/q4_2026_actuals.csv from the Q4 releases (and the two benchmark rows), then run this.
# It checks the hash first, so an edited pre-registration fails loudly.
import os, sys, json, hashlib, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..')
LOCKED = '1c7e464c2b1fe41c27c7da545a1be777042d31ab6830216013f3cb15b5bf76e6'
raw = open(os.path.join(R, 'preregistration', 'q4_2026.json'), 'rb').read()
if hashlib.sha256(raw).hexdigest() != LOCKED: sys.exit('Pre-registration file does not match the published hash. Stop.')
pre = json.loads(raw); act = pd.read_csv(os.path.join(R, 'data', 'q4_2026_actuals.csv'))
a = {(r.company, r.series): r.reported_q4_2026 for r in act.itertuples()}
fut, spot = a[('benchmark', 'q4_front_month_actual')], a[('benchmark', 'q4_eia_brent_spot_actual')]
have_bench = pd.notna(fut) and pd.notna(spot)
rows, hits, n = [], 0, 0
for L in pre['lines']:
    rep = a.get((L['company'], L['series']))
    if pd.isna(rep): print('  %-15s %-32s not reported yet' % (L['company'], L['series'])); continue
    n += 1; hit = L['range68_low'] <= rep <= L['range68_high']; hits += hit
    cond = fut + L['level_vs_front_month'] + L['dated_weight'] * (spot - fut) if have_bench else float('nan')
    print('  %-15s %-32s forecast %.2f, reported %.2f, miss %+.2f, %s | with actual Q4 oil: %.2f (miss %+.2f)'
          % (L['company'], L['series'], L['forecast'], rep, rep - L['forecast'], 'inside 68% range' if hit else 'OUTSIDE range', cond, rep - cond))
if n: print('\n%d of %d inside the 68%% range (about %.0f expected)' % (hits, n, 0.68 * n))
e = pre['chevron_q4_adjusted_eps']; rep = a.get(('Chevron', 'q4_adjusted_eps'))
if pd.notna(rep):
    print('Chevron Q4 adjusted EPS: forecast $%.2f (%.2f-%.2f), consensus $%.2f, reported $%.2f -> %s, and %s than consensus'
          % (e['forecast'], e['range68_low'], e['range68_high'], e['consensus_at_registration'], rep,
             'inside range' if e['range68_low'] <= rep <= e['range68_high'] else 'outside range',
             'closer' if abs(rep - e['forecast']) < abs(rep - e['consensus_at_registration']) else 'further'))
