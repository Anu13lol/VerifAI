import os
import sys
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import google.generativeai as genai

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "python"))

from models import Asset, Fingerprint
from api.deps import get_db

router = APIRouter(prefix="/report", tags = ["Report"])

def get_gemini_model():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-2.5-flash")

@router.get("/{asset_id}")
async def generate_threat_report(asset_id: str, db: Session = Depends(get_db)):
    try:
        asset = db.query(Asset).filter(Asset.id == asset_id).first()
        if not asset:
            raise HTTPException(status_code=404, detail="Asset not found")
        
        fingerprint = db.query(Fingerprint).filter(Fingerprint.asset_id == asset_id).first()

        phash_str = "Not Computed"
        dhash_str = "Not Computed"

        if fingerprint and fingerprint.phash and fingerprint.dhash:
            phash_str = str(int.from_bytes(fingerprint.phash.to_bytes(8, 'little', signed = True), 'little', signed = False))
            dhash_str = str(int.from_bytes(fingerprint.dhash.to_bytes(8, 'little', signed = True), 'little', signed = False))

        model = get_gemini_model()
        if not model:
            threat_summary = "WARNING: GEMINI_API_KEY enviroment variable not found. AI Summary Skipped"
        else:
            prompt = f"""
            Act as an expert cybersecurity analyst for an anti-piracy platform called MediaGuard.
            We have ingested a digital asset and extracted its hardware-accelerated cryptographic signatures.
            
            Asset Details:
            - Name: {asset.name}
            - Type: {asset.asset_type}
            - Primary pHash Signature: {phash_str}
            - Secondary dHash Signature: {dhash_str}

            Generate a concise, 2-paragraph threat intelligence summary for this asset. 
            Explain what having these deterministic hashes means for tracking the asset across the web, 
            and assess the risk of unauthorized visual manipulation (cropping, deepfakes, color shifting).
            Do not use generic filler; make it sound like a technical dashboard report.
            """
            
            response = model.generate_content(prompt)
            threat_summary = response.text

        return {
            "status": "success",
            "asset_id": asset_id,
            "metadata": {
                "name": asset.name,
                "type": asset.asset_type
            },
            "signatures": {
                "phash": phash_str,
                "dhash": dhash_str
            },
            "ai_threat_analysis": threat_summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))