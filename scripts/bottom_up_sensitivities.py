# Two sensitivities on the bottom-up engine: the whole curve $5 higher, and refining back to 2025's crack.
import os

import sys, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m, rt = bu.m, bu.rt
m.fcf = lambda y, b, c, uplift=0.0: bu.year(y, b, c) + uplift
base_fv = m.dcf(m.STRIP, m.CRACK, r=0.07); base_t = rt.target(0.07)
s0 = dict(m.STRIP)
for k in m.STRIP: m.STRIP[k] = s0[k] + 5
t5 = rt.target(0.07); m.STRIP.update(s0)
fv25 = m.dcf(m.STRIP, {y: 25.65 for y in m.YEARS}, r=0.07)
print('target %.2f, curve+5 target %.2f (%+.2f); fair value %.2f, 2025 crack fair value %.2f (%+.2f)' % (base_t, t5, t5 - base_t, base_fv, fv25, fv25 - base_fv))
