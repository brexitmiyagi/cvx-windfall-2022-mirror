# Can Venezuela explain Q3 2026's Chevron-specific shortfall (-$2.35 vs its own history, pricing_lag_test.py)?
# Can the Partitioned Zone curtailment explain the first half's too-good ex-Tengiz numbers?
# Chevron doesn't publish its net Venezuelan barrels or the PZ curtailment, so these are bounds, not estimates.
#   Venezuela: three JVs at ~280,000 b/d gross (CFO, Q2 call, via S&P Global, 31 Jul 2026) to ~300,000 by year-end
#   (Wirth, Q3 call); Chevron stakes 30% (Petropiar) to 49% (Petroindependencia) per S&P Global; one month of
#   production entered Q3 (Q3 release). Merey averaged $93.75 in September (OPEC data via Archyde; secondary)
#   against EIA Brent spot $114.16 that month.
#   Partitioned Zone: 65 kbd of Chevron crude in 2025 (10-K); "curtailments" in 2026, size not disclosed.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv')).set_index('quarter')
ngl = pd.read_csv(os.path.join(D, 'chevron_intl_ngl_sales_quarterly.csv')).set_index('quarter').intl_ngl_sales_kbd
crude_q3 = v.loc['2026Q3', 'intl_liq_kbd'] - ngl['2026Q3']
chev_disc_q3 = -8.04                         # regional_decomposition.py: Chevron intl crude vs EIA Brent spot, Q3 2026
merey_disc = 93.75 - 114.16                  # September 2026
print('Chevron Q3 2026 international crude ~%.0f kbd; Merey vs EIA Brent spot in September %+.2f' % (crude_q3, merey_disc))
lo = (280 * 0.30 * 30 / 92, merey_disc * 0.6)     # low stake, discount 40% smaller (delivered US Gulf vs FOB)
hi = (300 * 0.49 * 30 / 92, merey_disc)
for lab, (kbd, d) in (('low', lo), ('high', hi)):
    eff = kbd / crude_q3 * (d - chev_disc_q3)
    print('  Venezuela %s case: %.0f kbd averaged over Q3 at %+.2f vs Dated -> %+.2f on Chevron\'s Q3 average' % (lab, kbd, d, eff))
print('  Against a Chevron-specific Q3 shortfall of -2.35, Venezuela is roughly 10% to 35% of it on these bounds.')
# Partitioned Zone, first half 2026, ex-Tengiz base
ex_tco_h1 = 460.0                            # tengiz_control.py crude basis: ~860 kbd intl crude less ~400 kbd TCO, rounded
for pz_disc in (-10.0, -15.0):
    eff = 65 / (ex_tco_h1 + 65) * (-2.53 - pz_disc)   # -2.53 = ex-TCO average discount before Hess
    print('PZ fully curtailed, PZ crude at %+.0f vs Dated: lifts the ex-Tengiz average by about %+.2f' % (pz_disc, eff))
print('Against the first half\'s ex-Tengiz $3 to $5 above Dated, the PZ explains at most about $1 to $1.50.')
