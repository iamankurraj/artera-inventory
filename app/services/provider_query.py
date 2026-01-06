from app.db import get_connection

def find_providers(region: str | None):
    if not region:
        return []

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT DISTINCT name
        FROM providers
        WHERE region = %s
        ORDER BY name;
    """, (region,))

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [r[0] for r in rows]
