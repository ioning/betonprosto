from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/api/v1/offers", tags=["offers"])


@router.get("/", response_model=List[schemas.OfferRead])
def list_offers(
    brand: Optional[str] = None,
    supplier_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.Offer)
    if brand:
        query = query.filter(models.Offer.concrete_brand == brand)
    if supplier_id:
        query = query.filter(models.Offer.supplier_id == supplier_id)
    return query.all()


@router.post("/", response_model=schemas.OfferRead)
def create_offer(offer: schemas.OfferCreate, db: Session = Depends(get_db)):
    db_offer = models.Offer(**offer.dict())
    db.add(db_offer)
    db.commit()
    db.refresh(db_offer)
    return db_offer




