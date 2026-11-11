# Behaviour and FOMO in the economy model

> **Status (11 November 2026).** These behaviour modules run inside the economy model of the design before route coins (parameters in `calc/protocol-before-route-coins.toml`), so V14 and V15 describe that design. The current design is in `protocol/spec/`; its evidence is the Quint spec in unbrowse-core (`unbrowse-settlement/spec/coins/`). The studies and the calibrated behaviour values are about people, not the design, and stay usable as inputs to a model of route coins.

The rational model (`psych.mode = off`, the default for V1 to V13) assumes stakers compare yield with a fixed hurdle, sellers sell a fixed share, and contributors value withheld UNB at its market price. Real holders don't behave that way. Turning `psych.mode` on adds nine behaviour modules to `economy.simulate`, each calibrated from published studies (researched 4 November 2026). Each can be cut by name (`economy.PSYCH_LINKS`). V14 and V15 always run with them on, over 10 seeds of market noise, and report the median with the 10th to 90th percentile. Any question takes `--set psych.mode=on`.

## The modules

| Module | What it does | Value (range) | Evidence |
|---|---|---|---|
| R7 FOMO | outside buyers chase the past `psych.window_days` (7) of returns, buying `fomo_buy × tanh(r) ×` pool USDC a day, then sell over `fomo_hold_days` | 0.06 (0.01–0.15), hold 30 days | §1 |
| B8 panic | in a fall, recent FOMO buyers sell faster and a few long holders capitulate | 0.02 (0–0.06); capitulation 1% a month | §2 |
| R8 speculative staking | stakers add `spec_weight × tanh(r)` a year of expected price change to the USDC yield, so stake chases the trend | 0.3 (0–1) | §3, no direct study |
| B9 disposition effect | stake in profit leaves `ratio` times as fast as stake at a loss | 1.2 (1.0–1.5) | §4 |
| B10 loss aversion on withheld UNB | contributors weigh a withheld half below its cost `λ` times, and knock `withheld_discount` off locked UNB; this lowers their felt pay and the map's growth | λ 2.0 (1.8–2.25), discount 35% (20–60%) | §5 |
| R9 defaults | nodes stake `node_budget_usd` on the routes they use: 35% opt in when auto-staking is off (now), 85% keep it on when it is the default | opt-in 0.35 (0.2–0.6), default 0.85 (0.75–0.95) | §6 |
| B11 fear after a slash | a visible backer forfeit raises the hurdle by half and sends 3% of active verifier stake out; the fear halves in 180 days | jump 0.5 (0–2), exit 3% (1–30%), half-life 180 days (60–365) | §7 |
| R10 attention | a rising price brings node joins and map growth | 0.5 (0.1–1.0) per 1.0 of 30-day log return | §8 |
| Noise | the token moves with a small-cap market | 7% a day (4.5–12%) | §9 |

One model change goes with them. Discretionary traders (top-ups, FOMO buyers, auto-stakers and sellers) put at most `economy.max_trade_share` (2%) of the pool's reserve through in a day, about 4% price impact. Without that limit, speculative staking bought into a pool worth a twenty-sixth of the stake and ran away (V14). Withholding and the burn are contract swaps, so the limit doesn't apply to them.

## Evidence

