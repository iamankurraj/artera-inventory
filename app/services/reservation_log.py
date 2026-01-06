import json
from datetime import datetime
from pathlib import Path

RESERVATION_FILE = Path("app/data/reservations.json")


def log_reservation(vin: str, provider: str, part: str):
    RESERVATION_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not RESERVATION_FILE.exists():
        RESERVATION_FILE.write_text("[]")

    with RESERVATION_FILE.open("r+", encoding="utf-8") as f:
        data = json.load(f)

        data.append({
            "vin": vin,
            "provider": provider,
            "part": part,
            "timestamp": datetime.utcnow().isoformat()
        })

        f.seek(0)
        json.dump(data, f, indent=2)
        f.truncate()
