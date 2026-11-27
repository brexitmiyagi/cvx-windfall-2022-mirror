# Region by region, from Table III of Chevron's 10-K (results of oil and gas producing activities,
# $ millions, affiliates at Chevron's share): what each region keeps from a dollar of revenue after
# production costs, royalties and other non-income taxes, and income tax. Asset-level costs aren't
# disclosed; regions are the closest the filings get. Main assets: U.S. (Permian, Gulf of America,
# DJ, Bakken), Other Americas (Guyana from July 2025, Argentina), Africa (Nigeria, Angola),
# Asia (Partitioned Zone, Israel, Bangladesh, Karachaganak), Australia (Gorgon and Wheatstone LNG),
# TCO (Tengiz, 50%).
# The check: the bottom-up model's upstream fit keeps 0.695 of each extra revenue dollar after tax.
# The marginal after-tax share by region is (1 - other-tax share of revenue) x (1 - income tax rate).
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
t = pd.read_csv(os.path.join(D, 'chevron_10k_table3_results_of_operations.csv'))
t['cash_cost_pct'] = 100 * t.production_expenses / t.revenue
t['other_tax_pct'] = 100 * t.taxes_other_than_income / t.revenue
t['income_tax_rate'] = 100 * t.income_tax / t.pre_tax.where(t.pre_tax > 0)
t['after_tax_cash_pct'] = 100 * (t.revenue - t.production_expenses - t.taxes_other_than_income - t.income_tax) / t.revenue
t['marginal_keep'] = (1 - t.taxes_other_than_income / t.revenue) * (1 - t.income_tax / t.pre_tax.where(t.pre_tax > 0))
for y in (2025, 2024):
    g = t[t.year == y]
    print('%d ($m; affiliates at Chevron\'s share)' % y)
    for r in g.itertuples():
        print('  %-16s revenue %6d | production cost %4.1f%% | royalties/other tax %4.1f%% | income tax rate %s | after-tax cash %4.1f%% | keeps %s of an extra $1'
              % (r.region, r.revenue, r.cash_cost_pct, r.other_tax_pct, '%4.1f%%' % r.income_tax_rate if r.pre_tax > 0 else '  n/a', r.after_tax_cash_pct, '%.2f' % r.marginal_keep if r.pre_tax > 0 else 'n/a'))
    ok = g[g.pre_tax > 0]
    w = (ok.marginal_keep * ok.revenue).sum() / ok.revenue.sum()
    print('  revenue-weighted share kept from an extra $1 of revenue: %.2f (bottom-up model upstream fit: 0.695)' % w)

# What the 10-K's lower marginal share does to the valuation: refit upstream with the slope fixed at
# the 2025 revenue-weighted 0.66, intercept re-solved so the line passes through the sample average.
import sys, io, contextlib
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m, rt = bu.m, bu.rt
m.fcf = lambda y, b, c, uplift=0.0: bu.year(y, b, c) + uplift
base_fv, base_t = m.dcf(m.STRIP, m.CRACK, r=0.07), rt.target(0.07)
cu0 = bu.cu.copy(); X = bu.X; yv = bu.d.up.values / 1000
slope = 0.66
A = np.column_stack([X[:, 0], X[:, 2]]); rest, *_ = np.linalg.lstsq(A, yv - slope * X[:, 1], rcond=None)
bu.cu[:] = [rest[0], slope, rest[1]]
fv2, t2 = m.dcf(m.STRIP, m.CRACK, r=0.07), rt.target(0.07)
bu.cu[:] = cu0
print('upstream slope 0.695 (fit) -> fair value $%.2f, target $%.2f; slope 0.66 (10-K regions) -> fair value $%.2f, target $%.2f' % (base_fv, base_t, fv2, t2))
