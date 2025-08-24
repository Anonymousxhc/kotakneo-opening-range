
# Opening-Price Breakout Options Algo (Kotak Neo API)

This is a **web-hosted FastAPI app** with a minimal frontend to run your strategy:

- **Buy CALL** when the chosen index **crosses above its day open**.
  - Option SL: **5 points**
  - Option Target: **15 points**
  - On **+7 points** open profit, **trail SL to cost** (breakeven).
- **Buy PUT** when the index **crosses below its day open**.
  - Same SL/Target/Trail rules.
- Supports **NIFTY** (NSE) and **SENSEX** (BSE) index options.
- Choose **ATM** or **3–4 ITM** at session start via the web UI.
- Uses **Kotak Neo Trade API** Python SDK.

> You need an active Kotak Neo account and enabled **Neo Trade API** access.

## Quick start (Developer)

### 1) Environment
- Python 3.10+ recommended
- Node.js 18+ (only if you want to rebuild the UI; otherwise the static HTML works)

### 2) Kotak Neo API setup
- Activate the API from Kotak (see references below).
- Put your credentials in `.env` (copy from `.env.example`).

### 3) Install & run backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

### 4) Open the UI
Open `frontend/index.html` in a browser (or host behind nginx—see below). By default it talks to `http://localhost:8000`.

## Deploy to Render/Railway (one-command Docker)
```bash
# From repo root
docker build -t kotakneo-opening-range .
docker run -p 8000:8000 --env-file backend/.env kotakneo-opening-range
```
Point your domain / reverse proxy to the container's `8000` port.

## What the app does (short)
- Logs into Kotak Neo API.
- Subscribes to **index LTP** stream.
- Detects first **break above/below day open** (ignores whipsaws until opposite side triggers after flat/close).
- Selects **nearest-expiry** option:
  - **ATM**: nearest strike to spot.
  - **ITM3 / ITM4**: 3–4 strikes ITM.
- Places **market entry**; then maintains:
  - **Fixed SL** 5 points from entry.
  - **Fixed target** 15 points.
  - **At +7 points**, moves SL to **entry price (cost)**.
- One active position per side at a time (prevents pyramiding).

## Notes / Assumptions
- This is a reference implementation. Verify symbol formats and tokens via your Kotak contract master.
- SENSEX options symbols differ (BSE). Adjust `symbol_finder.py` if required by your contract file.
- All orders are **MIS/Intraday** by default; change in `config.py` if you want NRML.
- No execution is performed in **paper mode** (`PAPER=true` in `.env`).

## References
- Kotak Neo Trade API overview and signup.
- Official Python SDK (v2) install from GitHub.
- Kotak help articles about SDK and activation.

## Risk Disclaimer
This software is **for educational purposes**. Markets are risky. Slippage, gaps, and connectivity issues can cause losses larger than planned. **Test thoroughly** in UAT / paper before going live.
