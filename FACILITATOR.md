# Facilitator guide · Can we promise a faster price?

Before the session, install the environment and run both notebooks. Project at a readable zoom. Use the menus yourself or let pairs vote before each change. Keep technical details collapsed. Include discussion in each time box. If time runs short, use the initial charts and skip extra menu settings.

## Hour 1 · From a choice to a circuit

| Minutes | Lead the activity | Listen for |
| --- | --- | --- |
| 0–15 | Offer the right to buy for €100. At 3 min vote on €90 and €120. At 7 min try a €110 strike. At 10 min put four tickets on the board. Why €5? | Walk away at €90. Save €20 at €120, or €10 with the higher strike. One €20 payout across four tickets averages €5. Discount to €4.95. The buyer also paid a premium. |
| 15–30 | Switch to continuous prices. Spend 5 min on the recipe, 6 changing sample size and seed, 4 comparing to the formula. Why can a larger run miss? | €4.4852 is for different probabilities. Individual errors fluctuate. A hundred times more samples cuts typical error about tenfold. A formula wins here. |
| 30–45 | Spend 5 min changing phase, 5 turning €5 into 25% and 5 comparing powers. Can one shot reveal a price? | A shot gives a bit. At one round a quarter can become certainty. Several powers resolve ambiguity. A CPU fits the counts. Ideal query scaling excludes cost per call. |
| 45–60 | Trace zero rounds, then one. Count shots at minute 50. Try 2 and 4 address qubits at minute 54. Ask for a one-sentence explanation at minute 58. | 640 shots across five circuits. More shots address sampling variation. A better grid addresses price resolution. Neither fixes poor model assumptions. |

## Hour 2 · From a circuit to a credible claim

| Minutes | Lead the activity | Listen for |
| --- | --- | --- |
| 0–15 | Recap the flag in 3 min. Compare bucket counts for 6 min. Spend 6 min tallying repeated work. What can we reuse? | Reuse the circuit description while inputs stay fixed. State preparation repeats. Before optimization there are 2,560 forward preparations, 1,920 inverse preparations and 1,920 marks. |
| 15–35 | Explain translation for 4 min. Compare layouts for 6 min, levels 0 and 3 for 6 min, evidence for 4 min. Is a shorter circuit faster? | Different native gates and links change the bill. A layer has no fixed duration. Missing timing data means unknown. These are compilations against snapshots. |
| 35–50 | Spend 5 min on checks and factories, 4 on the rewrite and 6 on sliders. Which lever saves time at a space cost? | T-count falls from 44,800 to 17,920 across the full experiment. More factories can cut waiting at the cost of more patches. A target fault budget differs from a statistical confidence interval. |
| 50–60 | Audit the ledger for 2 min. Compare one cent and one tenth of a cent for 5 min. Close with the partner challenge for 3 min. | With defaults MC has the smaller budget at €0.01 and canonical QAE at €0.001. At rate 100, encoding 100 and correction 10000, no crossing appears in range. Both are projections. Ask for a matched error budget, best classical baseline and complete timings. |

**Close** by asking a participant to replace “100 times faster” with a claim supported by the evidence. A good answer names the operation being counted, the assumptions and the missing measurements. Never combine local simulation time, device snapshot duration and projected protected execution into one total.
