from fastapi import APIRouter
from app.db import get_connection

router = APIRouter(prefix="/inventory", tags=["Inventory"])


# --------------------------------------------------
# 1️⃣ Get available countries
# --------------------------------------------------
@router.get("/countries")
def get_countries():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT country
        FROM providers
        ORDER BY country;
    """)

    data = [r[0] for r in cur.fetchall()]
    cur.close()
    conn.close()
    return data


# --------------------------------------------------
# 2️⃣ Get regions for a country
# --------------------------------------------------
@router.get("/regions")
def get_regions(country: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT region
        FROM providers
        WHERE country = %s
        ORDER BY region;
    """, (country,))

    data = [r[0] for r in cur.fetchall()]
    cur.close()
    conn.close()
    return data


# --------------------------------------------------
# 3️⃣ Get all distinct parts
# --------------------------------------------------
@router.get("/parts")
def get_parts():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT part_name
        FROM inventories
        ORDER BY part_name;
    """)

    data = [r[0] for r in cur.fetchall()]
    cur.close()
    conn.close()
    return data


# --------------------------------------------------
# 4️⃣ Search inventory (FIXED: provider_id added)
# --------------------------------------------------
@router.get("/search")
def search(country: str, region: str, part: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            p.id        AS provider_id,
            p.name      AS provider,
            i.part_name AS part,
            i.quantity
        FROM inventories i
        JOIN providers p ON p.id = i.provider_id
        WHERE p.country = %s
          AND p.region = %s
          AND i.part_name = %s
          AND i.quantity > 0
        ORDER BY p.name;
    """, (country, region, part))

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


# --------------------------------------------------
# 5️⃣ Parts grid (no provider needed)
# --------------------------------------------------
@router.get("/available-parts")
def available_parts():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            part_name,
            SUM(quantity) AS total_quantity
        FROM inventories
        WHERE quantity > 0
        GROUP BY part_name
        ORDER BY part_name;
    """)

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [
        {
            "part_name": r[0],
            "total_quantity": r[1]
        }
        for r in rows
    ]


# --------------------------------------------------
# 6️⃣ Part detail (Quick View) — FIXED
# --------------------------------------------------
@router.get("/part-detail")
def part_detail(part_name: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            p.id        AS provider_id,
            p.name      AS provider,
            p.region,
            p.country,
            i.quantity
        FROM inventories i
        JOIN providers p ON p.id = i.provider_id
        WHERE i.part_name = %s
          AND i.quantity > 0
        ORDER BY p.country, p.region, p.name;
    """, (part_name,))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return {
        "part_name": part_name,
        "inventory": [
            {
                "provider_id": r[0],
                "provider": r[1],
                "region": r[2],
                "country": r[3],
                "quantity": r[4]
            }
            for r in rows
        ]
    }
