# cvx-windfall-2022-mirror

This is the data and code behind my sector note "Physical Brent's 2026 Premium: ConocoPhillips' Crude Collected It, Fuel Buyers Paid It", its appendix, and the Chevron (CVX) view.

The finding comes from dated_weights.py. For each producer line I regress realised price minus the ICE front month on the gap between EIA Brent spot and the front month. The data is Q1-Q3 of 2021, 2022, 2025 and 2026, with an intercept per episode. Results:
- ConocoPhillips' three international crude streams carry weights of 1.2 to 1.7, with 95% intervals clear of zero.
- TotalEnergies is near zero.
- Exxon is in between.
- Chevron, BP and Equinor can't be called on two squeezes.

who_paid.py shows the other side: TotalEnergies' European Refining Margin Marker rose through the quarters when the premium was widest.

The Chevron call is HOLD: 12-month target $212.04 and fair value $190.78 from bottom_up_model.py, about +2.6% with the dividend from $213.60.

A note on labels: EIA's series is "Europe Brent Spot Price FOB", not Platts Dated. In November it sat $0.13 from CME's Dated swap.

## How to run it

Python 3 with pandas and numpy. Run any script from anywhere, they find their own data:

    python scripts/mirror_2022.py
    python scripts/beta_and_cost_of_equity.py
    python scripts/earnings_model.py
    python scripts/q4_forecast.py
    python scripts/windfall_decomposition.py
    python scripts/peers_and_robustness.py
    python scripts/model_robustness.py
    python scripts/venezuela_value.py
    python scripts/fair_value_target_scenarios.py
    python scripts/peer_table.py
    python scripts/backtest_implied_brent.py
    python scripts/tco_licence_risk.py
    python scripts/options_implied_brent.py
    python scripts/upstream_from_barrels.py
    python scripts/backtest_implied_brent_quarterly.py
    python scripts/beta_regime.py
    python scripts/buyback_round_trip.py
    python scripts/plan_track_record.py
    python scripts/capex_budget_days.py
    python scripts/october_november.py
    python scripts/war_hedge_double_hit.py
    python scripts/past_supply_shocks.py
    python scripts/atlantic_gap.py
    python scripts/implied_cost_of_equity_history.py
    python scripts/hedge_premium.py
    python scripts/rating_and_target.py
    python scripts/hedge_replication.py
    python scripts/cross_checks_and_bridge.py
    python scripts/catalysts_and_risks.py
    python scripts/spot_vs_futures.py
    python scripts/spot_or_futures_fit.py
    python scripts/fit_diagnostics.py
    python scripts/peer_realisations.py
    python scripts/buyback_sotp_and_peers.py
    python scripts/lng_lag.py
    python scripts/peer_realisations_quarterly.py
    python scripts/bottom_up_model.py
    python scripts/peer_realisations_quarterly.py 2022
    python scripts/anomaly_checks.py
    python scripts/forward_physical_premium.py
    python scripts/market_priced_it.py
    python scripts/dated_weights.py
    python scripts/who_paid.py
    python scripts/bridge_bottom_up.py
    python scripts/bottom_up_sensitivities.py
    python scripts/woodside_lng_lag.py
    python scripts/full_uncertainty.py            (CONV=all for the pessimistic cash-conversion pool)
    python scripts/regional_economics.py
    python scripts/who_paid_regression.py
    python scripts/reserves_value_decomposition.py
    python scripts/build_excel_model.py

Run earnings_model.py before q4_forecast.py and windfall_decomposition.py, and options_implied_brent.py before fair_value_target_scenarios.py, they write files the later ones read. The quarterly backtest takes a minute or two. My own output is in results/.

## What each script gives you

