# fastapi-template

开工骨架：配置、异步 SQLAlchemy、统一响应、业务异常、按域挂路由。新功能复制 `app/modules/demo/item`，再在 `app/api/v1/routers.py` 的 `DOMAIN_CONTROLLERS` 登记。

## 跑起来

```bash
cp .env.example .env
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python main.py
```

已装 uv 时：`uv sync --group dev && uv run python main.py`。

- 文档：http://127.0.0.1:8000/docs
- 健康检查：`GET /health`
- 示例：`/api/v1/demo/item`

默认 SQLite 文件 `data/app.db`，启动时 `create_all`。换 PostgreSQL 只改 `DATABASE_URL`，并自行安装 `asyncpg`。

## 请求约定

- 控制器只做参数和 `SuccessResponse`，业务在 service，SQL 在 crud。
- 一个请求一个事务（`db_getter`），crud 只 `flush`。
- 删除是软删除（`is_deleted`）。
- 错误用 `raise CustomException(msg=..., code=RET.NOT_FOUND.code)`，不要在业务里手写 HTTP 响应。

## 测试

```bash
uv run pytest
```
