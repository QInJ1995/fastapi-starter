from sqlalchemy.ext.asyncio import AsyncSession

from app.core.base_crud import CRUDBase

from .model import ItemModel


class ItemCRUD(CRUDBase[ItemModel]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(ItemModel, db)
