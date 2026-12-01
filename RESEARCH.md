# Research notes

Every question we have tested about the RS strategy, answered with the data behind it. This is the same text as the **Research** tab of the app, and it can be downloaded there as a PDF. The rules the app follows today are in the **Rules** tab (RULES.md); this document explains *why* they are what they are, and what was tried and rejected.

**How to read the numbers**

- **Yearly return** is the compound annual growth rate (CAGR). Unless a table says otherwise it is the **median of ten backtests**, one starting in each January from 2016 to 2025, all ending in October 2026. "Worst" is the weakest of those ten.
- **Fall** is the drop from a previous peak to a later low (drawdown). "Typical fall" is the median of the ten backtests' biggest falls; **worst fall** is the deepest of them.
- **2012–15 starts** repeat the test from each January 2012–2015: an earlier period, used as a check.
- **Monthly starts 2022–25** start a backtest in every month from January 2022 to October 2025 (46 runs), because the index lists are closest to reality in recent years.
- **Random samples**: the test is repeated on 20 random samples, each with 80% of the stock list. A result that holds in most samples does not depend on a handful of lucky stocks.
- Costs are charged on every buy and every sell. Buys and sells happen at the first open of the month after the signal.
- The settings changed as the research went on. Each answer says what it was tested on. Today's defaults: Nifty Total Market, lenders out, buy and sell RS 95%, closing range at least 75%, monthly return at least 5%, close above the 12-month EMA, 10 slots, market breadth rule (D1) at 50%, **12-month-return ranking**, 1% cost per buy and per sell, 6% a year on cash.

**Caveats that apply to everything here**

- **Survivorship.** The stock lists are today's index members. Stocks that collapsed or were delisted are missing, and stocks that joined the index because they rose are included from the start. This flatters every result, more so the further back a test starts.
- **Chosen after looking.** More than 200 variants were tested. The best of them is partly luck, so real results should be expected to be lower than the best numbers here.
- **No taxes** unless stated (see Q14).
- Past results do not promise future ones.

---

## Summary: what we decided and why

| Decision | Why (details in the question shown) |
|---|---|
| Market breadth rule D1 on, at 50% | Cut the worst fall from -47% to -24% on the closing-range setup and from -52% to -41% on today's setup; worked in every start year on Nifty Total Market (Q1, Q3, Q9) |
| Buy at RS 95%, sell below RS 95% | With the breadth rule, the best mix of return and fall among about 76 pairs (Q10) |
| Default cost 1% per buy and per sell | Statutory charges are about 0.12% a side; the rest covers spread, slippage and impact in small caps (Q12) |
| Ranking by 12-month return | Closing range does not predict later returns; 12-month return does, in every period and in 95% of random samples (Q15, Q16) |
| Closing range minimum stays 75% | Raising it costs return; lowering it helps slightly but not reliably (Q18) |
| Other financial companies included, lenders out | Makes almost no difference to results; Ali's own preference is to avoid lenders (Q19) |
| Default start month January 2022 | Today's index lists are closest to reality in recent years (survivorship) |
| Not adopted | Stop losses, position caps, Nifty-trend filters, skipping stretched or jumpy stocks, looser sell levels, Ali's crash/floor rule, Setup A + second chance (Q1, Q5, Q20, Q23, Q26) |
| Worth considering, not built | Minimum holding period of 5–6 months; splitting money between two rankings (Q22, Q24) |
| Trade only on an orders list without a missing-price warning | On 1 Dec 2026 missing Yahoo prices changed two of December's ten stocks for a few hours; the app now repairs and warns (Q28) |

---

## 1. Drawdown and the market breadth rule

### Q1. What actually reduces the drawdown of the RS strategy?

**Short answer: only a market breadth rule cut the fall a lot without costing return.** Stops, caps, more stocks and index-trend filters either did little or cost too much return.

*Tested 27 Nov 2026 on the setup of that time: sell below RS 90%, closing-range ranking, 712 Total Market stocks (banks out), 1% cost.*

**Breadth** = the share of the stocks in the list whose month-end close is at or above their own 12-month EMA.

