# The bridge to the Street on the bottom-up engine, so every Chevron number comes from one model.
# 1) What flat Brent shift does consensus EPS ($16.50 for 2027, $13.13 for 2028) need in the bottom-up
#    build (cracks at my strip)? 2) Put that oil into the options-weighted target. 3) What discount rate
#    then gives the Street's $241.63 average target? 4) At 7.0%, how much higher must the whole curve be?
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m, rt = bu.m, bu.rt
SH, ST, R = m.SH, 241.625, 0.07
earn = lambda y, b, c: bu.year(y, b, c) - bu.DDA + m.capex(b)
def brent_for(y, eps, sh):
    lo, hi = 20.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if earn(y, mid, m.CRACK[y]) < eps * sh / 1000 else (lo, mid)
    return mid
b27, b28 = brent_for(2027, 16.50, SH * 0.973), brent_for(2028, 13.13, SH * 0.973 ** 2)
print('bottom-up: earnings at the strip 2027 $%.1fbn, 2028 $%.1fbn; consensus EPS needs Brent 2027 $%.2f (+$%.2f), 2028 $%.2f (+$%.2f)'
      % (earn(2027, m.STRIP[2027], m.CRACK[2027]), earn(2028, m.STRIP[2028], m.CRACK[2028]), b27, b27 - m.STRIP[2027], b28, b28 - m.STRIP[2028]))
s27, s28 = b27 - m.STRIP[2027], b28 - m.STRIP[2028]
m.fcf = lambda y, b, c, uplift=0.0: bu.year(y, b, c) + uplift
def target_deck(r, a27, a28):
    def one(bx):
        pb = {2027: m.STRIP[2027] + a27}
        for y in (2028, 2029, 2030): pb[y] = max(m.STRIP[y] + a28 + bx - 72.12, 1.0)
        aa = m.dcf(pb, m.CRACK, r=r, start=2028); cc = m.fcf(2028, pb[2028], m.CRACK[2028]) / 0.059 / SH * 1000
        return max((aa + cc) / 2, 0.0)
    return sum(p * one(bx) for bx, p in zip(rt.cdf.brent.values, rt.probs))
base = target_deck(R, 0, 0); t_oil = target_deck(R, s27, s28)
lo, hi = 0.05, 0.15
for _ in range(50):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if target_deck(mid, s27, s28) > ST else (lo, mid)
print('my target $%.2f; with the Street\'s oil $%.2f, which is $%+.2f against the Street\'s $%.2f; the Street\'s oil and target together imply %.2f%%' % (base, t_oil, t_oil - ST, ST, 100 * mid))
lo, hi = 0.0, 30.0
for _ in range(50):
    mid2 = (lo + hi) / 2
    lo, hi = (mid2, hi) if target_deck(R, mid2, mid2) < ST else (lo, mid2)
print('at 7.0%%, the Street\'s target needs the whole curve $%.2f higher' % mid2)
