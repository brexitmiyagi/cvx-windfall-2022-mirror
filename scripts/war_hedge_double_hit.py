# The thesis in one script: Chevron is priced as a permanent war hedge.
# 1) What cost of equity (and so what beta) does $210.95 imply if oil follows the CME curve?
# 2) What is it worth at the curve if its beta goes back to the long-run 0.94 (beta_regime.py)?
#    That's the double hit: oil and the discount rate move against it at the same time.
# Same cash model as fair_value_target_scenarios.py (capex rule, 2.5% growth to 2030, 1% after).
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
RF, ERP, PX, DIV = 4.85, 4.41, 210.95, 7.12
lo, hi = 0.02, 0.20
for _ in range(80):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if m.dcf(m.STRIP, m.CRACK, r=mid) > PX else (lo, mid)
r_imp = mid
print('cost of equity that makes $%.2f fair at the curve: %.2f%%, which is a beta of %.2f on a 4.41%% premium' % (PX, 100 * r_imp, (100 * r_imp - RF) / ERP))
for label, beta in [('war-hedge beta, 60 months (0.47 raw)', 0.47), ('my house rate (0.642 adjusted)', 0.642), ('long-run beta 2011-2026', 0.94), ('beta of 1.0', 1.0)]:
    r = (RF + beta * ERP) / 100
    print('%-40s cost of equity %.2f%%: fair value at the curve $%.2f (%+.1f%% vs price)' % (label, 100 * r, m.dcf(m.STRIP, m.CRACK, r=r), 100 * (m.dcf(m.STRIP, m.CRACK, r=r) / PX - 1)))
# split the double hit: from "today's oil + war beta" to "curve + long-run beta"
r_war, r_lr = (RF + 0.47 * ERP) / 100, (RF + 0.94 * ERP) / 100
oil_now = {y: 93.15 for y in m.YEARS}          # 2026 Jan-Sep average Brent held flat
crack_now = {y: 55.25 for y in m.YEARS}        # 2026 Jan-Sep average NY 2-1-1 crack held flat
a = m.dcf(oil_now, crack_now, r=r_war); b = m.dcf(m.STRIP, m.CRACK, r=r_war); c = m.dcf(m.STRIP, m.CRACK, r=r_lr)
print('\nthe double hit, per share:')
print('  2026 oil and cracks held flat, war-hedge beta: $%.2f' % a)
print('  oil and cracks move to the curve, same beta: $%.2f (oil leg %+.2f)' % (b, b - a))
print('  beta goes back to 0.94 as well: $%.2f (rate leg %+.2f)' % (c, c - b))
print('  price $%.2f' % PX)
