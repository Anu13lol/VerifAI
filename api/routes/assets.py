import sys
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "python"))

from models import Asset, Fingerprint, Organization
from hasher import ImageHasher
from api.deps import get_db

router = APIRouter(tags = ["Assets"])

@router.post('/register')
async def register_assets(
    name: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)):
        try:
            contents = await file.read()
            nparr = np.frombuffer(contents, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        
            if img is None:
                  raise HTTPException(status_code=400, detail="Could not read the image.")
            
            hasher = ImageHasher.from_array(img)
            phash_val = hasher.phash()
            dhash_val = hasher.dhash()

            signed_phash = int.from_bytes(phash_val.to_bytes(8, 'little', signed=False), 'little', signed=True)
            signed_dhash = int.from_bytes(dhash_val.to_bytes(8, 'little', signed=False), 'little', signed=True)

            org = db.query(Organization).first()

            new_asset = Asset(
                  name = name,
                  asset_type = "image",
                  org_id=org.id if org else None
            )

            db.add(new_asset)
            db.flush()

            new_fingerprint = Fingerprint(
                asset_id = new_asset.id,
                phash=signed_phash,
                dhash=signed_dhash
            )

            db.add(new_fingerprint)
            db.commit()
            db.refresh(new_asset)

            return {
                  "asset_id": str(new_asset.id),
                  "name": name,
                  "phash": str(phash_val),
                  "dhash": str(dhash_val)
            }
        
        except Exception as e:
              db.rollback()
              raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")