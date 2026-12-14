# fastapi-starter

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
- 健康检查：`GET /health`。未启用数据库时只表示进程正常；启用后会查库，库不通是 503
- 示例：`/api/v1/demo/item`（启用数据库后才有）

开发读 `env/.env.dev`，只监听 `127.0.0.1`，跨域默认关闭。前端不同源时再写 `CORS_ORIGINS`。生产读 `env/.env.prod`（从 `env/.env.prod.example` 复制，该文件不进仓库、不进镜像）。`DATABASE_TYPE` 留空时不连接数据库，服务可以直接启动。启用时改成 `mysql`、`postgres` 或 `sqlite`，安装同名驱动，并填好主机、端口、账号、库名。MySQL 默认 `localhost:3306`，库名 `app`，账号 `root`，库要先建好。启动时 Alembic 把库同步到最新迁移，SQL 按 `DATABASE_TYPE` 编译。改了模型后：

```bash
uv run main.py revision --env=dev
uv run main.py upgrade --env=dev
```

`uv sync --extra mysql`、`uv sync --extra postgres`、`uv sync --extra sqlite`。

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
cp env/.env.prod.example env/.env.prod
uv run main.py run --env=prod
```

或 `python main.py run --env=prod`。库密码用环境变量 `DATABASE_PASSWORD`，不要写进会提交的文件。

打成镜像（Dockerfile 在 `docker/`）：

```bash
docker build --build-arg DB=mysql -f docker/Dockerfile -t fastapi-template .
docker run --rm -p 8000:8000 \
  -e DATABASE_TYPE=mysql \
  -e DATABASE_HOST=host.docker.internal \
  -e DATABASE_PASSWORD=secret \
  -e CORS_ORIGINS=https://your-frontend.example \
  fastapi-template
```

`DB` 必须是 `mysql`、`postgres` 或 `sqlite`，不传则构建失败，镜像里不会自带数据库驱动。镜像里 `ENVIRONMENT=prod`，入口是 `python main.py run`，不携带 `env/.env.prod`。库类型、地址、密码、跨域来源在 `docker run -e` 里给。

## 请求约定

- 控制器只做参数和 `SuccessResponse`，业务在 service，SQL 在 crud。
- 一个请求一个事务（`db_getter`）。成功时在响应状态行发出前提交，crud 只 `flush`。
- 删除是软删除（`is_deleted`）。
- 错误用 `raise CustomException(msg=..., code=RET.NOT_FOUND.code)`，不要在业务里手写 HTTP 响应。

## 测试

```bash
uv sync --extra sqlite
uv run pytest
```