1. **FOMO.**
   - Retail buying answers the past week's return: +0.003 log shares a day per standard deviation. The past month's return has a coefficient of 0.000 (Kogan, Makarov, Niessner and Schoar, JFE 2024, 200k eToro traders, [paper](https://conference.nber.org/conf_papers/f178838/f178838.pdf)).
   - Bitcoin's weekly return predicts the next week's with a coefficient of 0.19 (Liu and Tsyvinski, [NBER w24877](https://www.nber.org/system/files/working_papers/w24877/w24877.pdf)).
   - New users rise 0.91–1.1% per 1% rise in bitcoin, building over 7 months. About three quarters downloaded above $20k, and 73–81% lost money ([BIS WP 1049](https://www.bis.org/publications/working-paper-1049-crypto-trading-and-bitcoin-prices-evidence-new-database-retail-adoption.pdf)).
2. **Panic.**
   - Retail barely sells after falls (a 0.001 coefficient on down days) and buys the same-day dip (Kogan et al.).
   - In Terra and FTX, whales sold while small holders bought ([BIS Bulletin 69](https://www.bis.org/publications/bulletin-69-crypto-shocks-and-retail-losses.pdf)).
   - Two addresses pulled 375M UST on 7 May 2022 ([NBER w31160](https://www.nber.org/papers/w31160)).
3. **Speculative staking.**
   - No study quantifies it.
   - ETH's entry queue swelled after the July 2025 rally ([The Block](https://www.theblock.co/post/363937/ethereum-validator-queues)), but its record came below the price peak ([Everstake](https://everstake.one/resources/blog/ethereum-validator-entry-queue-hits-record-high)).
   - It is the weakest input on this page, so V14 cuts it to show its weight.
4. **Disposition.**
   - Bitcoin gains realized over losses realized: 1.09 over 2013–21, 1.21 in 2017, 1.02 in 2018 ([Schatzmann and Haslhofer 2023](https://arxiv.org/abs/2010.12415)).
   - Stocks: 1.51 (Odean, JF 1998).
5. **Loss aversion and locks.**
   - λ = 1.955 from a meta-analysis of 607 estimates (Brown, Imai, Vieider and Camerer, JEL 2024); 2.25 (Tversky and Kahneman 1992).
   - Restricted stock trades about 34% below market (Silber 1991).
   - Locked tokens trade 60–70% below market ([The Block 2025](https://www.theblock.co/post/396371/crypto-tokens-discounts-secondary-markets)).
6. **Defaults.**
   - 401(k) participation: 86% under auto-enrolment against 37% opt-in ([Madrian and Shea 2001](https://www.nber.org/papers/w7682)).
   - No crypto opt-in rate was found.
7. **Fear.**
   - Exploited DeFi protocols are 27.6 points of TVL below controls by day 7 and 42.7 by day 90. Only 21.3% recover to 80% by day 180.
   - Low-severity cases lost 3.1% of TVL against 0.6% stolen (Zouari, Alon and Shtudiner, Finance Research Letters 2026, [paper](https://www.sciencedirect.com/science/article/pii/S1544612326014054), read from a secondary write-up).
8. **Attention.**
   - Retail new users: elasticity 0.9–1.1 (BIS WP 1049).
   - Developers grew 5% in 2022 despite a 70% price fall (Electric Capital).
   - Contributors are set between the two.
9. **Volatility.**
   - Median daily log-return SD of 18 tokens with $5–50M market caps, Nov 2025 to Nov 2026: 7.1% (IQR 5.7–11.5%). BTC: 2.3%. Correlation with BTC: 0.21. Computed from the CoinGecko API, so the sample has survivorship bias.

## What behaviour changes (V14, V15)

- **The token moves; paid use mostly doesn't.** With every module on, the median price at month 36 is about 0.3× the start, against 0.61× rational, with a wide spread across seeds. Paid use moves about 14%. Use is paid in USDC, so behaviour reaches it only through contributors' felt pay and attention.
- **Speculative staking is the strongest behavioural loop.** Stake chases the trend, which deepens both the rises and the falls. Cutting it raises the median month-24 price by about 60%.
- **FOMO adds to booms, not busts.** With a 5× step in paid use, the median peak is higher with behaviour than without. Retail chases the past week and barely sells after falls, so the busts come from unlocks, cooled stake and large holders.
- **Loss aversion on withheld UNB is the behaviour that costs paid use.** Contributors feel a withheld half below its cost twice over and discount locked UNB by a third. Cutting that module raises paid use at month 36 by about 15%. This is the price of withholding the rational model doesn't see.
- **Defaults change who verifies, not how much is staked.** Turning auto-staking on by default gives about 2.4× as many verifying nodes (85% keep a default against 35% who opt in). At $20 a node they add little UNB next to what the yield draws in.

## Limits

- The behavioural agents are aggregates, not individual wallets.
- Speculative staking, the opt-in rate, the fear jump and attention have no direct crypto study behind them. V14 cuts each to show its weight, and the UNDECIDED pass sweeps their ranges.
- Large-holder runs are modelled only as capitulation and unlock selling, not as a strategic agent.
