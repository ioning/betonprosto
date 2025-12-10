from abc import ABC, abstractmethod
from typing import Any, List, Dict


class BaseParser(ABC):
    """
    Базовый класс парсера источника данных.
    """

    source_name: str

    @abstractmethod
    async def fetch_raw(self) -> Any:
        """
        Получить «сырые» данные с сайта/источника.
        """

    @abstractmethod
    async def parse(self, raw: Any) -> List[Dict[str, Any]]:
        """
        Преобразовать сырые данные в структурированный список записей.
        """

    @abstractmethod
    async def normalize(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Привести данные к единому формату, пригодному для записи в БД.
        """




