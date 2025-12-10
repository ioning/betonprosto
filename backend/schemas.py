from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class SupplierBase(BaseModel):
    name: str
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    region: Optional[str] = None
    short_info: Optional[str] = None


class SupplierCreate(SupplierBase):
    pass


class SupplierRead(SupplierBase):
    id: int
    rating_score: float
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class OfferBase(BaseModel):
    supplier_id: int
    concrete_brand: str
    price_per_m3: float
    currency: str = "RUB"
    delivery_price: Optional[float] = None
    min_order_volume: Optional[float] = None
    delivery_area: Optional[str] = None
    has_pump: bool = False
    winter_supply: bool = False


class OfferCreate(OfferBase):
    pass


class OfferRead(OfferBase):
    id: int
    last_seen_at: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class SupplierWithOffers(SupplierRead):
    offers: List[OfferRead] = []


