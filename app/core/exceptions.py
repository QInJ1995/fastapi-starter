import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from app.common.enums import RET
from app.common.response import ErrorResponse

logger = logging.getLogger("app")

_CODE_TO_HTTP = {
    RET.NOT_FOUND.code: status.HTTP_404_NOT_FOUND,
    RET.EXCEPTION.code: status.HTTP_400_BAD_REQUEST,
    RET.ERROR.code: status.HTTP_400_BAD_REQUEST,
}


class CustomException(Exception):
    def __init__(self, msg: str = RET.EXCEPTION.msg, code: int = RET.EXCEPTION.code) -> None:
        super().__init__(msg)
        self.msg = msg
        self.code = code
        self.status_code = _CODE_TO_HTTP.get(code, status.HTTP_400_BAD_REQUEST)


def handle_exception(app: FastAPI) -> None:
    @app.exception_handler(CustomException)
    async def custom_exception_handler(request: Request, exc: CustomException):
        logger.warning("%s %s %s", request.method, request.url.path, exc.msg)
        return ErrorResponse(msg=exc.msg, code=exc.code, status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = exc.errors()
        msg = errors[0].get("msg", "请求参数验证失败") if errors else "请求参数验证失败"
        logger.warning("%s %s %s", request.method, request.url.path, msg)
        return ErrorResponse(msg=str(msg), status_code=422, data=errors)

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        detail = exc.detail if isinstance(exc.detail, str) else "请求错误"
        return ErrorResponse(msg=detail, status_code=exc.status_code)

    @app.exception_handler(IntegrityError)
    async def integrity_exception_handler(request: Request, exc: IntegrityError):
        logger.exception("数据库约束失败 %s %s", request.method, request.url.path)
        return ErrorResponse(msg="数据已存在或违反完整性约束", status_code=status.HTTP_409_CONFLICT)

    @app.exception_handler(Exception)
    async def all_exception_handler(request: Request, exc: Exception):
        logger.exception("未捕获异常 %s %s", request.method, request.url.path)
        return ErrorResponse(msg="服务器内部错误", code=500, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
