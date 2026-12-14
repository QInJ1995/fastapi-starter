from fastapi import APIRouter

from app.modules.demo.item.controller import ItemRouter

DOMAIN_CONTROLLERS: dict[str, list[APIRouter]] = {
    "/demo": [ItemRouter],
}

api_v1 = APIRouter()
for prefix, controllers in DOMAIN_CONTROLLERS.items():
    router = APIRouter(prefix=prefix)
    for controller in controllers:
        router.include_router(controller)
    api_v1.include_router(router)
