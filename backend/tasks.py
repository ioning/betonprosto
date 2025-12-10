import asyncio
from datetime import datetime
from typing import List

from fastapi import Depends
from sqlalchemy.orm import Session

from .models import Supplier, Offer
from .parsers.sample_source import SampleSourceParser
from .parsers.suppliers_list import SUPPLIER_SOURCES


async def run_parsers_once(db: Session) -> None:
    """
    Запустить все доступные парсеры один раз и сохранить данные в БД.
    Пока реализован демо-парсер и инициализация списка поставщиков.
    """
    # 1. Обеспечиваем наличие поставщиков из статического списка
    for src in SUPPLIER_SOURCES:
        supplier = db.query(Supplier).filter(Supplier.name == src["name"]).first()
        if not supplier:
            supplier = Supplier(
                name=src["name"],
                website=src.get("website"),
                short_info=src.get("short_info"),
            )
            db.add(supplier)
        else:
            # Обновляем краткую информацию, если она изменилась или отсутствует
            if not supplier.short_info and src.get("short_info"):
                supplier.short_info = src["short_info"]
    db.commit()

    # 2. Запускаем демо-парсеры предложений
    parsers = [SampleSourceParser()]

    for parser in parsers:
        raw = await parser.fetch_raw()
        parsed = await parser.parse(raw)
        normalized = await parser.normalize(parsed)

        for item in normalized:
            supplier_name = item.get("supplier_name")
            supplier = (
                db.query(Supplier).filter(Supplier.name == supplier_name).first()
            )
            if not supplier:
                supplier = Supplier(name=supplier_name)
                db.add(supplier)
                db.commit()
                db.refresh(supplier)

            offer = Offer(
                supplier_id=supplier.id,
                concrete_brand=item.get("concrete_brand", ""),
                price_per_m3=item.get("price_per_m3", 0.0),
                currency=item.get("currency", "RUB"),
                last_seen_at=datetime.utcnow(),
            )
            db.add(offer)
        db.commit()


def schedule_daily_parsing():
    """
    Заглушка под планировщик.
    В реальной реализации здесь будет подключение APScheduler/cron,
    который запускает run_parsers_once() каждый день в 12:00 по МСК.
    """
    # Реальная логика планировщика будет добавлена отдельно.
    return


