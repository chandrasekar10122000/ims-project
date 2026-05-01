from fastapi import FastAPI
from datetime import datetime, UTC
import redis
import json
from pymongo import MongoClient

# ✅ CREATE APP FIRST
app = FastAPI()

# Redis
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# MongoDB
mongo = MongoClient("mongodb://127.0.0.1:27017/")
db = mongo["ims"]
incidents_collection = db["incidents"]

@app.get("/")
def root():
    return {"message": "IMS Backend Running 🚀"}

@app.get("/health")
def health():
    return {"status": "ok", "time": str(datetime.now(UTC))}

# 🔥 Signal ingestion
@app.post("/signals")
def ingest_signal(signal: dict):
    r.lpush("signal_queue", json.dumps(signal))
    return {"status": "queued"}

# 🔥 CLOSE INCIDENT
@app.post("/incident/close")
def close_incident(component_id: str, rca: str):
    incident = incidents_collection.find_one(
        {"component_id": component_id, "status": "OPEN"}
    )

    if not incident:
        return {"message": "No open incident found"}

    incidents_collection.update_one(
        {"_id": incident["_id"]},
        {
            "$set": {
                "status": "CLOSED",
                "closed_at": str(datetime.now(UTC)),
                "rca": rca
            }
        }
    )

    return {"message": "Incident closed successfully"}