- mirror_2022.py: the 9M 2022 vs 9M 2026 table, payout ratios for 2022 to 2026, the 2023 to 2025 free cash flow yields (6.6%, 5.4%, 5.9%), and the buyback and Hess issue prices.
- beta_and_cost_of_equity.py: raw beta 0.47 on 60 monthly returns against SPY, adjusted beta 0.642, my house cost of equity 7.68%, and the 6.90%, 8.58% and 9.26% alternatives.
- earnings_model.py: the fit of adjusted earnings (2026 timing effects taken out) on EIA spot Brent and the NY 2-1-1 crack, EPS at the strip, and the Brent each consensus number needs ($90.56 and $84.15).
- q4_forecast.py: Q4 2026 adjusted EPS before timing effects, $5.28, range $4.99 to $5.57, on EIA daily prices through 24 November.
- windfall_decomposition.py: upstream vs downstream in 9M 2025 and 9M 2026 (45.9% of the increase was refining), and how much faster the crack fades than Brent on the curve.
- peers_and_robustness.py: the 2022 comparison on nine-month average prices, on free cash and on operating cash, and what the higher 10-year should have done to the multiple.
- model_robustness.py: the earnings fit on 2023-25 only, the Gulf Coast crack instead of NY Harbor, leave-one-out misses.
- venezuela_value.py: a rough value of the Venezuelan joint ventures. It's context in the piece, not part of the value.
- fair_value_target_scenarios.py: the main model, at my old 7.68% CAPM rate: the options-weighted 12-month target ($191.27), the same with Chevron's plan ($220.08), fair value at the strip ($167.55), the capex rule, production growth, the grid, the sum of the parts, the reconciliation with Chevron's breakeven and growth targets, my earlier judgment scenarios kept for comparison, and the cost of equity the price implies at the curve (6.26%).
- peer_table.py: six majors on one yardstick, on operating cash before working capital and on replacement cost (the Europeans' FIFO inventory gains taken out), anchored on the 2026 run-rate and on 2025 cash. Prints the Atlantic gap.
- backtest_implied_brent.py: the annual test of the implied-Brent signal on Chevron, Exxon and ConocoPhillips since 2012, and where the 2025 readings stand.
- options_implied_brent.py: fits the volatility smile to CME WTI options on the Dec 2027 and Dec 2028 futures (25 Nov 2026 settlements), moves it onto Brent with the futures spread, and prints the market's odds of each Brent level.
- upstream_from_barrels.py: upstream built from volumes and realised prices in each 10-Q, and the Brent sensitivity it implies ($486m a year) against the top-down fit ($460m).
- backtest_implied_brent_quarterly.py: the quarterly test, against trailing Brent, spot and a forward proxy, with a non-overlapping check and a year-shuffle test.
- beta_regime.py: rolling 36-month betas and the SPY-Brent correlation since 2013.
- buyback_round_trip.py: the 2023 buyback against the Hess share issue.
- plan_track_record.py: Chevron's February 2023 targets against what happened.
- capex_budget_days.py: how Chevron traded around eight December budget announcements.
- october_november.py: the October rally and November sell-off across the majors.
- war_hedge_double_hit.py: the cost of equity and beta the price implies at the curve (6.26%, 0.32), and fair value at four betas ($188.20, $167.55, $141.01, $136.68).
- past_supply_shocks.py: eight past episodes since 1996 where Brent was up 30%+ and stocks and oil moved apart, what Chevron and Exxon did against SPY over the next 12 and 24 months, and Chevron's beta before and after.
- atlantic_gap.py: the six-major gap at my rate, at each company's own 5-year and long-run beta, the cost of equity each price implies at the curve, and the TotalEnergies vs US cash-yield gap 2017-2025.
- implied_cost_of_equity_history.py: the decisive test. The cost of equity Chevron's (and Exxon's and ConocoPhillips') price implied every quarter since 2013, on trailing cash and on a forward proxy, and where today sits.
- hedge_premium.py: the premium over fair value at the pre-war beta ($30.53 a share, $60.0 billion; fair value $180.42) against a year of at-the-money calls on all of Chevron's production ($6.76).
- rating_and_target.py: the 12-month target at three discount rates, the base ($200.79 at 7.0%), the plan share BUY needs (92%), and the flat Brent at 7.0% ($74.83).
- data/beta_robustness_weekly_daily.csv: weekly and daily betas vs SPY and ACWI, computed from Seeking Alpha daily closes in the browser; the windows are listed in the file.
- data/street_consensus_2026_11_27.csv: Seeking Alpha's Wall St. ratings and price targets.
- hedge_replication.py: Chevron's 2026 dollar move per $1 of the Brent front-month future ($0.69, 95% range $0.46 to $0.92; $0.48 on EIA spot as a check), the Dec 2027 Brent 85/110 call spread sized to it ($3.29 a share), the premium as a multiple of it (9.3x), oil-only volumes, and the oil-neutral Europe/Chevron pair ratio ($0.46).
- cross_checks_and_bridge.py: the standardized-measure multiple 2014-2025 and value at the median ($124.56), mid-cycle free cash yield against Exxon and ConocoPhillips ($275.98), the bridge to the Street's $241.63 (their EPS needs $90.56 and $84.15 Brent, and their target then implies 8.14%), the sensitivity grid, the risk register sizes and the catalyst thresholds (HOLD below $203.83, BUY below $185.63).
- catalysts_and_risks.py: my capex rule for 2027 and 2028, the upside if the war widens, litigation and one-off charge sizes.
- build_excel_model.py: writes the client workbook. All output cells are formulas.
- data/chevron_standardized_measure.csv: the 10-K standardized measure, 2014-2025, from Table VI of four 10-Ks.
- data/cme_brent_options_dec2027_2026_11_25.csv and data/cvx_weekly_2026.csv: the Brent option settlements and Chevron's weekly closes used for the hedge.
- tco_licence_risk.py: TCO's earnings from the 10-Q and the value at risk if Tengiz cash stopped after 2033.
- brent_futures_quarterly.py: quarterly averages of the ICE Brent front-month future, for the futures version of the fits.
- spot_vs_futures.py: EIA spot (Dated) Brent against the ICE front-month future, monthly since 2015 and daily in 2026 (October +$15.83 a month, the widest in this data, which starts in 2015; 30 September +$19.08).
- spot_or_futures_fit.py: Chevron's international liquids realisation against spot and the future by quarter. Before the war it ran $9.55 below spot (sd $1.79) and $8.69 below the future; in 2026, $6.55 below spot and $1.88 below the future, so it moved much closer to spot. Then both fits side by side: spot $185.86 fair value, $200.79 target, SELL; future $200.39, $215.78, HOLD.
- reserves_value_decomposition.py: why the standardized measure fell from $145.0 billion to $111.8 billion over 2024-2025, line by line, and the split into barrels (18%) and value per barrel (82%).
- fit_diagnostics.py: the four checks behind the method. The fair-value gap between the two fits split by coefficient (Brent slope +$18.10, constant -$22.72, crack +$9.18, post-Hess +$9.96, total +$14.53). Out of sample, fitted on 2023-2025 and predicting 2026: spot misses by $4.22bn a quarter (root mean square), the future by $4.50bn. A 1,000-run residual bootstrap: fair value 90% range $110 to $247, target $144 to $260, SELL in 54% of runs. And the same realisation test on US liquids against WTI spot and the WTI front month, which can't decide because WTI barely had a spot premium (+$1.66).
- peer_realisations.py: the change in each major's realised international oil price, 9M 2025 to 9M 2026 (Exxon: 4Q 2025 to 1-3Q 2026), against the change in Dated spot (+$22.34) and the front-month future (+$18.78). Chevron, ConocoPhillips (EMENA, Alaska, Asia Pacific) and BP Europe moved with spot; TotalEnergies, BP Rest of World and Exxon non-US didn't. Shell doesn't publish a realised liquids price.
- buyback_sotp_and_peers.py: free cash after the dividend against the $10-12bn annualised buyback ($17.8bn in 2027, $10.3bn in 2028, $8.5bn in 2029, $7.8bn in 2030), net debt ($20.7bn), the upstream/downstream split at 7.0% ($136.66 and $49.19), and where Chevron ranks against five peers on my six-major ruler (cheapest of the three US majors, third of six).
- bottom_up_model.py: the base engine. Volumes x realisations by region from the 10-Qs (international liquids on Dated less Chevron's 2023-2025 discount, international gas on a three-month oil lag, US liquids on WTI less its discount, US gas held at the 2026 average), upstream earnings fitted on that revenue, downstream on the NY Harbor and Gulf Coast cracks (r2 0.96), corporate costs, plus DD&A ($24.2bn), less the capex rule. Check: 9M 2026 earnings plus DD&A $43.3bn vs reported cash before working capital $43.4bn. Fair value $190.78, target $212.04, a 1,000-run bootstrap (target 90% range $194 to $234, negative return in 30% of runs), and the rating triggers (SELL if the curve falls $3.21, capex runs $2.08bn a year above my rule or the price passes $230.70; BUY if the curve rises $3.97, capex is $2.57bn lower or the price falls below $195.68). full_uncertainty.py adds my judgement calls to the fit: target 90% range $189 to $251, negative return in 24% of draws; that's the range the article quotes.
- lng_lag.py: Chevron's international gas realisation fits Brent lagged three months best (r2 0.64, $0.67/mcf per $10). Q4 2026 $8.60, Q1 2027 about $9.16; the lag is worth about $44m of revenue in Q4 and $322m in Q1 2027 against November-level oil.
- peer_realisations_quarterly.py: realised prices for Chevron, ConocoPhillips (Alaska, EMENA, Asia Pacific crude), BP (Europe, Rest of World liquids), TotalEnergies, Exxon (non-US crude) and Equinor (Norway and International liquids), quarterly Q1-Q3 2025 and 2026, against Dated, Dated lagged a month, the front-month future and the future lagged a month. Prints which benchmark each tracks, the share of the premium captured, and the pre-registered Q4 2026 realisations.
- data/peer_realised_liquids_quarterly.csv: those realisations, each with its filing link.
- peer_realisations_quarterly.py 2022: the same classification on Q1-Q3 2021 vs Q1-Q3 2022 (gap +$0.01 to +$5.25). ConocoPhillips, BP and TotalEnergies classify the same way in both squeezes; Chevron (future in 2022, Dated in 2026) and Exxon (Dated in 2022, future in 2026) switch.
- anomaly_checks.py: (1) Chevron's above-100% capture: the step came in 2025Q3 when Hess joined (discount to the future -$9.17 to -$4.83); the Partitioned Zone (65 kb/d) would need to sell $47 below average to explain it; from the post-Hess quarter Chevron captured 82%. (2) Chevron's US liquids: mostly arithmetic (realised moves $0.72 per $1 of WTI); propane's falling share of WTI (44% to 36%) explains about a quarter of the 2026 miss. (3) ConocoPhillips Alaska: the ANS marker fell against Brent in 2026, so ANS doesn't explain it.
- forward_physical_premium.py: CME's Dated Brent (Platts) swap minus its Brent ICE calendar swap, by month. On 25 November: December +$6.65, January +$4.33, May +$1.78. Also builds the Q4 benchmarks the pre-registered forecasts use.
- capture_cme_swaps.js: run in a cmegroup.com tab to capture those settlements; CME only shows about five trade dates, so this builds the series going forward.
- market_priced_it.py: weekly 2026 returns of the Dated-linked group minus the futures-linked group on the change in the gap, controlling for oil and SPY. +0.01% a week per $1 (t 0.28): not priced, and rationally, since $1 for a year is about 0.09% of Chevron's market cap.
- data/peer_realised_liquids_quarterly_2021_2022.csv, data/cme_dated_vs_front_month_swaps.csv, data/sa_weekly_closes_majors_2026.csv, data/eia_propane_mont_belvieu_monthly.csv, data/bp_marker_prices_ans_brent.csv: the new inputs, each with its source.
- dated_weights.py: the headline estimate, one Dated weight per producer line with a 95% interval, pooled and by episode. Also prints the pre-registered Q4 2026 realisations (68% prediction intervals) from the same regression.
- who_paid.py: TotalEnergies' European Refining Margin Marker and the NY Harbor 2-1-1 crack against the spot-future gap, quarterly 2025-2026.
- data/tte_european_refining_margin_marker.csv: the marker, with filing links.
- dated_weights.py now also prints the robustness checks. With the oil price level added as a regressor, every interval is too wide to read, because the gap and the level move together. As a percentage of the front month: ConocoPhillips 1.16 to 1.72, all intervals clear of zero; Exxon 1.02; Chevron 0.73 (0.02 to 1.44); TotalEnergies 0.33. It also prints Chevron's Q1 2027 international liquids from the CME swaps ($83.36).
- bridge_bottom_up.py: the Street bridge on the bottom-up engine. Consensus EPS needs Brent $87.01 (2027) and $80.74 (2028); with that oil my target is $240.34 against the Street's $241.63, an implied 6.93%. At 7.0% the Street's target needs the curve $7.08 higher.
- bottom_up_sensitivities.py: on the bottom-up engine, the curve +$5 takes the target to $229.91; refining at 2025's crack takes $19.60 off fair value.
- woodside_lng_lag.py and data/woodside_realised_prices.csv: Woodside's produced-LNG price fits Brent lagged three months with an r2 of 0.97 over seven quarters, against 0.46 with no lag.
- full_uncertainty.py: 1,000 joint draws. Each varies the fit error and my judgment calls together: the quality discounts, US gas, the capex rule (plus or minus $1.5bn), cash conversion and the cost of equity (6.26% to 7.68%). With cash conversion drawn from 2025-2026, after TCO's expansion: median target $208.60, 90% range $180.58 to $238.78, negative return in 44%, below -5% in 23%. Drawn from 2023-2026, including TCO's build years: median $188.36, below -5% in 60%.
- regional_economics.py and data/chevron_10k_table3_results_of_operations.csv: the 10-K's Table III by region, with production cost, royalties and other taxes, income tax, after-tax cash, and the share of an extra revenue dollar kept. The revenue-weighted share is 0.66 in 2025, against the model's 0.695; using 0.66 moves the target from $202.27 to $203.32.
- who_paid_regression.py: monthly 2015-2026, the change in the NY Harbor product margin over the front month on the change in the spot-future gap. Pass-through 0.52 (0.21 to 0.84), about the same before and after 2022. The levels regression (3.35) is confounded by product shortages that also widen the gap, so I don't use it.
- data/peer_realised_liquids_2025_2026.csv: the peer realisations, each with its filing link.
- data/sa_wti_front_month_futures_monthly.csv: Seeking Alpha CL1:COM weekday closes, averaged by month.
- data/sa_brent_front_month_futures_monthly.csv and data/sa_brent_front_month_futures_daily_2026.csv: Seeking Alpha CO1:COM closes.


## My Q4 2026 calls

Written down on 28 November 2026, before any of these companies reported. Realised prices in $ a barrel, with my 68% range. I built them against the ICE front-month future, before I moved the Chevron work over to Dated Brent, and I'm not changing them. I'll score each one against both the front month and Dated within 48 hours of each report, misses included.

- ConocoPhillips, Alaska crude: $108.62 ($105.56 to $111.67)
- ConocoPhillips, EMENA crude: $106.06 ($103.09 to $109.03)
- ConocoPhillips, Asia Pacific crude: $110.04 ($106.40 to $113.68)
- BP, Europe liquids: $104.47 ($98.93 to $110.01)
- BP, Rest of World liquids: $97.34 ($91.55 to $103.14)
- TotalEnergies, average liquids (consolidated): $94.48 ($92.14 to $96.81)
- ExxonMobil, non-US crude: $93.66 ($91.89 to $95.44)
- Equinor, E&P Norway liquids: $106.60 ($102.34 to $110.86)
- Equinor, E&P International liquids: $92.72 ($90.24 to $95.21)
- Chevron, international liquids: $96.07 ($93.32 to $98.82)
- Chevron, adjusted EPS: $5.28 ($4.99 to $5.57), against a consensus of $5.65 from 20 analysts
- Chevron, international crude against Dated: about $8 under, same as Q3. If it's less than about $4 under, the first half's edge was real and I'm wrong.

## Sources

- Chevron Q3 2026 earnings release (8-K exhibit 99.1): https://www.sec.gov/Archives/edgar/data/93410/000009341026000196/a09302026ex9918-k.htm
- Chevron Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/93410/000009341026000200/cvx-20260930.htm
- Chevron quarterly 8-K releases Q1 2022 to Q3 2026, from the filing index: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000093410&type=8-K
- SEC XBRL company facts for Chevron: https://data.sec.gov/api/xbrl/companyfacts/CIK0000093410.json
- EIA Brent and NY Harbor spot prices: https://www.eia.gov/dnav/pet/pet_pri_spt_s1_d.htm
- CME Brent and WTI futures settlements, 25 November 2026: https://www.cmegroup.com/markets/energy/crude-oil/brent-crude-oil.settlements.html
- US Treasury par yield curve: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve
- Seeking Alpha closing prices for CVX and SPY, and consensus estimates: https://seekingalpha.com/symbol/CVX/earnings/estimates
- Venezuela plan, 2 September 2026: https://www.ogj.com/general-interest/companies/news/55402367/chevron-expands-venezuela-acreage-targets-600000-b-d-production

- Exxon Q3 2026 release: https://www.sec.gov/Archives/edgar/data/2115436/000211543626000018/livef8k3q26991.htm
- Exxon Q3 2022 release: https://www.sec.gov/Archives/edgar/data/34088/000003408822000057/f8k3q22991.htm
- Tengiz licence to 2033: https://en.orda.kz/chevron-ceo-names-tengiz-contract-extension-a-top-priority-8430/
- Chevron 2026 capex budget (upstream about $17 billion, downstream about $1 billion): https://worldoil.com/news/2025/12/4/chevron-sets-2026-capex-at-18-19-billion-prioritizes-high-return-upstream-growth
- Chevron investor day targets, 12-13 November 2025: https://www.offshore-technology.com/news/chevron-targets-free-cash-flow-growth/
- Golden Triangle Polymers startup (Argus, 19 October 2026): https://www.argusmedia.com/en/news-and-insights/market-opinion-and-analysis-blog/golden-triangle-polymers-cracker-startup
- Damodaran implied equity risk premium: https://pages.stern.nyu.edu/~adamodar/
- SEC XBRL company facts for Exxon, ConocoPhillips, Shell, TotalEnergies and BP: https://data.sec.gov/api/xbrl/companyfacts/CIK0000034088.json (swap in 0001163165, 0001306965, 0000879764, 0000313807)
- Exxon 10-K for 2014 (2013 and 2014 operating cash, not in the XBRL feed): https://www.sec.gov/Archives/edgar/data/34088/000003408815000013/xom10k2014.htm
- ConocoPhillips 10-K for 2025 (2023 to 2025 capex): https://www.sec.gov/Archives/edgar/data/1163165/000116316526000009/cop-20251231.htm
- ConocoPhillips Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1163165/000116316526000045/cop-20260930.htm
- Shell Q3 2026 and Q3 2022 results: https://www.sec.gov/Archives/edgar/data/1306965/000162828026068044/quarterlyexhibit992-q32026.htm and https://www.sec.gov/Archives/edgar/data/1306965/000130696522000027/q32022exhibit992.htm
- TotalEnergies Q3 2026 and Q3 2022 results: https://www.sec.gov/Archives/edgar/data/879764/000110465926119833/tm2628392d1_ex99-1.htm and https://www.sec.gov/Archives/edgar/data/879764/000110465922111779/tm2228787d1_ex99-1.htm
- BP Q3 2026 and Q3 2022 results: https://www.sec.gov/Archives/edgar/data/313807/000031380726000018/a30092026bp6kq3.htm and https://www.sec.gov/Archives/edgar/data/313807/000031380722000029/a30092022bp6kq3.htm
- TotalEnergies NYSE listing of ordinary shares (8 December 2025): https://www.sec.gov/Archives/edgar/data/879764/000110465925119004/tm2526657d2_ex99-1.htm
- EIA Brent annual and daily: https://www.eia.gov/dnav/pet/hist/RBRTEA.htm
- Seeking Alpha month-end total-return prices for CVX, XOM, COP, SHEL, TTE, BP and SPY

- CME WTI options settlements, Dec 2027 (LOZ27) and Dec 2028 (LOZ28), and Brent and WTI futures, 25 November 2026: https://www.cmegroup.com/markets/energy/crude-oil/light-sweet-crude.settlements.options.html
- EIA WTI futures contract 4 and spot prices: https://www.eia.gov/dnav/pet/pet_pri_fut_s1_d.htm
- Chevron 10-Qs 2023-2026, Selected Operating Data, from the filing index: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000093410&type=10-Q
- Chevron February 2023 investor day release: https://www.businesswire.com/news/home/20230228005662/en
- Exxon Q3 2026 and Q3 2022 releases (cash flow excluding working capital): https://www.sec.gov/Archives/edgar/data/2115436/000211543626000018/livef8k3q26991.htm and https://www.sec.gov/Archives/edgar/data/34088/000003408822000057/f8k3q22991.htm
- ConocoPhillips 10-Qs 2023-2026 (capex and operating cash): https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001163165&type=10-Q
- Kazakhstan's disputes with oil majors (Reuters via BOE Report, 21 July 2026): https://boereport.com/2026/07/21/kazakhstans-disputes-with-oil-majors/
- Brent's November fall (The National, 10 November 2026): https://www.thenationalnews.com/business/energy/2026/11/10/brent-falls-below-90-a-barrel-for-the-first-time-since-august/

## Things to be careful with

- The like-for-like implied cost of equity test can't use real historical futures curves (paid ICE/CME archives). Today's reading uses the curve's 2027-2030 average; history uses a 4-month WTI future. The full model and the trailing method disagree (6.26% vs 8.2%) and both sit inside Chevron's normal range.
- The call-spread sizing uses this year's weekly relationship between Chevron and the Brent front-month future. It's loose: a correlation of 0.66 and an r2 of 0.44 over 47 weeks, with a 95% range of $0.46 to $0.92 a share per $1. Treat the 0.69 barrels a share as an estimate, not a hedge ratio.
- Spot vs futures: on roll days the front month changes contract, so single daily spreads (the 7 April reading of +$43.61) are partly a roll artifact. Monthly averages are what I use. Part of any spot-future gap is just the price of time between a cargo loading in weeks and a contract two months out. I couldn't split the gap into time and physical premium: that needs the second-month Brent contract, which Seeking Alpha doesn't carry, and ICE history is paid.
- The standardized measure uses SEC 12-month average prices and proved reserves only, so it's a floor-style check.

- The implied cost of equity history uses trailing cash adjusted to oil, which isn't the full curve model. It's noisy and goes negative when capex ran above cash (2016). Treat the comparison with today's 6.26% as a range check, not a precise rank.
- The hedge comparison uses WTI options and counts all oil-equivalent production, gas included, so it overstates the barrels that track Brent.
- I couldn't find a market price I trust for the war ending, so the downside has no probability on it.

- The past-shock episodes come from a rule I set before looking at outcomes, but there are only eight, and two of them (2000, 2007) faded into bear markets. Price history in my data starts in late 1996, so 1990 isn't in it.
- The Atlantic history uses TotalEnergies only; Shell's US ticker history starts in 2022 and BP's share counts aren't in the XBRL feed.
- Peer betas are on US listings against SPY; Shell has 57 months.

- The earnings and cash flow fits have 15 quarters behind them. Fitted on 2023-25 only, the earnings fit under-predicts 2026 by 2% to 15%.
- The 2027 and 2028 cracks ($44.75 and $35.25) come from my Valero work on CME settlements. I assume $32 for 2029 and $30 for 2030.
- The capex rule ($18 billion at $70 Brent or below, $21 billion at $90 or above) is mine, built on Chevron's $18 to $21 billion range. The December budget is the biggest single input and I'll rerun the day it lands.
- Production growth of 2.5% a year is applied to the non-crack part of the cash fit, which also holds corporate costs. That's a simplification.
- The sum of the parts is a split of the cash fit, not segment accounts. The crack term goes to downstream.
- The scenario probabilities are my judgment. Moving 10 points from bear to bull turns SELL into HOLD.
- The "plan" scenario takes Chevron's 10% growth at $70 literally on my free cash definition. Chevron's own adjusted free cash flow also counts asset sales and TCO loan repayments.
- The backtest is annual, has 34 company-years, uses the year's average Brent in place of a futures curve and a fixed equity premium. Its result is that the signal doesn't time returns.
- The options odds are risk-neutral, read from WTI and moved onto Brent with one futures spread, and the expiry dates and discount rates are approximate. CME's long-dated Brent options settle on too few strikes to use directly.
- The quarterly backtest's forward proxy (EIA's 4th-month WTI future) stops in April 2024 and is only four months out. The year-shuffle test gives 12.1%, so the result is suggestive, not significant.
- The barrels model uses Q1-Q3 only (12 quarters) and reported upstream earnings, which include special items.
- The peer table uses one simple method for all six. IFRS operating cash for Shell, TotalEnergies and BP includes working capital. Shell's 2022 price average starts on 31 January 2022, when the SHEL ticker began.
- Exxon moved to a new SEC registrant (ExxonMobil Holdings Corp, CIK 2115436) in 2026.
- Beta comes from month-end closes that aren't dividend-adjusted.
- Venezuela is rough and it's not in the value. The stake, the discount, the cost and the government take are all my assumptions.
- The TCO cash I put at risk after 2033 ($1.5 to $2.0 billion a year) is my range, not a Chevron number.

## New checks (28 November 2026)

- scripts/out_of_sample_dated_weights.py: fits each weight on one squeeze and forecasts the other blind (last quarter's discount plus weight times the change in the gap). Fit on 2021-22, ConocoPhillips' three crude lines forecast 2025-26 with RMS error $2.99 against $4.86 for "moves with the future". The other lines did no better than that rule ($4.51 vs $4.39). The reverse direction is a wash, and I say so.
- scripts/out_of_sample_widened.py: the same test with the calm quarters of 2023-24 added for every company, plus Eni, and a Diebold-Mariano test. ConocoPhillips still has the lowest errors (better than the futures rule on 8 of 11 dates) but the edge isn't significant: p = 0.23 against the futures rule, 0.48 against assuming spot. Only one quarter (2026 Q2) moved the gap by $2 or more, so the big-move comparison is really one observation. I treat ConocoPhillips as the best candidate, not a finding.
- scripts/guyana_step.py: Hess's own 10-Qs give Guyana's crude price. It moved with spot (weight 0.94, +/-0.38). Guyana is about a quarter of Chevron's international oil, which adds about 0.24 to Chevron's weight (too small to see) and about $2.36 a barrel to its level, roughly a third of the $7.30 narrowing.
- scripts/alaska_anomaly.py: against the State of Alaska's own ANS West Coast price, ConocoPhillips' Alaska crude sold $6.49 above ANS in Q3 2026, not $8.68. BP's ANS marker ran $2 to $4 below the state's price in 2026. ANS itself carries a large part of the physical premium (monthly weight 0.71, +/-0.11).
- scripts/tco_loan_cash.py: the Tengizchevroil loan ($4.5bn through 2024, $3.5bn at end-2025). Chevron guides and discloses the repayments ($1bn in Q3 2025, Q1 2026 and Q3 2026) and counts them in its own adjusted free cash flow. What it hasn't guided is the roughly $1.5bn left after 2026. The script measures the step-down: $2bn in 2026, at most $1.5bn in 2027, nothing after.
- scripts/lock_q4_2026_preregistration.py and scripts/score_q4_2026.py: my Q4 2026 calls, written out in full in the section below and in preregistration/q4_2026.json. The scorer checks the file against its SHA-256 (1c7e464c2b1fe41c27c7da545a1be777042d31ab6830216013f3cb15b5bf76e6) before it scores anything, so any later edit would show.

- scripts/regional_decomposition.py: Chevron's own regional crude prices (10-K Table IV) against EIA Brent spot, 2022-2025, with a shift-share split. 2023-24 to 2025: +$3.09 = prices within regions +$3.80, mix -$0.63 (Tengiz's bigger share pulls it down). Also Chevron's quarterly international crude against Dated and against the front month, 2023-2026: against the future the 2026 gain is +$7.61, against Dated +$3.74, and Q3 2026 is back at -$8.04.
- scripts/time_vs_physical.py: how much of CME's forward Dated-minus-futures gap is just the calendar, using the calendar-swap month spread. 37% to 56% for December 2026, 45% to 91% for January to April 2027. There's no free history of the Brent second month, so the past can't be split this way.
- scripts/estimates_and_scenarios.py: 2026E-2028E EPS, cash flow per share and FCF at the strip against consensus EPS, buyback coverage with and without the Tengiz loan cash, three scenarios at the 25th, 50th and 75th percentiles of the options-implied December 2028 Brent, and a peer table (trailing FCF yields, Dated weights).

- scripts/tengiz_control.py: takes Tengizchevroil out of Chevron's quarterly international liquids. TCO volumes are backed out of TCO's quarterly sales (10-Q notes), priced at Dated less TCO's 2025 discount (-$12.26; also -$10 and -$15). Without TCO, Chevron's oil sold +$0.61 against Dated in Q1 2026 and -$8.91 in Q3, against a 2024Q1-2025Q2 average of -$7.34. Same direction at -$10 and -$15. Q3 also includes a month of Venezuela, which I can't separate.
- scripts/valuation_transparency.py: both legs of the target at the strip (DCF with its terminal share, and 2028 free cash at 5.9%), and the check that 5.9% is Chevron's 2025 free cash over its 2025 average market value.
- The capex rule now falls below $70 Brent to $14bn at $50 (Chevron spent $13.4-14.1bn in 2017-2019). This moved the 12-month target from $202.27 to $209.63 and the bear case from about $95 to about $120.
- Peer table now uses one definition: cash from operations before working capital, less capex, 9M 2026 annualised.

- scripts/q4_bridge.py: my Q4 EPS ($5.28) to consensus ($5.65) in dollars. Realisations back at Q2's discount to Dated: +$0.14. Repeating the Q2-Q3 beat of my fit: +$0.13. Both: $5.54. Timing effects (-$1.50 to +$0.79 a share a quarter in 2026) are the rest, so the realisation call is the cleaner one to score.
- scripts/observed_checks.py: Kazakhstan's ministry figures for Tengiz output confirm the backed-out TCO volumes (H1 2026 342 vs 340 kbd; Q3 409 vs 402). Bank of Guyana NRF receipts put Q1 2026 Guyana cargoes at about $66.67 against Dated's $66.68 for the matching window (cargo sizes approximate).
- scripts/asset_nav.py: Chevron's own proved-reserve cash flows by region (10-K Table VI) moved to the strip and 7%: proved-only value about $61 a share; the cash model's $191 adds about $130 for reserve replacement.
- scripts/risk_matrix.py: dollars per share for the Tengiz concession, Tengiz and CPC outages, Venezuela and the capex budget.
- scripts/build_bottom_up_excel.py: the client workbook (results/CVX_bottom_up_model.xlsx), every output a formula; its single-path target matches valuation_transparency.py ($200.77).
- The model now has an operating-cost response below $70 Brent ($0.075bn pre-tax per $1, from Chevron's 2014-16 and 2019-20 costs). Target $209.63 -> $212.04; bear about $125.
- tengiz_control.py now also runs on a crude-only basis, matching the rest of the piece.

- scripts/pricing_lag_test.py: fits Chevron's and Exxon's quarterly realisations against Dated shifted -1 to +2 months. Same-month fits best for both (Chevron RMS $1.74 vs $2.91 at a half month). Then a blind 2026 prediction from a 2023-25 fit: Chevron Q1 +4.68, Q2 +2.20, Q3 -2.35; Exxon -1.50, +2.39, -0.42. Q2 was market-wide; Q1 and Q3 were Chevron-only.
- scripts/tengiz_price_and_guyana.py: KazMunayGas's KEBCO (CPC export blend) vs Dated, Q1 and H1 2026 vs 2025: moved less than $1, which supports a constant Tengiz discount for H1. Guyana oil-fund receipts per cargo for Q1 and Q2 2026 against Dated, same quarter and a month earlier.
- scripts/venezuela_and_pz_sizing.py: bounds, not estimates, because Chevron doesn't publish its net Venezuelan barrels or the Partitioned Zone curtailment. One month of Venezuela at 30% to 49% of 280,000 to 300,000 b/d gross, with Merey $20.41 under Dated in September, is -0.13 to -0.69 on Chevron's Q3 crude average, 10% to 35% of the -2.35 Chevron-specific shortfall. A fully curtailed PZ (65 kbd in 2025) at $10 to $15 under Dated lifts the first-half ex-Tengiz average by +0.92 to +1.54, against $3 to $5 to explain.

## Corrections

- 28 November 2026: I described "concession and compensation disputes" with Kazakhstan. Chevron's calls show negotiations, not a dispute; the "compensation" item was OPEC+ compensation cuts.
- 28 November 2026: operating costs now fall below $70 Brent the way Chevron's did in 2014-16 and 2019-20, and the rating is HOLD. Target $209.63 -> $212.04, fair value $190.78. The lines above that still quote $202.27 or a SELL/Neutral call are the history of how I got here.
- 28 November 2026: the Tengiz extension quote in the article was "well into the negotiations"; I couldn't trace it to a filing or transcript, so the article now quotes Wirth from September 2025 (Orda.kz) instead.
- 28 November 2026: the capex rule was flat at $18bn below $70 Brent, which made low-oil cases too harsh (bear target about $95). It now falls to $14bn at $50, based on Chevron's 2017-2019 spending. Target $202.27 -> $209.63.
- 28 November 2026: the peer FCF yields mixed definitions (Shell's cash capex with an acquisition, TotalEnergies' organic investments). All five now use cash from operations before working capital less capex.
- 28 November 2026: the "Chevron bought Guyana's barrels" framing overstated it. On Chevron's own regional prices, the 2025 mix effect was negative (Tengiz), and against Dated Brent rather than the front month the 2026 gain is about half as large and had faded by Q3.
- 28 November 2026: I said the Tengiz loan repayments were something a cash-from-operations-less-capex view misses and implied nobody tracks them. Chevron guides them on its calls and includes them in its own adjusted free cash flow. The point that stands is narrower: the balance left after 2026 (about $1.5bn) has no guided timing.
- 28 November 2026: "ConocoPhillips is the clear spot-linked seller" is downgraded. On the widened out-of-sample test the edge isn't statistically significant.
- 28 November 2026: the "$8.68 above ANS" figure for ConocoPhillips Alaska in Q3 2026 used BP's ANS marker. Against the State of Alaska's ANS West Coast price it is $6.49. Still the largest gap in twelve quarters, still not fully explained.
- 28 November 2026: the rating rule. My published band says SELL below a +2% expected return; the base case is -2.0%. I'm overriding to HOLD because the resampled target range ($186 to $221) is wider than the gap, and I say so in the article. The Street bridge now runs on the bottom-up engine, not the old regression.
- 28 November 2026: the "captured %" measure is replaced by a regression weight with intervals, because the old measure divided by a small change in the gap and swung from -146% to 210%. On the regression, Chevron is not demonstrably spot-linked: its 2026 improvement is mostly the Hess step. The spot series is now labelled EIA Brent spot, not Dated. The market test is reported monthly and as low-powered.
- 28 November 2026: an earlier draft said the physical premium was "already gone" because November's average closed. CME's swaps still price Dated over the front month into 2027 (December +$6.65), so the note now says the November average closed and the forward market still prices a premium. Chevron's above-100% capture is now attributed to the Hess mix shift; Exxon and TotalEnergies are labelled unexplained rather than futures-linked.
- 28 November 2026: the Chevron rating changed from SELL to Neutral, negative skew. The resampling showed the model can't separate a modest negative return from flat, so a SELL overstated the conviction. The valuation engine moved from the quarterly cash regression to a bottom-up regional build, which lands within $4 of the regression.
- 28 November 2026: Seeking Alpha's 2026 daily futures history includes weekend rows, which I had averaged into the monthly figures. The monthly files now use weekdays only. The spot base doesn't use them, so fair value and the target don't change. The futures fit moves to $200.39 and $215.78, and the October spot-future gap to +$15.83.
- 27 November 2026: for one version I moved both fits to the ICE front-month future, on the argument that Chevron's realisations sat closer to the future than to spot in 2026. That compared levels and ignored Chevron's normal discount. Measured against its own 2023-2025 discount, Chevron's realisation moved with spot (spot_or_futures_fit.py), and spot also fits the cash better. The base is back on spot: fair value $185.86, target $200.79, SELL. The futures version (fair value $199.80, target $214.43, HOLD) is kept as a sensitivity.
