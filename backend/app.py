import os, asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pydantic import BaseModel
from config import StartRequest, State
from broker import Broker, LiveAuth
from strategy import Strategy

load_dotenv()

app = FastAPI(title="Kotak Neo Opening-Price Trail Algo")

origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

state = State()
task = None
strategy: Strategy | None = None
broker = None

class IndexTick(BaseModel):
    price: float

@app.get("/health")
def health():
    return {"ok": True, "running": state.running, "index": state.index, "stance": state.stance}

@app.post("/start")
async def start(req: StartRequest):
    global task, strategy, broker, state
    if state.running and strategy is not None:
        raise HTTPException(status_code=400, detail="Already running")

    auth = LiveAuth(
        consumer_key=os.getenv("KOTAK_CONSUMER_KEY", ""),
        access_token=os.getenv("KOTAK_ACCESS_TOKEN", ""),
        user_id=os.getenv("KOTAK_USER_ID", ""),
    )
    broker = Broker(auth=auth)
    await broker.connect()

    lot_size = 50 if req.index == "NIFTY" else 10  # adjust per contract
    strategy = Strategy(broker, req.index, req.stance, req.lots, lot_size)
    state.running = True
    state.index = req.index
    state.stance = req.stance
    state.lots = req.lots

    return {"ok": True}

@app.post("/tick")
async def tick(t: IndexTick):
    global strategy, state
    if strategy is None:
        raise HTTPException(status_code=400, detail="Not running")
    await strategy.on_tick(t.price)
    return {"ok": True, "day_open": strategy.state.day_open, "last_spot": strategy.state.last_spot}

@app.post("/stop")
async def stop():
    global state, strategy
    state = State()
    strategy = None
    return {"ok": True}
