from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import db_getter

from .schema import ItemCreate, ItemOut, ItemUpdate, PageResult
from .service import ItemService

ItemRouter = APIRouter(prefix="/item", tags=["示例条目"])


@ItemRouter.post("/create", summary="创建条目", response_model=ResponseSchema[ItemOut])
async def create_item(data: ItemCreate, db: Annotated[AsyncSession, Depends(db_getter)]):
    return SuccessResponse(data=await ItemService(db).create(data), msg="创建成功")


@ItemRouter.get("/list", summary="分页查询", response_model=ResponseSchema[PageResult[ItemOut]])
async def list_items(
    db: Annotated[AsyncSession, Depends(db_getter)],
    page_no: Annotated[int, Query(ge=1, le=10_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return SuccessResponse(data=await ItemService(db).page(page_no, page_size))


@ItemRouter.get("/detail/{id}", summary="条目详情", response_model=ResponseSchema[ItemOut])
async def get_item(id: Annotated[int, Path(ge=1)], db: Annotated[AsyncSession, Depends(db_getter)]):
    return SuccessResponse(data=await ItemService(db).detail(id))


@ItemRouter.put("/update/{id}", summary="修改条目", response_model=ResponseSchema[ItemOut])
async def update_item(
    id: Annotated[int, Path(ge=1)],
    data: ItemUpdate,
    db: Annotated[AsyncSession, Depends(db_getter)],
):
    return SuccessResponse(data=await ItemService(db).update(id, data), msg="修改成功")


@ItemRouter.delete("/delete/{id}", summary="删除条目", response_model=ResponseSchema[None])
async def delete_item(id: Annotated[int, Path(ge=1)], db: Annotated[AsyncSession, Depends(db_getter)]):
    await ItemService(db).delete(id)
    return SuccessResponse(msg="删除成功")
