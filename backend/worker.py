import redis
import json
import time
from datetime import datetime, UTC
from pymongo import MongoClient

# Redis connection
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# MongoDB connection
mongo = MongoClient("mongodb://127.0.0.1:27017/")
db = mongo["ims"]

signals_collection = db["signals"]
incidents_collection = db["incidents"]

print("🚀 Worker started...")

while True:
    try:
        signal = r.brpop("signal_queue", timeout=5)

        if signal:
            data = json.loads(signal[1])

            # 🔥 DEBUG PRINT (VERY IMPORTANT)
            print("🔥 inserting into mongo:", data)

            # ✅ INSERT SIGNAL
            signals_collection.insert_one(data)

            component_id = data.get("component_id")
            debounce_key = f"debounce:{component_id}"

            if r.exists(debounce_key):
                print(f"🔁 Grouped signal for {component_id}")

                incidents_collection.update_one(
                    {"component_id": component_id, "status": "OPEN"},
                    {"$push": {"signals": data}}
                )

            else:
                r.set(debounce_key, "1", ex=10)

                incident = {
                    "component_id": component_id,
                    "status": "OPEN",
                    "created_at": str(datetime.now(UTC)),
                    "signals": [data]
                }

                incidents_collection.insert_one(incident)

                print(f"🔥 New INCIDENT created for {component_id}")

        else:
            print("⏳ Waiting for signals...")
            time.sleep(1)

    except Exception as e:
        print("❌ ERROR:", str(e))
        time.sleep(2)