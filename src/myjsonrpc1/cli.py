import click
import uvicorn
import inspect
from myjsonrpc1.server import app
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

# CLI サブコマンド手動生成
@client.command(name="ping_method", help="サーバーの疎通確認")
@click.pass_context
def ping_method_cmd(ctx):
    client_instance = ctx.obj["client"]
    result = client_instance.call("ping_method")
    print(result)

@client.command(name="add_method", help="2つの数値を加算して返します。yは省略可能でデフォルト0")
@click.pass_context
@click.argument("x", type=int)
@click.argument("y", type=int, default=0)
def add_method_cmd(ctx, x, y):
    client_instance = ctx.obj["client"]
    result = client_instance.call("add_method", x=x, y=y)
    print(result)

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

            # For manual mode, we need to know the methods explicitly
            # This part will need to be updated if we want dynamic methods again
            if method == "ping_method":
                result = client_instance.call("ping_method")
            elif method == "add_method":
                # Assuming args are integers
                x = int(args[0]) if args else 0
                y = int(args[1]) if len(args) > 1 else 0
                result = client_instance.call("add_method", x=x, y=y)
            else:
                print(f"未登録メソッド: {method}")
                continue

            print("=>", result)
        except Exception as e:
            print("Error:", e)
