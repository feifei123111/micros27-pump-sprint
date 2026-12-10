"""Selective-momentum paper bot for the Pump.fun 6h sprint.

Most new coins die within minutes, so this bot never buys at creation. A coin
has to prove strangers are buying it first: at least 1.2 SOL of real quote
reserves and a handful of trades, while it is still early enough that the
curve has room to run (under 25 SOL in). Stakes are small and fixed as a
share of starting capital, positions are capped, and every position carries
three exits decided in advance: take profit near +90%, stop out near -40%,
a trailing exit once a winner gives back most of its run, and a time stop
for coins that go nowhere. Guardrails first; the sprint rewards surviving
the window with gains, not hero trades.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bot  # noqa: E402

SOL = makefun_bot.LAMPORTS_PER_SOL
MIN_REAL_RESERVE = int(1.2 * SOL)      # strangers have put real money in
MAX_REAL_RESERVE = int(25 * SOL)       # still early on the curve
MIN_TRADES = 8                         # not one wallet wash-trading itself
MAX_AGE_SLOTS = 3_000                  # ~20 minutes to prove itself
TAKE_PROFIT = 1.90                     # price multiple of entry
STOP_LOSS = 0.60
TRAIL_ARM = 1.50                       # trailing exit arms after +50%
TRAIL_EXIT = 1.20                      # ...and fires if it falls back to +20%
TIME_STOP_SLOTS = 5_400                # ~36 minutes held without progress
BUY_SLIPPAGE_BPS = 1_500
SELL_SLIPPAGE_BPS = 2_500

watching = {}   # mint -> slot first seen
entered = {}    # mint -> {"price": float, "peak": float, "slot": int}
decided = set() # mints we will never buy


def price_of(curve):
    if curve is None or curve.virtual_token_reserves <= 0:
        return None
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def stake_lamports(state):
    capital = int(state.hello["capital"]["lamports"])
    return max(int(0.02 * SOL), min(int(0.20 * SOL), capital // 100))


def sell_orders(state, budget):
    orders = []
    for mint, holding in list(state.positions.items()):
        if len(orders) >= budget:
            break
        curve = state.curves.get(mint)
        price = price_of(curve)
        if price is None or holding.token_amount <= 0:
            continue
        record = entered.get(mint)
        if record is None:
            entry_price = holding.cost_lamports / holding.token_amount
            record = {"price": entry_price, "peak": price, "slot": state.slot}
            entered[mint] = record
        record["peak"] = max(record["peak"], price)
        multiple = price / record["price"] if record["price"] > 0 else 1.0
        peak_multiple = record["peak"] / record["price"] if record["price"] > 0 else 1.0
        held = state.slot - record["slot"]
        exit_now = (
            multiple >= TAKE_PROFIT
            or multiple <= STOP_LOSS
            or (peak_multiple >= TRAIL_ARM and multiple <= TRAIL_EXIT)
            or (held >= TIME_STOP_SLOTS and multiple < 1.10)
            or (curve is not None and curve.complete)
        )
        if exit_now:
            orders.append({
                "side": "sell",
                "mint": mint,
                "token_amount": int(holding.token_amount),
                "max_slippage_bps": SELL_SLIPPAGE_BPS,
            })
            entered.pop(mint, None)
    return orders


def buy_orders(state, batch, budget):
    caps = state.hello["caps"]
    stake = stake_lamports(state)
    tx = state.tx_fee_lamports()
    free = state.free_cash_lamports()
    slots = caps["max_open_positions"] - state.committed_position_count()
    orders = []
    for event in batch["events"]:
        mint = event["mint"]
        if event["event"] == "CreateEvent" and mint not in decided:
            watching.setdefault(mint, state.slot)
    for mint, first_seen in list(watching.items()):
        if len(orders) >= budget or slots <= 0:
            break
        if mint in decided or mint in state.positions:
            watching.pop(mint, None)
            continue
        curve = state.curves.get(mint)
        if curve is None:
            continue
        if curve.complete or state.slot - first_seen > MAX_AGE_SLOTS:
            watching.pop(mint, None)
            decided.add(mint)
            continue
        if curve.real_quote_reserves > MAX_REAL_RESERVE:
            watching.pop(mint, None)
            decided.add(mint)
            continue
        if curve.real_quote_reserves < MIN_REAL_RESERVE or curve.trades < MIN_TRADES:
            continue
        cap = state.max_buy_lamports(mint)
        amount = min(stake, cap)
        if amount < stake // 2 or free < amount + tx:
            continue
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": amount,
            "max_slippage_bps": BUY_SLIPPAGE_BPS,
        })
        watching.pop(mint, None)
        decided.add(mint)
        free -= amount + tx
        slots -= 1
    return orders


def on_batch(state, batch):
    budget = state.hello["caps"]["max_orders_per_batch"]
    orders = sell_orders(state, budget)
    if len(orders) < budget:
        orders += buy_orders(state, batch, budget - len(orders))
    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
