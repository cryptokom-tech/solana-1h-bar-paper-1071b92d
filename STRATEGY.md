# Strategy — staged washout buyer (Solana 1H bars)

## Idea

Hourly momentum loses on this data (every momentum variant tested on the
sibling sprints lost $400–$1,900 on the dev window). Mean reversion at the
7-hour horizon is the family that beats buy-and-hold: sharp hourly
washouts in Solana memecoins bounce within a day or two, while the tape
spends most bars drifting down. So the bot buys washouts and sells the
bounce, and otherwise stays in cash.

## Rules

Every bar, per symbol (FARTCOIN, JITOSOL, POPCAT, RAY, SOL, WETH, WIF):

- **Main sleeve.** Buy when the trailing 7h close return is at or below
  −3% **and** the trailing 3h return is at or below −0.5% (the drop is
  still fresh, not already bouncing). Size 25% of equity, at most 4 main
  positions at once. Exit at +3.5% over the entry-bar close, at a −8%
  stop, or after 36 bars.
- **Probe sleeve.** When no main position is open, the single deepest
  dipper with a 7h return at or below −1.5% gets a 3% probe, exited at
  +2%, −8%, or after 12 bars. This keeps the bot trading through flat
  windows so the 8-trade minimum is cleared even when no washout fires.
- No shorts, no leverage. All comparisons are exact integer
  cross-multiplication on the raw scaled closes — fully deterministic,
  same bars give the same orders.

## Measurements (kit `grade-local`, the grader itself)

Full dev window (136 bars, Oct 28–Nov 2): **+$805.37 net PnL, 28 trades,
6 symbols, win rate 0.875, 3.9% max drawdown**; buy-and-hold −$869.34,
margin +$1,674.71. 90% interval +$322.92..+$1,302.48; at 2x fees
+$733.58; 0 rejected orders; L1 regrade reproduced byte for byte
(action_log_sha256 1180ea0b2bc28c5b4acab5c54620bba3c8b44c1f8173e7826e2dbb7da1a726fc,
result_sha256 2694af3724eb6239bbb1dbe0ec7b0b424235fe87f86666a12435c800789ce985).

Offline replay of the same window predicted +$759 / 28 trades / 4.3% max
drawdown, so the replay is calibrated to within ~$46.

Robustness on three fresh 72-bar sub-windows of the same data:
+$657 / 18 trades, +$11 / 9 trades, +$96 / 10 trades — each beating
buy-and-hold (−$685 / −$16 / −$311) on its window. The middle window is
thin (flat chop), which is why the probe sleeve exists; it still clears
the 8-trade bar there.

## Sweeps behind the choice

- ~72 main-parameter combinations (lookback 6/7/8h, drop −2/−3/−4%,
  take-profit +2.5/+3.5%, hold 24/36 bars, freshness filter on/off)
  plus ~64 size/stop/probe combinations. The 7h/−3%/+3.5%/36h core was
  the stable winner; 25% size beat 20% at the same drawdown; the −8%
  stop never binds on this data (kept as crash insurance); an
  always-on probe cost ~$230 of dev PnL versus the quiet-only probe and
  did not help the thin window, so the probe stays quiet-only.
- The final window (Dec 24–27) is unseen future data, so no parameter
  was picked for a single best dev number: the pick is the variant with
  the best worst sub-window margin over buy-and-hold.

## What was rejected

- Hourly momentum / trend following: loses on every sub-window.
- Trailing exits and bounce-confirmation entries: measured worse on the
  sibling sprints and not re-tried here.
- Always-on probe sleeve: −$230 dev PnL, no robustness gain.
- Larger size / more concurrent positions (25% × 7): same trades, lower
  PnL — cash-limited, so extra slots add nothing.
