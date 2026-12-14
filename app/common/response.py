from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.common.enums import RET


class ResponseSchema[T](BaseModel):
    code: int = RET.OK.code
    msg: str = RET.OK.msg
    data: T | None = None
    success: bool = True


def _dump(code: int, msg: str, data: Any, success: bool) -> dict[str, Any]:
    return jsonable_encoder(ResponseSchema(code=code, msg=msg, data=data, success=success).model_dump())


class SuccessResponse(JSONResponse):
    def __init__(self, data: Any = None, msg: str = RET.OK.msg, code: int = RET.OK.code) -> None:
        super().__init__(_dump(code, msg, data, True))


class ErrorResponse(JSONResponse):
    def __init__(
        self,
        msg: str = RET.ERROR.msg,
        code: int = RET.ERROR.code,
        status_code: int = 400,
        data: Any = None,
    ) -> None:
        super().__init__(_dump(code, msg, data, False), status_code=status_code)
