from pydantic import BaseModel
from enum import Enum

class Index(str, Enum):
    NIFTY = "NIFTY"
    SENSEX = "SENSEX"

class OptionStance(str, Enum):
    ATM = "ATM"
    ITM3 = "ITM3"
    ITM4 = "ITM4"

class StartRequest(BaseModel):
    index: Index
    stance: OptionStance  # ATM or ITM3/ITM4
    lots: int = 1

class State(BaseModel):
    running: bool = False
    index: Index | None = None
    stance: OptionStance | None = None
    lots: int = 0
    day_open: float | None = None
    last_spot: float | None = None
    position: dict | None = None  # {side, entry, qty, sl, target, order_id}
