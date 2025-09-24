from fastapi_jsonrpc import Entrypoint, EntrypointRoute, API # APIRouterをインポート

# メソッドをインポート

app = API(title="LAN JSON-RPC Server")
router = Entrypoint("/api") # APIRouterを作成
api = router

@router.method()
async def ping_method() -> str:
    from myjsonrpc1.funcs.ping import ping
    return await ping()

@router.method()
async def add_method(x: int, y: int = 0) -> int:
    from myjsonrpc1.funcs.add import add
    return await add(x, y)

app.bind_entrypoint(router)
