from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from ..models import Supplier, Offer


def recalculate_ratings(db: Session, freshness_hours: int = 24) -> None:
    """
    Очень простой алгоритм ранжирования:
    - считаем среднюю цену по свежим предложениям поставщика;
    - чем ниже цена, тем выше рейтинг.
    В дальнейшем здесь можно учесть больше факторов.
    """
    freshness_threshold = datetime.utcnow() - timedelta(hours=freshness_hours)

    suppliers = db.query(Supplier).all()
    if not suppliers:
        return

    supplier_avg_prices = {}
    for supplier in suppliers:
        offers_q = (
            db.query(Offer)
            .filter(Offer.supplier_id == supplier.id)
            .filter(Offer.last_seen_at >= freshness_threshold)
        )
        prices = [o.price_per_m3 for o in offers_q if o.price_per_m3 is not None]
        if prices:
            supplier_avg_prices[supplier.id] = sum(prices) / len(prices)

    if not supplier_avg_prices:
        return

    # Нормализуем так, чтобы минимальная цена получала рейтинг ближе к 1.0, максимальная — к 0.1
    min_price = min(supplier_avg_prices.values())
    max_price = max(supplier_avg_prices.values())
    price_range = max_price - min_price or 1.0

    for supplier in suppliers:
        avg_price: Optional[float] = supplier_avg_prices.get(supplier.id)
        if avg_price is None:
            # Нет свежих данных — рейтинг минимальный
            supplier.rating_score = 0.0
        else:
            normalized = 1.0 - (avg_price - min_price) / price_range
            supplier.rating_score = round(0.1 + 0.9 * normalized, 3)

    db.commit()




