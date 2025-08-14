# server.py
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
import logging

# ==== CONFIG ====
TENANT = "YOUR_TENANT"        # e.g. "mytenant"
API_KEY_ID = ""
API_KEY = ""

BASE_URL = f"

# === Logging ===
logging.basicConfig(level=logging.INFO)

# === FastAPI Setup ===
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Serve static files from /web folder
app.mount("/web", StaticFiles(directory="web"), name="web")

@app.get("/")
def root():
    return FileResponse("web/index.html")


# === API request helper ===
def make_request(endpoint, payload=None):
    url = BASE_URL + endpoint
    headers = {
        "x-xdr-auth-id": str(API_KEY_ID),
        "Authorization": API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    try:
        res = requests.post(url=url, headers=headers, json=payload, timeout=10)
        res.raise_for_status()
        return res.json()
    except requests.exceptions.RequestException as e:
        logging.warning(f"API request failed: {e}")
        return None
    except ValueError as e:
        logging.warning(f"Failed to parse JSON: {e}")
        return None


# === API endpoint for risky hosts ===
@app.get("/api/risky-hosts")
def risky_hosts(limit: int = 50):
    response = make_request("get_risky_hosts")

    items = []
    if response and "reply" in response:
        for row in response["reply"][:limit]:
            try:
                items.append({
                    "label": str(row.get("id", "unknown")),
                    "score": float(row.get("score", 0))
                })
            except (TypeError, ValueError):
                continue

    # Fallback mock data
    if not items:
        logging.info("Using fallback mock data")
        items = [
            {"label": "alice", "score": 10},
            {"label": "bob", "score": 25},
            {"label": "charlie", "score": 55},
            {"label": "dana", "score": 72},
            {"label": "eve", "score": 95}
        ]

    return {"items": items}


if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
