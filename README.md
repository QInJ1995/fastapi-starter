# fastapi-template

开工骨架：配置、异步 SQLAlchemy、统一响应、业务异常、按域挂路由。新功能复制 `app/modules/demo/item`，再在 `app/api/v1/routers.py` 的 `DOMAIN_CONTROLLERS` 登记。

## 跑起来

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python main.py
```

已装 uv 时：`uv sync --group dev && uv run python main.py`。

- 文档：http://127.0.0.1:8000/docs
- 健康检查：`GET /health`
- 示例：`/api/v1/demo/item`

配置在 `env/.env.dev` 这一份里。默认 MySQL：`localhost:3306`，库名 `app`，账号 `root`，密码为空。启动时 `create_all`，库要先建好。换库改这份文件里的 `DATABASE_TYPE`（`mysql`、`postgres`、`sqlite`）以及主机、端口、账号、库名。PostgreSQL 装 `pip install -e ".[postgres]"`，SQLite 装 `pip install -e ".[sqlite]"`。

## 请求约定

- 控制器只做参数和 `SuccessResponse`，业务在 service，SQL 在 crud。
- 一个请求一个事务（`db_getter`），crud 只 `flush`。
- 删除是软删除（`is_deleted`）。
- 错误用 `raise CustomException(msg=..., code=RET.NOT_FOUND.code)`，不要在业务里手写 HTTP 响应。

## 测试

```bash
uv run pytest
```
