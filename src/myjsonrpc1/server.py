from fastapi import FastAPI
from fastapi_jsonrpc import APIRouter # APIRouterをインポート

# メソッドをインポート
from myjsonrpc1.funcs.ping import ping
from myjsonrpc1.funcs.add import add

app = FastAPI(title="LAN JSON-RPC Server")
router = APIRouter(prefix="/api") # APIRouterを作成
api = router

async def ping_method() -> str:
    return await ping()

async def add_method(x: int, y: int = 0) -> int:
    return await add(x, y)

app.include_router(router)
