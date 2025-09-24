## myjsonrpc1 パッケージ ドキュメントとサンプルコード（メソッドごとに分割 + インタラクティブCLI）

このファイルには、JSON-RPCサーバーとクライアントをまとめたライブラリのソースコードとMarkdown形式の説明が含まれています。メソッドごとにソースコードを独立させ、CLIにインタラクティブモードを追加しています。

---

# myjsonrpc1

LAN向けシンプルJSON-RPCライブラリ
- FastAPI + uvicorn 非同期サーバー
- jsonrpcclient 同期クライアント
- CLIサブコマンド自動生成 + docstringヘルプ反映
- メソッドごとに独立したファイル管理
- インタラクティブCLIモード対応
- ライブラリとしても他のプログラムから利用可能

---

## プロジェクト構成

```
myjsonrpc1/
 ├─ README.md
 ├─ pyproject.toml
 └─ src/
     └─ myjsonrpc1/
         ├─ __init__.py
         ├─ server.py          # FastAPI + JSON-RPCルーター設定
         ├─ client.py          # jsonrpcclient 同期クライアント
         ├─ cli.py             # CLI (通常 + インタラクティブ)
         └─ funcs/             # 個別メソッド
             ├─ __init__.py
             ├─ ping.py        # pingメソッド
             └─ add.py         # addメソッド
```

---

## pyproject.toml 完全サンプル

```toml
[project]
name = "myjsonrpc1"
version = "0.1.0"
description = "LAN向けシンプルJSON-RPCサーバー・クライアントパッケージ"
authors = [
    { name = "Your Name", email = "you@example.com" }
]
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "fastapi",
    "uvicorn",
    "fastapi-jsonrpc",
    "click",
    "jsonrpcclient"
]

[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[tool.uv.scripts]
cli = "myjsonrpc1.cli:cli"  # server / client サブコマンドを統合して実行可能にする
```

---

## funcs/ping.py

```python
async def ping() -> str:
    """サーバーの疎通確認"""
    return "pong"
```

## funcs/add.py

```python
async def add(x: int, y: int = 0) -> int:
    """2つの数値を加算して返します。yは省略可能でデフォルト0"""
    return x + y
```

---

## server.py

```python
from fastapi import FastAPI
from fastapi_jsonrpc import API

# メソッドをインポート
from myjsonrpc1.funcs.ping import ping
from myjsonrpc1.funcs.add import add

app = FastAPI(title="LAN JSON-RPC Server")
api = API()

# メソッド登録
api.method(ping)
api.method(add)

app.include_router(api.router, prefix="/api")
```

---

## client.py

```python
from jsonrpcclient import request, parse

class JsonRpcClient:
    def __init__(self, server_url: str):
        self.server_url = server_url

    def call(self, method: str, **params):
        response = request(self.server_url, method, **params)
        return parse(response).result
```

---

## cli.py

```python
import click
import uvicorn
import inspect
from myjsonrpc1.server import app, api
from myjsonrpc1.client import JsonRpcClient

@click.group()
def cli():
    """JSON-RPC サーバー・クライアント共通 CLI"""
    pass

@cli.command()
@click.option("--host", default="0.0.0.0")
@click.option("--port", default=8000)
def server(host, port):
    """非同期JSON-RPCサーバーを起動"""
    uvicorn.run(app, host=host, port=port)

@cli.group()
@click.option("--server", default="http://127.0.0.1:8000/api")
@click.pass_context
def client(ctx, server):
    """JSON-RPCクライアント"""
    ctx.ensure_object(dict)
    ctx.obj["client"] = JsonRpcClient(server)

# CLI サブコマンド自動生成
for method_name, method_func in api.methods.items():
    sig = inspect.signature(method_func)
    doc = inspect.getdoc(method_func) or ""

    def make_command(method_name, sig, doc):
        @client.command(name=method_name, help=doc)
        @click.pass_context
        @click.argument("args", nargs=-1)
        def cmd(ctx, args):
            client_instance = ctx.obj["client"]
            params = []

            for i, (name, param) in enumerate(sig.parameters.items()):
                try:
                    val = args[i]
                except IndexError:
                    if param.default is not inspect.Parameter.empty:
                        val = param.default
                    else:
                        raise click.BadParameter(f"Missing required argument '{name}'")
                if param.annotation is not inspect.Parameter.empty:
                    val = param.annotation(val)
                params.append(val)

            kwargs = {name: params[i] for i, name in enumerate(sig.parameters.keys())}
            result = client_instance.call(method_name, **kwargs)
            print(result)

        return cmd

    make_command(method_name, sig, doc)

# インタラクティブモード
@client.command(name="interactive", help="インタラクティブモードでJSON-RPC呼び出し")
@click.pass_context
def interactive(ctx):
    """ユーザーが 'method:arg1,arg2' の形式で入力"""
    client_instance = ctx.obj["client"]
    print("インタラクティブモード開始。終了するには 'exit' と入力")
    while True:
        try:
            line = input("> ").strip()
            if line.lower() in ("exit", "quit"):
                break
            if ":" not in line:
                print("形式: method:arg1,arg2,...")
                continue
            method, argstr = line.split(":", 1)
            args = [s.strip() for s in argstr.split(",")] if argstr else []

            if method not in api.methods:
                print(f"未登録メソッド: {method}")
                continue

            sig = inspect.signature(api.methods[method])
            params = []
            for i, (name, param) in enumerate(sig.parameters.items()):
                try:
                    val = args[i]
                except IndexError:
                    if param.default is not inspect.Parameter.empty:
                        val = param.default
                    else:
                        print(f"引数 {name} が不足しています")
                        break
                if param.annotation is not inspect.Parameter.empty:
                    val = param.annotation(val)
                params.append(val)

            kwargs = {name: params[i] for i, name in enumerate(sig.parameters.keys())}
            result = client_instance.call(method, **kwargs)
            print("=>", result)
        except Exception as e:
            print("Error:", e)
```

---

## CLI 使用例

```bash
uv run cli server --host 0.0.0.0 --port 8000
uv run cli client ping
uv run cli client add 5 7
uv run cli client interactive
# インタラクティブ例:
# > ping
# => pong
# > add:3,4
# => 7
# > exit
```

## ライブラリとしての利用例

```python
from myjsonrpc1.client import JsonRpcClient

client = JsonRpcClient("http://127.0.0.1:8000/api")
print(client.call("ping"))
print(client.call("add", x=10, y=20))
```

### 特徴
- メソッドごとに独立したファイル管理
- サーバー側メソッド追加で CLI サブコマンド自動生成
- 引数の型変換・省略値対応
- docstring を自動で CLI ヘルプに反映
- インタラクティブモード対応
- クライアントはライ

