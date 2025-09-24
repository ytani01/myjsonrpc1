import click
import uvicorn
import inspect
from myjsonrpc1.server import app, ping_method, add_method
from myjsonrpc1.client import JsonRpcClient

methods = {"ping_method": ping_method, "add_method": add_method}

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
for method_name, method_func in methods.items():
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

            if method not in methods:
                print(f"未登録メソッド: {method}")
                continue

            sig = inspect.signature(methods[method])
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
