# Tengizchevroil: what Chevron's half earns, and the value at risk if the cash stopped when the
# licence ends in 2033 (Wirth has called the extension a top priority). Discounted at my house rate.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
t = pd.read_csv(os.path.join(HERE, '..', 'data', 'tco_summarized.csv'))
for _, r in t.iterrows():
    print('%s: TCO net income $%.0fm (100%%), Chevron 50%% = $%.0fm' % (r.period, r.tco_net_income_musd, r.tco_net_income_musd * r.chevron_share))
SH, R, G = 1965.42, (4.85 + 0.642 * 4.41) / 100, 0.01
for cf in (1.5, 1.75, 2.0):          # $bn a year to Chevron, my range
    v = cf / (R - G) / (1 + R) ** 7  # perpetuity from 2034, discounted from end-2026
    print('TCO cash $%.2fbn/yr after 2033 at %.2f%%: $%.1fbn = $%.2f a share' % (cf, 100 * R, v, v / SH * 1000))