| Change | Yearly return | Worst start | Typical fall | Worst fall |
|---|---|---|---|---|
| RS rule as it was | 36.1% | 16.6% | -27.0% | -36.8% |
| **Breadth below 50%: sell everything, buy nothing** | **36.4%** | 17.2% | **-16.5%** | **-27.5%** |
| Breadth rule + cap each holding at 15% | 36.7% | 15.1% | -16.3% | -27.4% |
| Stop loss 20% below the buy price | 33.7% | 1.8% | -23.4% | -28.8% |
| Cap each holding at 15% | 39.9% | 21.6% | -27.5% | -36.4% |
| Nifty below its 12-month EMA: no new buys | 32.5% | 9.4% | -24.8% | -36.4% |
| Nifty below its 12-month EMA: sell everything | 26.2% | -3.5% | -22.2% | -27.1% |
| 15 / 20 slots | 30.5% / 27.5% | | -29.3% / -27.2% | |
| Smaller positions in volatile stocks | 30.4% | | -25.5% | |
| Rules based on the portfolio's own value | 14–28% | negative | worse | worse |

- On 2011–15 starts the breadth rule also cut the worst fall from -35.6% to -23.0%, but the yearly return fell from 37.7% to 34.1%.
- The fall is cut at any breadth level from 42% to 65%; returns vary more and 48–52% looked best.

### Q2. Why not sell only when breadth falls below 30% or 40%?

**Short answer: a low level fires after the damage is done.** It sells near the bottom and buys back higher.

*Same setup as Q1, 38 buy/sell pairs.*

| Breadth level | Median return across pairs | Typical fall (range) | Worst fall (range) |
|---|---|---|---|
| No rule | 32.0% | -26.5% to -34.6% | -34.4% to -51.1% |
| 30% | 23.9% | -30.2% to -37.7% | **-54.5% to -63.5%** |
| 40% | 27.5% | -19.5% to -37.7% | -22.6% to -41.6% |
| 50% | 33.3% | -12.4% to -21.9% | -24.9% to -36.1% |

- Example, 2020: with the 30% level the portfolio stayed in through March 2020 (February breadth was 39%), sold at the April 2020 open after the crash (breadth 8%), sat out April–June and bought back in July at higher prices.
- 30% was worse than having no rule at all.

### Q3. Why does the rule also look at the direction of breadth (D1)?

**Short answer: it gets back in sooner after a crash.** D1 sells everything only when breadth is below 50% **and** lower than the month before. If breadth is below 50% but rising, the normal rules apply.

*Tested 28 Nov 2026, closing-range ranking, 1% cost.*

| Pair and rule | Yearly return | Worst start | Typical fall | Worst fall | 2012–15 starts |
|---|---|---|---|---|---|
| 95/95, level rule (below 50%) | 41.4% | 12.9% | -12.4% | -28.0% | 37.7% |
| **95/95, D1** | **44.0%** | **16.5%** | -12.5% | **-23.8%** | **46.7%** |
| 100/95, level rule | 38.5% | 14.0% | -12.6% | -25.0% | 38.0% |
| 100/95, D1 | 42.1% | 16.3% | -12.6% | -26.2% | 45.2% |

- 95/95 with D1 beat 95/95 with the level rule in all ten start years.
- 2020 example: both went to cash at the March 2020 open. The level rule came back at the August open; D1 came back at the May open because April breadth (21%) was above March (8%). From January to December 2020, the portfolio (started July 2019) grew from ₹11.6 lakh to ₹22.7 lakh with D1, against ₹10.3 lakh to ₹19.1 lakh with the level rule.
- Levels from 48% to 52% gave similar results; 45% was weaker.

### Q4. What happens when breadth swings around 50%?

**Short answer: the decision is made once a month, on the month-end close, and only switches when the rule's condition changes.** Example (Ali's): January 55%, February 48%, March 51%, April 46%.

- End of February: 48% is below 50% and lower than January → sell everything at the March open.
- End of March: 51% is 50% or more → normal rules, buy at the April open.
- End of April: 46% is below 50% and lower than March → sell at the May open.

That is real whipsaw, and it costs money. Over 2015–2026 D1 was in cash 17% of months but switched 29 times; the plain level rule was in cash 29% of months and switched 19 times. D1 still came out ahead after costs (Q3), but each switch adds trading cost and short-term tax.

### Q5. Ali's crash rule: buy back after a brutal fall, and hold while the low is not broken?

**Short answer: tested, not adopted. Plain D1 was as good or better.** The rule: after a brutal one-month fall in breadth (15 points or more) followed by a rise, buy back even below 50%; then treat the crash low as a floor and do not sell on breadth unless that floor breaks.

*Tested 28 Nov 2026, 95/95, closing-range ranking.*

