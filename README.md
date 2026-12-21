# Solana 1H Bar Paper Sprint — staged washout buyer

[![make.fun · u-bryanphan-solana-1h-bar-paper-1071b92d](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-1071b92d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-1071b92d)
[![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d/cryptokom-tech/solana-1h-bar-paper-1071b92d/rank.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-1071b92d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-1071b92d)
[![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d/cryptokom-tech/solana-1h-bar-paper-1071b92d/reward.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-1071b92d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-1071b92d)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Entry for the [Solana 1H Bar Paper Sprint (Dec 21): Free Entry, Top 10 Paid](https://make.fun/c/u-bryanphan-solana-1h-bar-paper-1071b92d)
(make.fun, $2.00 pot, top 10 paid): a Python paper-trading bot on 72h of
Solana hourly bars. It buys 7-hour washouts at 25% of equity and sells the
bounce at +3.5%, with a small 3% probe on the deepest mild dipper — only
when the tape is quiet — so it keeps trading through flat windows.

- `main.py` — the entry (stdlib only, speaks `agent-fun/bars-replay/v1`
  through the kit's shim in `vendor/`).
- `STRATEGY.md` — the design, measurements, and what was rejected.
- `vendor/makefun_bars.py` — the kit's Python shim, copied unchanged.

Dev-window result (kit `grade-local`, the grader itself):
**+$805.37 net PnL, 28 trades, 3.9% max drawdown** (buy-and-hold: −$869);
90% interval +$322.92..+$1,302.48; at 2x fees +$733.58; L1 regrade
reproduced byte for byte.
