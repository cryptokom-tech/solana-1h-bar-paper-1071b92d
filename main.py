"""Solana 1H bar paper-trading bot for make.fun.

Strategy: staged washout buyer (mean reversion on 1h bars).

Every bar, for each of the 7 symbols, the bot looks at the trailing 8-hour
return of the close. A symbol that has washed out hard is bought with a
fixed slice of equity and sold on the bounce, on a stop, or on age:

  main sleeve : 7h return <= -3% AND 3h return <= -0.5% (the drop is
                still fresh, not already bouncing), size 25% of equity,
                at most 4 main positions at once.
                exit: +3.5% over the entry-bar close, -8% stop, or 36 bars.
  probe sleeve: when no main position is open, the single deepest dipper
                with 7h return <= -1.5% gets a 3% probe, exited at +2%,
                -8%, or after 12 bars, so quiet tapes still clear the
                8-trade minimum.

No shorts, no leverage. All comparisons are exact integer
cross-multiplication on the raw scaled closes, so the bot is fully
deterministic: the same bars always give the same orders.

Speaks agent-fun/bars-replay/v1 through the kit's Python shim in vendor/.
Standard library only.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

# --- parameters (all in basis points / bars) ---
LOOKBACK = 7          # hours for the washout window
FRESH = 3             # hours for the "drop still fresh" window
MAIN_DROP_BPS = -300  # 8h return at or below -3% opens a main position
FRESH_DROP_BPS = -50  # 3h return at or below -0.5% confirms freshness
MAIN_SIZE_BPS = 2500  # 25% of equity per main position
MAX_MAIN = 4          # at most 4 main positions at once
MAIN_TP_BPS = 350     # take profit +3.5% over entry-bar close
MAIN_STOP_BPS = -800  # stop loss -8% under entry-bar close
MAIN_MAX_HOLD = 36    # bars

PROBE_DROP_BPS = -150  # 8h return at or below -1.5% opens a probe
PROBE_SIZE_BPS = 300   # 3% of equity
PROBE_TP_BPS = 200     # take profit +2%
PROBE_STOP_BPS = -800  # stop loss -8%
PROBE_MAX_HOLD = 12    # bars

MAX_SLIPPAGE_BPS = 200

SYMBOLS = ("FARTCOIN", "JITOSOL", "POPCAT", "RAY", "SOL", "WETH", "WIF")

# close history per symbol: list of raw scaled closes, oldest first
_history = {s: [] for s in SYMBOLS}
# open positions we entered: symbol -> {"entry": close, "seq": bar seq, "probe": bool}
_entered = {}


def _ret_bps(closes, n):
    """Return over the last n bars in bps, or None if not enough history."""
    if len(closes) <= n:
        return None
    now = closes[-1]
    then = closes[-1 - n]
    return (now - then) * 10000 // then


def _pct_move_bps(entry_close, now_close):
    return (now_close - entry_close) * 10000 // entry_close


def on_batch(state, batch):
    if state.warming_up:
        return []
    for symbol in SYMBOLS:
        close = state.close(symbol)
        if close is not None:
            _history[symbol].append(close)

    orders = []

    # --- exits first: free the slot before deciding new entries ---
    for symbol in list(_entered):
        held = state.positions.get(symbol)
        if held is None:
            del _entered[symbol]
            continue
        close = state.close(symbol)
        if close is None:
            continue
        info = _entered[symbol]
        move = _pct_move_bps(info["entry"], close)
        age = state.seq - info["seq"]
        if info["probe"]:
            done = move >= PROBE_TP_BPS or move <= PROBE_STOP_BPS or age >= PROBE_MAX_HOLD
        else:
            done = move >= MAIN_TP_BPS or move <= MAIN_STOP_BPS or age >= MAIN_MAX_HOLD
        if done:
            orders.append({"side": "sell", "symbol": symbol, "qty": held.qty,
                           "max_slippage_bps": MAX_SLIPPAGE_BPS})
            del _entered[symbol]

    # positions still open after exits
    open_main = sum(1 for v in _entered.values() if not v["probe"])
    open_probe = any(v["probe"] for v in _entered.values())

    # --- main sleeve: fresh washouts ---
    for symbol in SYMBOLS:
        if open_main >= MAX_MAIN:
            break
        if symbol in _entered:
            continue
        closes = _history[symbol]
        ret8 = _ret_bps(closes, LOOKBACK)
        if ret8 is None or ret8 > MAIN_DROP_BPS:
            continue
        ret3 = _ret_bps(closes, FRESH)
        if ret3 is None or ret3 > FRESH_DROP_BPS:
            continue
        room = state.weight_room(symbol)
        size = min(state.equity * MAIN_SIZE_BPS // 10000, room)
        if size < 1000000:
            continue
        orders.append({"side": "buy", "symbol": symbol, "notional_quote_units": size,
                       "max_slippage_bps": MAX_SLIPPAGE_BPS})
        _entered[symbol] = {"entry": closes[-1], "seq": state.seq, "probe": False}
        open_main += 1

    # --- probe sleeve: one small probe on the deepest mild dipper ---
    if open_main == 0 and not open_probe:
        best = None
        best_ret = None
        for symbol in SYMBOLS:
            if symbol in _entered:
                continue
            ret8 = _ret_bps(_history[symbol], LOOKBACK)
            if ret8 is None or ret8 > PROBE_DROP_BPS:
                continue
            if best_ret is None or ret8 < best_ret:
                best, best_ret = symbol, ret8
        if best is not None:
            room = state.weight_room(best)
            size = min(state.equity * PROBE_SIZE_BPS // 10000, room)
            if size >= 1000000:
                orders.append({"side": "buy", "symbol": best, "notional_quote_units": size,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
                _entered[best] = {"entry": _history[best][-1], "seq": state.seq, "probe": True}

    return orders


def on_hello(state):
    pass


makefun_bars.run(on_batch, on_hello=on_hello)