| Rule | Yearly return | Worst start | Typical fall | Worst fall | 2012–15 starts |
|---|---|---|---|---|---|
| D1 | 44.0% | 16.5% | -12.5% | -23.8% | 46.7% |
| Full crash rule | 43.9% | 21.2% | -14.5% | -27.6% | 39.2% |
| Crash re-entry only, no floor | 44.8% | 21.2% | -12.5% | -23.8% | 40.6% |
| D1 + floor only | 42.5% | 16.5% | -14.5% | -27.6% | 44.3% |

- The floor hurt. After the November 2018 re-entry (floor 23%), breadth stayed between 26% and 48% for all of 2019 without breaking 23%, so the rule stayed invested through the 2019 small-cap slide; D1 stepped out four times.
- D1 already buys back after crashes, because a crash month is usually followed by a rising month.

### Q6. Should breadth below 20% count as a buy signal?

**Short answer: it makes no difference.** Breadth was below 20% in only four months since 2011 (Dec 2011, Feb 2016, Mar 2020, Feb 2025).

*Tested 29 Nov 2026 on today's defaults.*

| Rule | Yearly return | Typical fall | Worst fall | Monthly starts 2022–25 |
|---|---|---|---|---|
| D1 | 48.3% | -15.9% | -41.1% | 37.7% |
| D1, but breadth below 20% counts as a buy | 48.4% | -14.5% | -41.3% | 38.8% |
| No breadth rule | 44.1% | -36.3% | -51.5% | 29.1% |

### Q7. After a spell in cash, how does the strategy buy back in?

When the rule allows buying again, every slot is empty, so the top 10 qualifying stocks by the ranking are bought at the next open. Each gets an equal share: the portfolio's value at that open divided by 10. After that, each sale frees one slot, which goes to the best qualifying stock not already held. The list for next month is in the Backtest tab, in the orders panel below the results ("Start fresh" for a new portfolio; "Next in line" lists five more).

### Q8. Why can a month in cash still show a small gain or loss?

Months are measured from one month-end close to the next. When the rule says "go to cash", the shares are sold at the **first open** of the new month. The gap between last month's close and that open (plus cash interest, if any) lands in the cash month. That is why, for example, April 2026 showed a small return although the portfolio sat in cash.

### Q9. Does D1 work on other indices too?

**Short answer: clearly on Nifty Total Market; mixed elsewhere.**

*Tested 28 Nov 2026: buy/sell 95, closing-range ranking, 0.2% cost, all financial companies out, 46 monthly starts from January 2022 to October 2025. Medians.*

| Index | Without D1: return / fall | D1 on the index's own breadth | D1 on Total Market breadth |
|---|---|---|---|
| Nifty 50 | 7.1% / -26.7% | 6.2% / -27.0% | 9.3% / -20.5% |
| Nifty 100 | 6.3% / -28.8% | 5.5% / -27.3% | 9.2% / -21.9% |
| Nifty 200 (approx.) | 9.1% / -26.9% | 12.4% / -26.4% | 19.5% / -14.9% |
| Nifty LargeMidcap 250 | 7.8% / -27.6% | 13.4% / -24.2% | 19.7% / -14.7% |
| Nifty Midcap 150 | 24.0% / -16.9% | 22.2% / -12.1% | 24.4% / -11.6% |
| Nifty Smallcap 100 (approx.) | 32.0% / -17.6% | 23.5% / -15.6% | 28.2% / -12.1% |
| Nifty Smallcap 250 | 29.8% / -14.1% | 29.1% / -13.1% | 25.5% / -13.1% |
| Nifty Microcap 250 | 37.3% / -28.6% | 31.7% / -22.3% | 34.5% / -22.7% |
| Nifty 500 | 13.9% / -25.3% | 15.8% / -23.0% | 22.2% / -14.1% |
| **Nifty Total Market** | 33.8% / -20.0% | **41.9% / -10.4%** | (same) |

- On Total Market D1 was better in all 46 start months, on both return and fall; at 1% cost too (34.1% / -13.1% against 26.9% / -24.2%).
- On large-cap-only lists D1 does not help: the RS strategy itself earns little there.
- In small-cap lists it cut falls but cost return (it missed part of the 2026 small-cap rally).
- Using Total Market breadth for every index cut falls in 87–100% of starts for every index; this idea came after seeing the results, so treat it as a hypothesis.

---

## 2. Buy and sell levels

### Q10. At which RS levels should we buy and sell?

**Short answer: with the breadth rule, buy at 95% and sell below 95%.** Without the breadth rule, no buy/sell pair reduced the fall.

