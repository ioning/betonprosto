from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Offer

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/market")
def market_overview(db: Session = Depends(get_db)):
    """
    Простейшая агрегированная аналитика по всему рынку.
    В дальнейшем сюда добавятся фильтры по маркам, районам и периодам.
    """
    agg = (
        db.query(
            func.count(Offer.id).label("offers_count"),
            func.count(func.distinct(Offer.supplier_id)).label("suppliers_count"),
            func.min(Offer.price_per_m3).label("min_price"),
            func.max(Offer.price_per_m3).label("max_price"),
            func.avg(Offer.price_per_m3).label("avg_price"),
        )
        .filter(Offer.price_per_m3.isnot(None))
        .one()
    )

    return {
        "offers_count": agg.offers_count or 0,
        "suppliers_count": agg.suppliers_count or 0,
        "min_price": agg.min_price,
        "max_price": agg.max_price,
        "avg_price": agg.avg_price,
    }




