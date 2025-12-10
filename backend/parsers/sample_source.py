from typing import Any, List, Dict

from .base import BaseParser


class SampleSourceParser(BaseParser):
    """
    Пример парсера-демо. В реальном проекте здесь будет логика запросов к сайту.
    """

    source_name = "sample_source"

    async def fetch_raw(self) -> Any:
        # Заглушка: в реальности здесь httpx/Playwright и т.п.
        return [
            {
                "supplier_name": "Демо завод бетона",
                "brand": "M300",
                "price": 4500.0,
            }
        ]

    async def parse(self, raw: Any) -> List[Dict[str, Any]]:
        # Для демо считаем, что raw уже в нужной структуре
        return list(raw)

    async def normalize(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        normalized: List[Dict[str, Any]] = []
        for item in items:
            normalized.append(
                {
                    "supplier_name": item.get("supplier_name"),
                    "concrete_brand": item.get("brand"),
                    "price_per_m3": item.get("price"),
                    "currency": "RUB",
                }
            )
        return normalized




