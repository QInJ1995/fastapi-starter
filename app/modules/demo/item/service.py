from sqlalchemy.ext.asyncio import AsyncSession

from .crud import ItemCRUD
from .schema import ItemCreate, ItemOut, ItemUpdate, PageResult


class ItemService:
    def __init__(self, db: AsyncSession) -> None:
        self.crud = ItemCRUD(db)

    async def create(self, data: ItemCreate) -> ItemOut:
        return ItemOut.model_validate(await self.crud.create(data.model_dump()))

    async def detail(self, id: int) -> ItemOut:
        return ItemOut.model_validate(await self.crud.get_or_404(id))

    async def page(self, page_no: int, page_size: int) -> PageResult[ItemOut]:
        rows, total = await self.crud.page(page_no, page_size)
        return PageResult(
            items=[ItemOut.model_validate(row) for row in rows],
            total=total,
            page_no=page_no,
            page_size=page_size,
        )

    async def update(self, id: int, data: ItemUpdate) -> ItemOut:
        payload = data.model_dump(exclude_unset=True)
        return ItemOut.model_validate(await self.crud.update(id, payload))

    async def delete(self, id: int) -> None:
        await self.crud.delete(id)
