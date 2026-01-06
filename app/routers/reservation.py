
# from fastapi import APIRouter, HTTPException
# from app.db import get_connection
# import re

# router = APIRouter(prefix="/reserve", tags=["Reservation"])

# # VIN format: ART-25-04-00001
# VIN_REGEX = r"[A-Z]{3}-\d{2}-\d{2}-\d{5}"


# # --------------------------------------------------
# # 1️⃣ VIN VERIFICATION (GET)
# # --------------------------------------------------

# @router.get("/verify-vin")
# def verify_vin(vin: str):
#     vin = vin.strip().upper()

#     if not re.fullmatch(VIN_REGEX, vin):
#         return {"valid": False, "reason": "invalid_format"}

#     conn = get_connection()
#     cur = conn.cursor()

#     cur.execute(
#         """
#         SELECT country, region
#         FROM vehicle_registry
#         WHERE vin = %s;
#         """,
#         (vin,)
#     )

#     row = cur.fetchone()
#     cur.close()
#     conn.close()

#     if not row:
#         return {"valid": False, "reason": "not_registered"}

#     country, region = row

#     return {
#         "valid": True,
#         "vin": vin,
#         "country": country,
#         "region": region
#     }


# # --------------------------------------------------
# # 2️⃣ REAL RESERVATION (POST) — INVENTORY REDUCTION
# # --------------------------------------------------
# @router.post("")
# def reserve(vin: str, provider: str, part: str):
#     vin = vin.strip().upper()

#     if not re.fullmatch(VIN_REGEX, vin):
#         raise HTTPException(400, "Invalid VIN format")

#     conn = get_connection()
#     cur = conn.cursor()

#     # 1️⃣ Get VIN country
#     cur.execute(
#         "SELECT country FROM vehicle_registry WHERE vin = %s;",
#         (vin,)
#     )
#     row = cur.fetchone()

#     if not row:
#         cur.close()
#         conn.close()
#         raise HTTPException(403, "VIN not recognized")

#     vin_country = row[0]

#     # 2️⃣ Check provider + inventory (country enforced here)
#     cur.execute(
#         """
#         SELECT i.id, i.quantity, p.country
#         FROM inventories i
#         JOIN providers p ON p.id = i.provider_id
#         WHERE p.name = %s
#           AND i.part_name = %s
#         FOR UPDATE;
#         """,
#         (provider, part)
#     )

#     inv = cur.fetchone()

#     if not inv:
#         cur.close()
#         conn.close()
#         raise HTTPException(404, "Inventory not found")

#     inventory_id, quantity, provider_country = inv

#     # 🚫 COUNTRY MISMATCH RULE
#     if provider_country != vin_country:
#         cur.close()
#         conn.close()
#         raise HTTPException(
#             status_code=403,
#             detail=f"This vehicle is registered in {vin_country}. "
#                    f"You can only reserve parts within {vin_country}."
#         )

#     if quantity <= 0:
#         cur.close()
#         conn.close()
#         raise HTTPException(400, "Out of stock")

#     # 3️⃣ Reduce quantity
#     cur.execute(
#         "UPDATE inventories SET quantity = quantity - 1 WHERE id = %s;",
#         (inventory_id,)
#     )

#     conn.commit()
#     cur.close()
#     conn.close()

#     return {"status": "reserved"}

from fastapi import APIRouter, HTTPException
from app.services.reservation_log import log_reservation

from app.db import get_connection
import re

router = APIRouter(prefix="/reserve", tags=["Reservation"])

# VIN format: ART-25-04-00001
VIN_REGEX = r"[A-Z]{3}-\d{2}-\d{2}-\d{5}"


# --------------------------------------------------
# 1️⃣ VIN VERIFICATION (GET)
# --------------------------------------------------
@router.get("/verify-vin")
def verify_vin(vin: str):
    vin = vin.strip().upper()

    if not re.fullmatch(VIN_REGEX, vin):
        return {"valid": False, "reason": "invalid_format"}

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT country, region
        FROM vehicle_registry
        WHERE vin = %s;
        """,
        (vin,)
    )

    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        return {"valid": False, "reason": "not_registered"}

    country, region = row

    return {
        "valid": True,
        "vin": vin,
        "country": country,
        "region": region
    }


# --------------------------------------------------
# 2️⃣ REAL RESERVATION (POST)
# FIXED: provider_id used, country enforced, safe locking
# --------------------------------------------------
@router.post("")
def reserve(vin: str, provider_id: int, part: str):
    vin = vin.strip().upper()
    part = part.strip()

    if not re.fullmatch(VIN_REGEX, vin):
        raise HTTPException(status_code=400, detail="Invalid VIN format")

    conn = get_connection()
    cur = conn.cursor()

    # 1️⃣ Get VIN country
    cur.execute(
        "SELECT country FROM vehicle_registry WHERE vin = %s;",
        (vin,)
    )
    row = cur.fetchone()

    if not row:
        cur.close()
        conn.close()
        raise HTTPException(status_code=403, detail="VIN not recognized")

    vin_country = row[0]

    # 2️⃣ Fetch inventory + provider country
    cur.execute(
        """
        SELECT i.id, i.quantity, p.country
        FROM inventories i
        JOIN providers p ON p.id = i.provider_id
        WHERE i.provider_id = %s
          AND i.part_name = %s
        FOR UPDATE;
        """,
        (provider_id, part)
    )

    inv = cur.fetchone()

    if not inv:
        cur.close()
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Inventory not found for this provider and part"
        )

    inventory_id, quantity, provider_country = inv

    # 🔥 INSERTED CHECK — THIS IS THE LINE YOU ASKED ABOUT
    if provider_country != vin_country:
        cur.close()
        conn.close()
        raise HTTPException(
            status_code=400,
            detail=(
                f"Your vehicle is registered in {vin_country}. "
                f"Reservations are not allowed for providers in another country."
            )
        )

    if quantity <= 0:
        cur.close()
        conn.close()
        raise HTTPException(status_code=400, detail="Out of stock")

    # 3️⃣ Reduce quantity
    cur.execute(
        "UPDATE inventories SET quantity = quantity - 1 WHERE id = %s;",
        (inventory_id,)
    )

    conn.commit()
    cur.close()
    conn.close()

    return {
        "status": "reserved",
        "provider_id": provider_id,
        "part": part,
        "vin": vin
    }
