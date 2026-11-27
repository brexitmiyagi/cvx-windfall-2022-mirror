# Scoring the buyback against the Hess share issue.
# 10-Q Q3 2026: $46.5bn spent on 294m shares under the program that started in April 2023.
# Hess closed 18 July 2025 with 301.25m new Chevron shares; Chevron closed at $150.04 that day.
# Net: the cash went out, the shares came back. The question is what the round trip cost.
SPENT, BOUGHT, ISSUED, HESS_PX, NOW = 46.5e9, 294e6, 301.25e6, 150.04, 210.95
avg = SPENT / BOUGHT
print('average buyback price $%.2f; Hess issue price $%.2f' % (avg, HESS_PX))
print('net shares since April 2023: %+.2fm' % ((ISSUED - BOUGHT) / 1e6))
print('bought high, issued low: %.0fm shares x $%.2f = $%.2fbn, %.1f%% of the money spent' % (BOUGHT / 1e6, avg - HESS_PX, BOUGHT * (avg - HESS_PX) / 1e9, 100 * (avg - HESS_PX) / avg))
print('Hess paid in stock was worth $%.1fbn at the close and $%.1fbn at $%.2f' % (ISSUED * HESS_PX / 1e9, ISSUED * NOW / 1e9, NOW))