*Tested 28 Nov 2026: about 76 pairs (sell below 80–95%, buy at 80–100%), closing-range ranking, 1% cost, level breadth rule at 50%.*

| Buy / sell, with breadth rule | Yearly return | Worst start | Typical fall | Worst fall | Trades from 2016 |
|---|---|---|---|---|---|
| 90 / 90 | 36.4% | 17.2% | -16.5% | -27.5% | 214 |
| 95 / 95 | 41.4% | 12.9% | -12.4% | -28.0% | 299 |
| 100 / 95 | 38.5% | 14.0% | -12.6% | -25.0% | 290 |

- Without the breadth rule, every pair had a typical fall between -26.5% and -34.6%, and buying above the sell level made the worst fall deeper (-46% to -51%).
- Neighbouring pairs differ by up to 4 points, so the exact choice is partly luck.

### Q11. Does buying and selling at 95% trade too much?

**Short answer: it trades more, but returns hold up after costs.** From 2016, 95/95 made 299 trades against 214 for 90/90 (Q10), about 28 a year with 10 slots. Even at 1% per buy and per sell (about 2% a round trip) the strategy kept a yearly return of about 42% on the closing-range setup (Q12). Higher costs hurt quickly, though: each extra 0.5% per side costs about 4.5–5 points a year.

---

## 3. Costs, sensitivity and real life

### Q12. How sensitive are the results to trading costs?

*Tested 28 Nov 2026: buy/sell 95, D1, closing-range ranking, all financial companies out.*

| Cost per buy and per sell | Yearly return | Worst start | Worst fall | Monthly starts 2022–25 |
|---|---|---|---|---|
| 0% | 52.1% | | -17.7% | 43.8% |
| 0.2% | 50.0% | | -19.0% | 41.9% |
| 0.5% | 47.0% | | -20.8% | 38.9% |
| **1% (default)** | **42.0%** | **8.7%** | **-24.1%** | **34.1%** |
| 1.5% | 37.2% | | -27.4% | 29.5% |
| 2% | 32.6% | | -30.5% | 25.1% |
| 3% | 23.8% | -7.7% | -37.8% | 16.6% |

- Statutory charges are small: STT 0.1% on each delivery buy and sell, stamp duty 0.015% on buys, and very small exchange, SEBI and GST charges. That is about 0.12% a side with a zero-brokerage broker.
- The rest of the 1% is a buffer for the gap between the quoted price and the price you actually get (spread, slippage and impact), which is largest in small and micro caps.

### Q13. How sensitive are the results to the other settings?

*Same setup as Q12, 1% cost.*

| Change | Yearly return | Worst fall | Comment |
|---|---|---|---|
| Default | 42.0% | -24.1% | |
| D1 off | 33.0% | -47.3% | the breadth rule matters most |
| Buy/sell 90/90, 92/92, 97/97 | 38.6% / 37.0% / 35.6% | -19.7% / -22.9% / -26.2% | 95 sits on a small peak |
| Closing range minimum 65–85, or EMA rule off | no change | no change | they rarely decide anything |
| Monthly return minimum 0 / 3 / 7 / 10% | 43.4 / 41.2 / 43.6 / 43.1% | -19.2 / -23.8 / -35.0 / -39.9% | stricter makes falls deeper |
| 5 / 8 / 12 / 15 / 20 slots | 50.9 / 46.2 / 41.7 / 38.1 / 30.7% | -29.1 / -19.3 / -23.8 / -23.4 / -24.7% | fewer slots = more luck |
| Breadth level 45 / 48 / 52 / 55 / 60% | 37.1 / 40.5 / 42.6 / 44.1 / 42.7% | -25.9 / -25.9 / -29.1 / -29.1 / -29.1% | 48–60% all similar |
| Trade at the first day's close instead of the open | 40.0% | -21.9% | small effect |
| Trade at the second day's close (a day late) | 35.4% | -23.4% | do not wait |
| Buy back one month late after a cash spell | 37.4% | -36.5% | hesitation hurts most |
| Without the 5 / 10 most profitable stocks | 28.9% / 23.7% | -28.8% / -27.7% | profit is concentrated |

### Q14. How will real trading differ from the backtest?

**Short answer: expect lower returns.** In order of size:

