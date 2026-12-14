# fastapi-template

精简 FastAPI 骨架：配置、异步 SQLAlchemy、统一响应、业务异常、按域挂路由。

新功能复制 `app/modules/demo/item`，再在 `app/api/v1/routers.py` 的 `DOMAIN_CONTROLLERS` 登记。

## 目录

```
app/
  api/v1/routers.py       按域挂路由
  modules/demo/item/      示例：controller、service、crud、model、schema
  core/                   数据库、事务、异常、基类
  config/setting.py       读取 env/.env.{dev,prod}
main.py                   run / revision / upgrade
env/.env.dev              开发配置（入库）
env/.env.prod.example     生产配置模板
docker/Dockerfile
```

`env/.env.prod` 不入库、不进镜像。

## 启动

需要 Python 3.12+。

```bash
uv sync
uv run main.py run --env=dev
```

不用 uv：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python main.py run --env=dev
```

- 接口文档：http://127.0.0.1:8000/docs
- 健康检查：`GET /health`。未启用数据库时只表示进程正常；启用后会查库，库不通返回 503
- 示例接口：`/api/v1/demo/item`（启用数据库后才挂上）

开发读 `env/.env.dev`，默认只监听 `127.0.0.1`，跨域关闭。前端不同源时再写 `CORS_ORIGINS`（逗号分隔的实际地址）。

## 数据库

`DATABASE_TYPE` 留空时不连库，服务可以直接启动。启用时改成 `mysql`、`postgres` 或 `sqlite`，并安装同名驱动：

```bash
uv sync --extra mysql
# 或 postgres、sqlite
```

MySQL 默认 `localhost:3306`，库名 `app`，账号 `root`，库要先建好。换成 postgres 时把 `DATABASE_PORT` 改成 `5432`。sqlite 不需要单独的数据库服务。

启动时 Alembic 把库同步到最新迁移，SQL 按 `DATABASE_TYPE` 编译。改了模型后：

```bash
uv run main.py revision --env=dev
uv run main.py upgrade --env=dev
```

`revision` 可用 `--message`（或 `-m`）写说明，默认是「迁移脚本」。

## 生产与打包

本地用生产配置：

```bash
cp env/.env.prod.example env/.env.prod
uv run main.py run --env=prod
```

库密码用环境变量 `DATABASE_PASSWORD`，不要写进会提交的文件。

打成 wheel 和源码包，产物在 `dist/`。wheel 不含 `env/` 和 `main.py`。

```bash
uv build
```

或：

```bash
pip install build
python -m build
```

打成镜像（`DB` 必须是 `mysql`、`postgres` 或 `sqlite`，不传则构建失败，镜像里不会自带数据库驱动）：

```bash
docker build --build-arg DB=mysql -f docker/Dockerfile -t fastapi-template .
docker run --rm -p 8000:8000 \
  -e DATABASE_TYPE=mysql \
  -e DATABASE_HOST=host.docker.internal \
  -e DATABASE_PASSWORD=secret \
  -e CORS_ORIGINS=https://your-frontend.example \
  fastapi-template
```

镜像里 `ENVIRONMENT=prod`，入口是 `python main.py run`，不携带 `env/.env.prod`。库类型、地址、密码、跨域来源在 `docker run -e` 里给。

## 请求约定

- 控制器只做参数和 `SuccessResponse`，业务在 service，SQL 在 crud。
- 一个请求一个事务（`db_getter`）。成功时在响应发出前提交，crud 只 `flush`。
- 删除是软删除（`is_deleted`）。
- 错误用 `raise CustomException(msg=..., code=RET.NOT_FOUND.code)`，不要在业务里手写 HTTP 响应。

## 测试

```bash
uv sync --extra sqlite
uv run pytest
```
