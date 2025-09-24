import importlib
from pathlib import Path

from fastapi_jsonrpc import Entrypoint, API  # APIRouterをインポート

from pyclickutils import get_logger


__log = get_logger(__name__)


app = API(title="LAN JSON-RPC Server")
router = Entrypoint("/api")  # APIRouterを作成

# メソッドを動的にインポートして登録
funcs_dir = Path(__file__).parent / "funcs"
__log.info(f"funcs_dir={funcs_dir}")

for f in funcs_dir.glob("*.py"):
    if f.name == "__init__.py":
        continue

    module_name = f.stem
    module = importlib.import_module(f"myjsonrpc1.funcs.{module_name}")
    __log.info(f"module={module}")

    for name in dir(module):
        obj = getattr(module, name)
        if callable(obj) and not name.startswith("__"):
            __log.info(f"  name={name}")

            # FastAPI-JSONRPCのメソッドとして登録
            router.method()(obj)

app.bind_entrypoint(router)
