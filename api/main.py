import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Dynamically add the python/ folder to path
sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from database import init_db, SessionLocal
from models import Organization
from api.routes import assets, scan, alerts, report

app = FastAPI(title="VerifAI API", version="1.0.0")

# Allow frontend to talk to the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    try:
        init_db()
    
        # Ensure the dummy org exists for testing
        db = SessionLocal()
        org = db.query(Organization).filter_by(name="Hackathon Demo Org").first()
        if not org:
            org = Organization(name="Hackathon Demo Org", api_key="demo_key_123")
            db.add(org)
            db.commit()
        db.close()
    except Exception as e:
        print(f"DB startup warning: {e}")


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "operational", "engine": "verifai_core"}

# Mount the routers with clear prefixes
app.include_router(assets.router, prefix="/assets")
app.include_router(scan.router, prefix="/scan")
app.include_router(alerts.router, prefix="/alerts")
app.include_router(report.router)


if __name__ == "__main__":
    # This allows you to run it via `python main.py` directly
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)