1. **Picking the best settings after looking.** Neighbouring settings earn 3–7 points less than the chosen ones (Q13).
2. **Survivorship and a few big winners.** From January 2016, three stocks made 52% of all profit: Sigma Advanced Systems (₹87 lakh), E2E Networks (₹62 lakh) and Jai Balaji (₹52 lakh) out of ₹387 lakh. Removing the five biggest winners cuts the yearly return from 42% to 29%.
3. **Costs.** Each extra 0.5% per side costs 4.5–5 points a year (Q12).
4. **Taxes.** Most trades are held under 12 months and are taxed as short-term gains at 20% (long-term gains at 12.5% above ₹1.25 lakh a year; rates unchanged in Budget 2026). With tax paid each 31 March, the median yearly return falls from about 42% to about 35.5%; ₹10 lakh from January 2016 grows to about ₹250 lakh after tax instead of ₹411 lakh.
5. **Execution.** Buying at the open was fair on average: the first day's close was only 0.04% above the open. Chasing a stock up costs about 2% (the first day's high averaged 1.97% above the open). Trading a day late costs about 7 points a year (Q13).
6. **Behaviour.** One month in three loses money, the win rate is about 45%, and the longest time below a previous peak was 24 months. Buying back a month late after a cash spell made the worst fall -36.5% instead of -24.1%.
7. **The future.** Reshuffling the past monthly returns into 20,000 possible ten-year paths: the biggest fall was -18% in a typical path, worse than -27% in one path in ten and worse than -30% in one in twenty.
8. **Size.** A slot of ₹1 lakh is easy to trade; ₹30–40 lakh per stock in a small cap trading ₹1.5–3 crore a day would move the price.

A realistic hope, by judgement rather than calculation: 20–25% a year after tax, with a fall of 25–30% at some point.

---

## 4. Choosing the stocks: ranking and filters

### Q15. Is the closing range a good way to find the strongest stocks?

**Short answer: no.** Among stocks that already pass the buy rules, a higher closing range did not predict a better return afterwards.

*Tested 28 Nov 2026: 166 months, 2012–2025. A typical month has about 38 qualifying stocks for 1–3 free slots, so the ranking decides every buy.*

| Score | How well it predicted the next 3 months (rank correlation) | Top third minus bottom third, next 6 months |
|---|---|---|
| 12-month return | 0.056 | +11.1% |
| Most stretched above the 12-month EMA | 0.056 | +14.1% |
| 6-month return | 0.044 | +13.2% |
| **Closing range** | **-0.001 (none)** | +1.8% |
| Calmest (lowest volatility) | -0.053 | -15.7% |
| Least stretched above the EMA | -0.056 | -14.7% |

Held for a fixed 12 months, the top 10 by closing range gained 47% on average with 18% of them doubling, no better than random picks (40–45%, 17–18% doubling). The top 10 by 12-month return gained 58%, with 25% doubling.

### Q16. Which ranking should we use?

**Short answer: 12-month return.** It earns the most in every period and in 95% of random samples, but its worst fall is deeper.

*Tested 28 Nov 2026: buy/sell 95, D1, 1% cost, all financial companies out, buys on circuit-locked days removed (Q17).*

| Ranking | Yearly return | Worst fall | 2012–15 starts | Monthly starts 2022–25 |
|---|---|---|---|---|
| Closing range | 39.2% | -23.3% | 43.2% | 28.5% |
| **12-month return** | **48.5%** | **-39.0%** | **49.4%** | **36.4%** |
| 12-month return skipping the latest month | 44.7% | -35.3% | 47.6% | 36.9% |
| 6-month return | 43.3% | -34.3% | 47.7% | 25.1% |
| Random pick | 32.8% | -20.1% | 33.3% | 19.3% |

On 20 random samples: 12-month return 40.4% a year (worst fall -36.6%), closing range 34.9% (-27.7%), random 29.3% (-22.3%). 12-month return beat closing range on return in 95% of samples, but had a deeper worst fall in all of them. Return per unit of typical fall was about the same (about 2.7 for both).

### Q17. Can the backtest buy stocks that were locked at the upper circuit?

