# Numbers behind the catalyst calendar and the risk register (base 7.0%).
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
    import cross_checks_and_bridge as cc
print("my capex rule: 2027 at the strip $%.1fbn, 2028 $%.1fbn" % (m.capex(m.STRIP[2027]), m.capex(m.STRIP[2028])))
print('upside if the war widens and the curve rises $5: target $%.2f (%+.2f)' % (cc.target_deck(0.07, 5, 5), cc.target_deck(0.07, 5, 5) - cc.base))
print('litigation: the 10-Q booked $190m more in 9M 2026 US downstream: $%.2f a share' % (190 / 1965.42))
print('any one-off tax or charge: $%.2f a share per $1bn' % (1000 / 1965.42))
