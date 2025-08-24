import asyncio
from dataclasses import dataclass
from typing import Optional
from symbol_finder import pick_strike
from config import State

SL_POINTS = 5.0
TARGET_POINTS = 15.0
TRAIL_TO_COST_TRIGGER = 7.0

@dataclass
class Position:
    side: str      # CALL or PUT
    qty: int
    entry: float
    sl: float
    target: float
    order_id: Optional[str] = None

class Strategy:
    def __init__(self, broker, index: str, stance: str, lots: int, lot_size: int):
        self.broker = broker
        self.index = index
        self.stance = stance
        self.lots = lots
        self.lot_size = lot_size
        self.state = State()
        self.state.running = True
        self.state.index = index
        self.state.stance = stance
        self.state.lots = lots
        self.pos: Optional[Position] = None

    async def on_tick(self, spot: float):
        self.state.last_spot = spot
        if self.state.day_open is None:
            self.state.day_open = spot
            return

        # Entry logic
        if self.pos is None:
            if spot > self.state.day_open:
                await self.enter_position("CALL", spot)
            elif spot < self.state.day_open:
                await self.enter_position("PUT", spot)
            return

        # Manage position
        ltp = await self.get_option_ltp(self.pos)
        if ltp is None:
            return

        # Target hit
        if ltp >= self.pos.target:
            await self.exit_position(reason="TARGET")
            return

        # SL hit
        if ltp <= self.pos.sl:
            await self.exit_position(reason="SL")
            return

        # Trail to cost once +7 reached
        if ltp - self.pos.entry >= TRAIL_TO_COST_TRIGGER and self.pos.sl < self.pos.entry:
            self.pos.sl = self.pos.entry

    async def enter_position(self, side: str, spot: float):
        prefix, atm_k = pick_strike(self.index, spot, self.stance)
        # pick correct strike for side & stance
        step = 50 if self.index == "NIFTY" else 100
        if self.stance == "ATM":
            k = atm_k
        elif self.stance in ("ITM3", "ITM4"):
            shift = 3 if self.stance == "ITM3" else 4
            if side == "CALL":
                k = atm_k - shift * step
            else:
                k = atm_k + shift * step
        else:
            k = atm_k

        opt_type = "CE" if side == "CALL" else "PE"
        symbol = f"{prefix}{k}{opt_type}"

        qty = self.lots * self.lot_size
        price = await self.broker.market_buy(symbol, qty)
        self.pos = Position(
            side=side, qty=qty, entry=price,
            sl=price - SL_POINTS,
            target=price + TARGET_POINTS
        )

    async def exit_position(self, reason: str):
        if not self.pos:
            return
        symbol = await self.broker.get_symbol_for_position(self.pos)
        await self.broker.market_sell(symbol, self.pos.qty)
        self.pos = None

    async def get_option_ltp(self, pos: Position) -> Optional[float]:
        return await self.broker.get_ltp_for_position(pos)
