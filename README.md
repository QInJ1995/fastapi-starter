# fastapi-template

开工骨架：配置、异步 SQLAlchemy、统一响应、业务异常、按域挂路由。新功能复制 `app/modules/demo/item`，再在 `app/api/v1/routers.py` 的 `DOMAIN_CONTROLLERS` 登记。

## 跑起来

```bash
uv sync
uv run main.py run --env=dev
```

或：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python main.py run --env=dev
```

- 文档：http://127.0.0.1:8000/docs
- 健康检查：`GET /health`
- 示例：`/api/v1/demo/item`

开发读 `env/.env.dev`，生产读 `env/.env.prod`。默认 MySQL：`localhost:3306`，库名 `app`，账号 `root`。启动时 `create_all`，库要先建好。换库改对应文件里的 `DATABASE_TYPE`（`mysql`、`postgres`、`sqlite`）以及主机、端口、账号、库名。PostgreSQL：`uv sync --extra postgres`。SQLite：`uv sync --extra sqlite`。

## 打包

打成 wheel 和源码包，产物都在 `dist/`。

uv：

```bash
uv build
```

常规（setuptools）：

```bash
pip install build
python -m build
```

wheel 不含 `env/` 和 `main.py`。在这份代码目录里用生产配置启动：

```bash
uv run main.py run --env=prod
```

或 `python main.py run --env=prod`。

打成镜像（Dockerfile 在 `docker/`）：

```bash
docker build --build-arg DB=mysql -f docker/Dockerfile -t fastapi-template .
docker run --rm -p 8000:8000 fastapi-template
```

`DB` 可选 `mysql`（默认）、`postgres`、`sqlite`。镜像里 `ENVIRONMENT=prod`，入口是 `python main.py run`，读 `env/.env.prod`。上线前填好生产库密码和 `CORS_ORIGINS`。

## 请求约定

- 控制器只做参数和 `SuccessResponse`，业务在 service，SQL 在 crud。
- 一个请求一个事务（`db_getter`），crud 只 `flush`。
- 删除是软删除（`is_deleted`）。
- 错误用 `raise CustomException(msg=..., code=RET.NOT_FOUND.code)`，不要在业务里手写 HTTP 响应。

## 测试

```bash
uv run pytest
```
