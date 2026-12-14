from enum import Enum


class RET(Enum):
    OK = (0, "成功")
    ERROR = (1, "请求错误")
    NOT_FOUND = (404, "资源不存在")
    EXCEPTION = (-1, "系统异常")

    @property
    def code(self) -> int:
        return self.value[0]

    @property
    def msg(self) -> str:
        return self.value[1]