**Yes, and that flatters it.** 22 of 380 buys (January 2016 start, closing-range ranking) opened with a gap up and traded at one price all day: almost certainly locked at the upper circuit, so not buyable at the open. Closing-range ranking favours such stocks (22% of its buys had closed at the month's high, against 2% of all qualifying stocks). Treating those buys as impossible cut closing range from 42.0% to 39.2% a year (and from 34.1% to 28.5% on monthly starts); 12-month return was hardly affected. Sells on a lower-circuit-locked first day were rare (5 of 480 trades, 1%). The app's backtest does not yet skip locked buys.

### Q18. With 12-month ranking, should the closing range minimum be higher than 75%?

**Short answer: no. Raising it costs return; lowering it helps slightly.**

*Tested 28 Nov 2026 on today's defaults (lenders out, other financial companies in).*

| Closing range minimum | Yearly return | Worst fall | Qualifying stocks per month |
|---|---|---|---|
| 0% (no filter) | 53.2% | -35.8% | 76 |
| 60% | 51.2% | -31.4% | |
| **75% (default)** | **48.3%** | **-41.1%** | **45** |
| 80% | 41.6% | -39.8% | |
| 85% | 31.2% | -35.9% | |
| 90% | 29.8% | -32.2% | |
| 95% | 34.9% | -24.9% | 6 |

- On 20 random samples, 85% and 90% cost 12–14 points a year in every sample. 95% cut the worst fall a lot but only because few stocks qualify and money sits in cash, at a cost of about 13 points.
- No filter (0%) beat 75% in about 70–75% of samples by about 2.4 points: small and not certain.
- Why: closing range carries no information about later returns (Q15), so a stricter minimum just throws away strong 12-month performers that closed off their monthly high.

### Q19. Should financial companies other than lenders be included?

**Short answer: it hardly matters.** Including insurers, fund houses, brokers, exchanges and depositories (44 stocks) added only 14–19 of about 400 trades. At closing range 75%, the yearly return was 48.3% against 48.5% with them out, and the worst fall -41.1% against -39.0%. They are now included by default; lenders stay out.

### Q20. Should we avoid stocks that are far above their 12-month EMA?

**Short answer: no. The most stretched stocks did better afterwards.** Ranking by "least stretched first" earned only 13.5% a year. Skipping stocks more than 25% or 40% above the EMA cut the return to 11.5% and 15.8% (closing-range ranking). With 12-month ranking, skipping only extreme cases (more than 100% above the EMA) cut the worst fall on the full list from -39% to -35%, but did not reduce the fall on random samples.

---

## 5. The 12-month ranking's deeper falls

### Q21. Where does the 12-month ranking's worst fall come from?

**From the 2018 small-cap bear market**, for every start from 2016 to 2018 (peak January 2018, low February 2019). Starts from 2019 onward had a worst fall of -17.9%.

| Month | 12-month ranking | Closing-range ranking | What happened |
|---|---|---|---|
| May 2018 | -11.4% | -1.7% | Breadth sliding (89% → 82% → 70% → 52%) but above 50%; it kept buying stretched cyclicals (GPIL at 128% above its EMA) |
| Sep 2018 | -21.5% | -15.0% | D1 bought back in August at 39% breadth (rising from 34%), just before another fall |
| Jan 2019 | -6.4% | -1.6% | Bought back again in December at 30% breadth |

At the peak, HEG was 25% of the portfolio.

### Q22. Can the 12-month ranking's fall be reduced?

**Short answer: only a little, unless you give back return.**

*Tested 28 Nov 2026: 12-month ranking, all financial companies out, circuit-locked buys removed.*

| Change | Yearly return | Worst fall |
|---|---|---|
| None | 48.5% | -39.0% |
| Trailing stop 25% or 35% below the peak | same | same (the RS 95% sell rule always fires first) |
| Cap each holding at 15% / 20% | 46.9% / 48.1% | -37.5% / -38.2% |
| Breadth level 55% / 60% | 51.5% / 49.0% | -41.4% |
| Buy back only when breadth is 50% or more | 40.8% | -36.5% |
| Half the slots while breadth is below 50% | 47.0% | -39.4% |
| No new buys in months when breadth falls | 36.6% | -36.1% |
| 12 / 15 slots | 44.7% / 41.2% | -36.2% / -31.8% |
| **Split: half the money ranked by 12-month return, half by closing range** | **45.4%** | **-30.5%** |
| Closing range alone | 39.2% | -23.3% |

The split was the only change that held up on random samples: its worst fall was smaller than the plain 12-month ranking's in all 20 samples (by a median of 4.9 points), for about 3.4 points less return, and it beat closing range alone on return in 95% of samples. The two rankings hold mostly different stocks and lose in different months. Not built in the app.

### Q23. Does the 12-month ranking catch stocks that jumped in one or two candles, and then sell them before the next leg?

**Short answer: partly right about what happens, wrong about the damage.**

*Tested 29 Nov 2026 on today's defaults: 480 distinct buys from ten January starts.*

- It buys more stocks right after a huge month: 14% of its buys follow a +50% month (closing range: 9%). But its picks' rises are less bunched: the best two months made 62% of the year's gain, against 82% for closing range's picks.
- Those buys did **not** do worse:

| Month before buying | Trades | Average trade | Win rate | Sold within 2 months |
|---|---|---|---|---|
| +5–10% | 64 | +3.8% | 47% | 75% |
| +10–20% | 132 | +9.7% | 47% | 67% |
| +20–30% | 117 | +12.9% | 44% | 58% |
| +30–50% | 101 | +30.4% | 43% | 64% |
| +50% or more | 66 | +14.9% | 44% | 62% |

- Early selling is real for every kind of stock: half of all trades are sold within 2 months. Example: Borosil Renewables, bought July 2020 after a +280% month, fell 40% and was sold; it then rose 312% over the next year. The opposite also happens: Sigma Advanced Systems, bought December 2021 after a +77% month, made +125% in two months and was sold; it then fell 56%.
- Selling early still pays overall, because the money goes into the next leader. The strategy earns about 22% per six months; the stocks we sold rose only 6–14% over the next six months.
- Every attempt to avoid jumpy stocks or to sell later cost return: skipping stocks after a +50% month 42.9%, after a +30% month 37.7%; ranking by 12-month return without the best month 39.1%; selling below RS 90% 34.3%; below 85% 38.4% (default 48.3%).

### Q24. What if every stock is held for a minimum number of months before the sell rules apply?

**Short answer: 5–6 months gave a smaller worst fall for about the same return.** The breadth rule still sells everything when it fires.

*Tested 29 Nov 2026 on today's defaults.*

| Hold at least | Yearly return | Worst fall | Worst start | 2012–15 starts | Monthly starts 2022–25 | Trades from 2016 | Trades losing over 30% |
|---|---|---|---|---|---|---|---|
| No minimum (default) | 48.3% | -41.1% | 6.9% | 49.4% | 37.7% | 400 | 2.0% |
| 3 months | 44.5% | -34.3% | 1.4% | 46.8% | 34.4% | 311 | 2.6% |
| 4 months | 48.3% | -35.1% | 7.8% | 46.8% | 39.3% | 276 | 2.1% |
| 5 months | 47.3% | -32.3% | 14.3% | 48.5% | 40.7% | 252 | 3.5% |
| 6 months | 44.3% | -31.4% | 14.0% | 47.1% | 38.1% | 232 | 4.4% |

On 20 random samples:

| Hold at least | Yearly return | Worst fall | More return than default in | Smaller worst fall in | Better worst start in |
|---|---|---|---|---|---|
| No minimum | 43.2% | -37.3% | | | |
| 3 months | 40.6% | -31.6% | 25% (-4.0 pts) | 100% (+4.9 pts) | 10% |
| 4 months | 41.6% | -32.0% | 30% (-2.2 pts) | 90% (+5.2 pts) | 80% |
| 5 months | 44.2% | -31.4% | 50% (+0.1 pts) | 95% (+5.6 pts) | 90% |
| 6 months | 43.3% | -30.2% | 25% (-1.0 pts) | 100% (+7.7 pts) | 90% |

- Why it helps: slots stay filled, so there are fewer fresh buys of stretched stocks late in a rally (in 2018, May lost -4.5% instead of -11.3% with a 6-month hold).
- The price: you must sit through falling stocks. Counting each trade once across the ten start years, 5.5% of trades lost more than 30% with a 6-month hold (default 2.3%); for example Adani Energy Solutions (-43%) and Adani Total Gas (-39%) were held from August 2022 through the Hindenburg fall to February 2023. The breadth rule becomes the main exit (61% of sales against 35%).
- Not built in the app.

### Q25. How much do circuit-band stocks contribute?

**Short answer: far more than their share.** Only 4% of trades were bought after a month with three or more circuit-locked days, but those trades averaged +98.5%, against +11.3% for all others. Skipping such stocks cut the yearly return from 48.3% to 37.5% (and from 37.7% to 24.1% on monthly starts).

Example: Sigma Advanced Systems was in the 5% price band in December 2021 – January 2022 (every daily move capped at 5%; locked at the upper circuit on 8 days in December and 4 in January). The backtest's buy (1 December 2021, open ₹30.50) and sale (1 February 2022, open ₹69.90) both traded normally, so that trade was possible with a small amount. In size, such stocks are hard to trade, and a backtest cannot know how much you could really have bought.

---

## 6. Other entry ideas

### Q26. Setup A + second chance, or the RS rule?

**Short answer: the RS rule earns far more; Setup A falls far less.**

*Tested 29 Nov 2026 on today's defaults.*

| Entry rule | Yearly return | Typical fall | Worst fall | Monthly starts 2022–25 | Trades from 2016 | Win rate |
|---|---|---|---|---|---|---|
| RS rule (default) | 48.3% | -15.9% | -41.1% | 37.7% | 400 | 46% |
| Setup A + second chance | 25.0% | -7.2% | -14.5% | 13.6% | 280 | 49% |
| Setup A + second chance, closing-range ranking | 28.6% | -7.7% | -10.6% | 16.1% | 274 | 51% |

Setup A waits for a stock to come back near its 12-month high after a quiet spell, so it buys fewer and calmer stocks and keeps more cash. That halves the return.

### Q27. How good was Ali's TradingView script as a stock picker?

The script marks a candle when the close is above the 12-period EMA, the closing range is above 75% and the close is at least 5% above the previous close. On monthly candles these are the app's three quality filters, without the RS rule.

*Tested 29 Nov 2026: every monthly arrow 2012–2025 in the Total Market list (lenders out), bought at the next open and held a fixed 12 months.*

| Group | Average | Median | Ended up | Lost over 25% |
|---|---|---|---|---|
| All stocks | +35.6% | +15.1% | 64% | 13.7% |
| **Script arrow** | **+40.3%** | **+19.0%** | **67%** | **11.5%** |
| Arrow + the app's RS rule | +43.4% | +22.3% | 70% | 10.2% |
| No arrow | +34.6% | +14.4% | 63% | 14.1% |

- A real but small edge, and it comes and goes: arrow stocks beat the average stock over six months in only 8 of 14 years.
- It gives about 75 arrows a month (up to 247), with no way to choose among them and no exit.
- Use it on the monthly timeframe only; on a daily chart it means something else. On the running month the arrow can appear and disappear before the month ends.

---

## 7. Data problems

### Q28. Why did December's list change during 1 December 2026?

**Short answer: missing Yahoo prices, now fixed.** The list shown at 9 pm on 30 Nov and in the evening of 1 Dec was right. The list shown around noon on 1 Dec was wrong.

- The saved price file was built at 10:21 am on 1 Dec (the 8 am job started late). At that moment Yahoo had no 30 Nov price for 257 of 748 stocks, and the file held a half-day row for 1 Dec.
- A server restart loaded that file. The app only checked each stock's latest date (1 Dec), so it did not notice the missing 30 Nov. For those stocks November's close became the 27 Nov close.

| Stock | November close used at noon (27 Nov) | Correct (30 Nov, NSE) | Effect at noon |
|---|---|---|---|
| Honasa | 512.55 | 531.90 | Closing range fell to 63% (below 75%): left out |
| Craftsman | 12,005 | 12,150 | Ranked below the top 10 |
| Emcure | 2,308.60 | 2,323.10 | Moved into the top 10 |

- Rebuilding the list from that file with the app's own code gave exactly the noon list (8 stocks plus Emcure and Lumax Auto Tech). With the correct 30 Nov prices, the list has Honasa and Craftsman; Emcure and Lumax are 13th and 14th.
- The fix (1 Dec 2026): half-day rows are never stored; a stock missing a trading day in the middle is fetched again; the orders panel warns in red when month-end prices are missing. Replaying the 10:21 file through the fixed code gives the correct list, and when Yahoo still lacks the day, the warning names the 242 affected stocks.
- Lesson for live trading: act on the list only after the evening refresh on the first day, and only when the orders panel shows no price warning.

---

## 8. Not built yet

- Skipping buys on circuit-locked days in the app's backtest (Q17).
- A minimum holding period setting (Q24).
- Splitting the money between two rankings (Q22).
- Measuring breadth on Nifty Total Market for every index (Q9).

---

## Change log

**1 Dec 2026**
- Added Q28: why December's list changed during 1 December (missing Yahoo prices), and the fix.

**29 Nov 2026**
- First version: all research from 27–29 Nov 2026 in question-and-answer form, with three new tests: minimum holding periods of 3–6 months (Q24), the contribution of circuit-band stocks (Q25), and Setup A + second chance and "breadth below 20% is a buy" re-tested on today's defaults (Q6, Q26).
