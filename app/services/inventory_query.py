from app.db import get_connection
import re


import re
def normalize_region(region: str | None) -> str | None:
    if not region:
        return None

    region = region.lower().strip()
    region = re.sub(r"[^a-z\s]", "", region)

    REGION_MAP = {
    # India
    "mumbai": "MUM",
    "bombay": "MUM",
    "tamil nadu": "TAM",
    "tamil": "TAM",
    "punjab": "PUN",
    "bangalore": "BLR",
    "bengaluru": "BLR",
    "delhi": "DEL",
    "delhi ncr": "DEL",
    "kerala": "KEL",
    "kochi": "KEL",
    "ernakulam": "KEL",

    # USA
    "georgia": "GEO",
    "california": "CAL",
    "texas": "TEX",
    "new york": "NYK",
    "houston": "HOU",
    "arizona": "ARI",

    # Canada
    "ontario": "ONT",
    "alberta": "ALB",
    "toronto": "TOR",
    "newfoundland": "NFL",

    # Australia
    "melbourne": "MEL",
    "victoria": "VIC",
    "queensland": "QLD",
    "new south wales": "NSW"
}

    for key, code in REGION_MAP.items():
        if key in region:
            return code

    return None


def find_part(part: str, region: str | None):
    conn = get_connection()
    cur = conn.cursor()

    if region:
        cur.execute("""
            SELECT
                p.id        AS provider_id,
                p.name      AS provider,
                i.part_name AS part,
                i.quantity
            FROM inventories i
            JOIN providers p ON p.id = i.provider_id
            WHERE i.part_name ILIKE %s
              AND p.region = %s
              AND i.quantity > 0
            ORDER BY p.name;
        """, (f"%{part}%", region))
    else:
        cur.execute("""
            SELECT
                p.id        AS provider_id,
                p.name      AS provider,
                i.part_name AS part,
                i.quantity
            FROM inventories i
            JOIN providers p ON p.id = i.provider_id
            WHERE i.part_name ILIKE %s
              AND i.quantity > 0
            ORDER BY p.name;
        """, (f"%{part}%",))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "provider_id": r[0],
            "provider": r[1],
            "part": r[2],
            "quantity": r[3]
        }
        for r in rows
    ]
