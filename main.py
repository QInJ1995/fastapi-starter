import os
import sys

import uvicorn

_RESET = "\033[0m"
_CYAN = "\033[96m"
_GOLD = "\033[93m"
_GREEN = "\033[92m"
_RED = "\033[1;91m"
_MAGENTA = "\033[95m"

_BANNER = r"""
////////////////////////////////////////////////////////////////////
//                          _ooOoo_                               //
//                         o8888888o                              //
//                         88" . "88                              //
//                         (| ^_^ |)                              //
//                         O\  =  /O                              //
//                      ____/`---'\____                           //
//                    .'  \\|     |//  `.                         //
//                   /  \\|||  :  |||//  \                        //
//                  /  _||||| -:- |||||-  \                       //
//                  |   | \\\  -  /// |   |                       //
//                  | \_|  ''\---/''  |   |                       //
//                  \  .-\__  `-`  ___/-. /                       //
//                ___`. .'  /--.--\  `. . ___                     //
//              ."" '<  `.___\_<|>_/___.'  >'"".                  //
//            | | :  `- \`.;`\ _ /`;.`/ - ` : | |                 //
//            \  \ `-.   \_ __\ /__ _/   .-` /  /                 //
//      ========`-.____`-.___\_____/___.-`____.-'========         //
//                           `=---='                              //
//      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^        //
//             佛祖保佑       永不宕机      永无BUG               //
////////////////////////////////////////////////////////////////////
""".strip("\n")


def _print_banner() -> None:
    color = sys.stdout.isatty()
    for line in _BANNER.splitlines():
        if not color or set(line) <= {"/"}:
            print(f"{_CYAN}{line}{_RESET}" if color else line)
            continue
        if "佛祖保佑" in line:
            body = _RED
        elif line.count("^") > 10:
            body = _MAGENTA
        elif "========" in line:
            body = _GREEN
        else:
            body = _GOLD
        if line.startswith("//") and line.endswith("//"):
            print(f"{_CYAN}//{body}{line[2:-2]}{_RESET}{_CYAN}//{_RESET}")
        else:
            print(f"{body}{line}{_RESET}")


def parse_cli(argv: list[str], default: str = "dev") -> tuple[str, str, str]:
    args = argv[1:]
    if not args or args[0] not in ("run", "revision", "upgrade"):
        raise SystemExit("用法: python main.py run|revision|upgrade --env=dev")
    command = args[0]
    env = default
    message = "迁移脚本"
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
        elif arg.startswith("--message="):
            message = arg.split("=", 1)[1]
        elif arg in ("--message", "-m"):
            i += 1
            if i >= len(args):
                raise SystemExit("缺少 --message 的值")
            message = args[i]
        else:
            raise SystemExit(f"无法识别的参数: {arg}")
        i += 1
    if env not in ("dev", "prod"):
        raise SystemExit("env 只能是 dev 或 prod")
    return command, env, message


def resolve_env(argv: list[str], default: str = "dev") -> str:
    return parse_cli(argv, default)[1]


def main() -> None:
    command, env, message = parse_cli(sys.argv, os.getenv("ENVIRONMENT", "dev"))
    os.environ["ENVIRONMENT"] = env
    from app.config.setting import settings

    if command == "run":
        _print_banner()
        uvicorn.run(
            "app:create_app",
            factory=True,
            host=settings.HOST,
            port=settings.PORT,
            reload=settings.DEBUG,
        )
        return
    if not settings.DATABASE_TYPE:
        raise SystemExit("DATABASE_TYPE 为空，无法迁移")
    if command == "upgrade":
        import asyncio

        from app.core.database import sync_schema

        asyncio.run(sync_schema())
        return

    from pathlib import Path

    from alembic import command as alembic_command

    from app.core.database import alembic_config

    versions = Path(__file__).resolve().parent / "app" / "alembic" / "versions"
    before = {path for path in versions.glob("*.py") if path.name != "__init__.py"}
    alembic_command.revision(alembic_config(), autogenerate=True, message=message)
    created = {path for path in versions.glob("*.py") if path.name != "__init__.py"} - before
    print("迁移脚本已生成" if created else "模型无变更，未生成迁移")


if __name__ == "__main__":
    main()
