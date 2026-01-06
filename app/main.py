from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent


from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.routers import inventory, reservation, chat

app = FastAPI()

# -------------------------------
# API ROUTERS
# -------------------------------
app.include_router(inventory.router)
app.include_router(reservation.router)
app.include_router(chat.router)

# -------------------------------
# STATIC FILES
# -------------------------------
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

@app.get("/")
def serve_frontend():
    return FileResponse(BASE_DIR / "static" / "index.html")
