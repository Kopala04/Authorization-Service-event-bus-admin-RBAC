import os
import time
import requests

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")
TOPIC = os.getenv("TOPIC", "auth.user_registered")
CONSUMER = os.getenv("CONSUMER", "worker-1")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "").strip()

if not ACCESS_TOKEN:
    raise SystemExit(
        "ACCESS_TOKEN is empty.\n"
        "Set it like:\n"
        '  set ACCESS_TOKEN=YOUR_TOKEN_HERE\n'
        "or in PowerShell:\n"
        '  $env:ACCESS_TOKEN="YOUR_TOKEN_HERE"\n'
    )

headers = {
    "accept": "application/json",
    "content-type": "application/json",
    "authorization": f"Bearer {ACCESS_TOKEN}",
}

def consume():
    r = requests.post(
        f"{API_BASE}/events/consume",
        headers=headers,
        json={
            "topic": TOPIC,
            "consumer": CONSUMER,
            "max_messages": 10,
            "visibility_timeout_seconds": 30,
        },
        timeout=20,
    )
    r.raise_for_status()
    return r.json()

def ack(ids):
    r = requests.post(
        f"{API_BASE}/events/ack",
        headers=headers,
        json={"consumer": CONSUMER, "event_ids": ids},
        timeout=20,
    )
    r.raise_for_status()
    return r.json()

def handle_event(ev):
    # Simulate doing real work (email, analytics, etc.)
    print(f"\n=== EVENT {ev['topic']} ===")
    print(f"id: {ev['id']}")
    print(f"payload: {ev['payload']}")
    # pretend work
    time.sleep(0.2)

def main():
    print(f"Worker started. topic={TOPIC} consumer={CONSUMER} api={API_BASE}")
    while True:
        try:
            events = consume()
            if not events:
                time.sleep(1.0)
                continue

            ids = []
            for ev in events:
                handle_event(ev)
                ids.append(ev["id"])

            res = ack(ids)
            print("ACK:", res)

        except requests.HTTPError as e:
            print("HTTP error:", e.response.status_code, e.response.text)
            time.sleep(2.0)
        except Exception as e:
            print("Error:", repr(e))
            time.sleep(2.0)

if __name__ == "__main__":
    main()
