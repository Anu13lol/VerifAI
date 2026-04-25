import sys
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "python"))

from models import Fingerprint
from api.deps import get_db

router = APIRouter(tags=['Alerts'])

@router.get("")
async def get_alerts(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    try:

        fingerprints = db.query(Fingerprint).offset(skip).limit(limit).all()

        results = []
        for fp in fingerprints:
            if fp.phash is None or fp.dhash is None:
                continue

            unsigned_phash = int.from_bytes(
                fp.phash.to_bytes(8, 'little', signed = True),
                'little',
                signed = False
            )
            unsigned_dhash = int.from_bytes(
                fp.dhash.to_bytes(8, 'little', signed = True),
                'little',
                signed = False
            )
            results.append({
                "fingerprint_id": fp.id,
                "asset_id": str(fp.asset_id),
                "phash": str(unsigned_phash),
                "dhash": str(unsigned_dhash)
            })

        return results

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))