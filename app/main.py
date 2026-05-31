from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, SessionLocal, engine
from .routers import admin, auth, hotspots, packages, payments, sessions
from .seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Xtian Connect API",
    version="1.0.0",
    description="Backend for the Xtian Connect WiFi captive-portal app.",
    lifespan=lifespan,
)

# Allow the Flutter app (mobile/web) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to your app's domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(packages.router)
app.include_router(hotspots.router)
app.include_router(payments.router)
app.include_router(sessions.router)
app.include_router(admin.router)


@app.get("/", tags=["health"])
def health():
    return {"service": "xtian-connect-api", "status": "ok"}
