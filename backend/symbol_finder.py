import math
from datetime import datetime, timedelta

# Placeholder strike rounding; adjust per instrument conventions
def round_strike(index: str, spot: float) -> int:
    # NIFTY strike step 50; SENSEX step 100 (adjust if needed)
    step = 50 if index == "NIFTY" else 100
    return int(round(spot / step) * step)

def pick_strike(index: str, spot: float, stance: str) -> tuple[str, int]:
    base = round_strike(index, spot)
    if stance == "ATM":
        k = base
    elif stance == "ITM3":
        k = base - (3 * (50 if index == "NIFTY" else 100))  # for CALLs above-break, use CE ITM; below-break uses PE ITM in app
    elif stance == "ITM4":
        k = base - (4 * (50 if index == "NIFTY" else 100))
    else:
        k = base
    return expiry_symbol_prefix(index), k

def expiry_symbol_prefix(index: str) -> str:
    # Use nearest weekly expiry for NIFTY, monthly for SENSEX if weekly not available
    # You MUST map to Kotak contract master for exact symbol format.
    # Return a generic prefix; app will complete with strike and option type.
    dt = datetime.now()
    # Very naive weekly expiry calc (Thu); please replace with exchange calendar.
    days_ahead = (3 - dt.weekday()) % 7  # 3=Thu
    if days_ahead == 0 and dt.hour >= 15 and dt.minute >= 30:
        days_ahead = 7
    expiry = (dt + timedelta(days=days_ahead)).strftime("%d%b%y").upper()
    if index == "NIFTY":
        return f"NIFTY{expiry}"
    else:
        # SENSEX: adjust as per BSE format
        return f"SENSEX{expiry}"
