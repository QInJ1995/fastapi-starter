import os
import sys

import uvicorn


def resolve_env(argv: list[str], default: str = "dev") -> str:
    args = argv[1:]
    if not args or args[0] != "run":
        raise SystemExit("用法: python main.py run --env=dev")
    env = default
    i = 1
    while i < len(args):
        arg = args[i]
        if arg.startswith("--env="):
            env = arg.split("=", 1)[1]
        elif arg == "--env":
            i += 1
            if i >= len(args):
                raise SystemExit("缺少 --env 的值")
            env = args[i]
        i += 1
    if env not in ("dev", "prod"):
        raise SystemExit("env 只能是 dev 或 prod")
    return env


def main() -> None:
    os.environ["ENVIRONMENT"] = resolve_env(sys.argv, os.getenv("ENVIRONMENT", "dev"))
    from app.config.setting import settings

    uvicorn.run(
        "app:create_app",
        factory=True,
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )


if __name__ == "__main__":
    main()
