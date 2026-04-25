import sys
import pathlib
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import cv2
import numpy as np

# Use pathlib correctly
Path = pathlib.Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "python"))

from models import Fingerprint
from hasher import ImageHasher
from api.deps import get_db
import verifai_engine

router = APIRouter(tags=['Scan'])

@router.post("/")
async def scan_asset(
    file: UploadFile = File(...),
    threshold: int = 10,
    db: Session = Depends(get_db)
):
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)

        if img is None:
            raise HTTPException(status_code=400, detail="Could not read the image.")

        hasher = ImageHasher.from_array(img)
        query_phash = hasher.phash()

        all_fingerprints = db.query(Fingerprint).all()
        matches = []

        for fp in all_fingerprints:
            if fp.phash is None:
                continue
            
            # Assuming fp.phash is already an integer from SQLAlchemy BigInteger
            # Hamming distance should be calculated between two integers
            dist = verifai_engine.hamming_dist(query_phash, fp.phash)

            if dist <= threshold:
                matches.append({
                    "asset_id": str(fp.asset_id),
                    "distance": dist
                })

        if not matches:
            return {"match": False, "matches": []}
        
        matches.sort(key=lambda x: x["distance"])
        return {"match": True, "matches": matches}

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")
