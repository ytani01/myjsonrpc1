import click
import uvicorn
import inspect
import importlib
from pathlib import Path

from myjsonrpc1.client import JsonRpcClient
from myjsonrpc1.server import app


@click.group()
def cli():
    """JSON-RPC サーバー・クライアント共通 CLI"""
    pass


@cli.command()
@click.option("--host", default="0.0.0.0", show_default=True)
@click.option("--port", default=8000, show_default=True)
@click.option("--reload/--no-reload", default=True, show_default=True)
def server(host, port, reload):
    """非同期JSON-RPCサーバーを起動"""
    hostname = host
    if hostname == "0.0.0.0":
        hostname = "localhost"
    print(f"API docs .. http://{hostname}:{port}/docs/")

    uvicorn.run("myjsonrpc1.server:app", host=host, port=port, reload=reload)


@cli.group()
@click.option("--server", default="http://127.0.0.1:8000/api")
@click.pass_context
def client(ctx, server):
    """JSON-RPCクライアント"""
    ctx.ensure_object(dict)
    ctx.obj["client"] = JsonRpcClient(server)


# メソッド情報を取得するヘルパー関数
def get_method_details():
    methods = {}
    funcs_dir = Path(__file__).parent / "funcs"

    for f in funcs_dir.glob("*.py"):
        if f.name == "__init__.py":
            continue

        module_name = f.stem
        module = importlib.import_module(f"myjsonrpc1.funcs.{module_name}")

        for name in dir(module):
            obj = getattr(module, name)
            if callable(obj) and not name.startswith("__"):
                sig = inspect.signature(obj)
                params = []

                for param_name, param in sig.parameters.items():
                    if param_name == "self":  # Skip 'self' for methods
                        continue

                    param_info = {"name": param_name}
                    if param.kind == inspect.Parameter.POSITIONAL_OR_KEYWORD:
                        if param.default is not inspect.Parameter.empty:
                            param_info["default"] = param.default
                        if param.annotation is not inspect.Parameter.empty:
                            param_info["type"] = param.annotation.__name__
                    params.append(param_info)
                methods[name] = {
                    "func": obj,
                    "params": params,
                    "help": inspect.getdoc(obj) or f"{name} method",
                }
    return methods


# 動的にCLIコマンドを生成
method_details = get_method_details()

def create_dynamic_command(name, func, params, help_text):
    @click.pass_context
    def dynamic_command(ctx, **kwargs):
        client_instance = ctx.obj["client"]
        result = client_instance.call(name, **kwargs)
        print(result, flush=True)

    _params = []
    # Positional arguments first
    for param in params:
        if "default" not in param:
            _params.append(click.Argument(
                [param["name"]],
                type=eval(param["type"]) if "type" in param else str,
            ))
    # Then options
    for param in params:
        if "default" in param:
            _params.append(click.Option(
                [f"--{param['name']}"],
                default=param["default"],
                type=eval(param["type"]) if "type" in param else str,
                help=(
                    f"{param['name']} "
                    f"({param.get('type', 'str')}, "
                    f"default: {param['default']})"
                )
            ))
    
    return click.Command(
        name, callback=dynamic_command, params=_params, help=help_text
    )

for method_name, details in method_details.items():
    # Register the command with the client group
    client.add_command(
        create_dynamic_command(
            method_name, details["func"], details["params"], details["help"]
        )
    )


# インタラクティブモード
@client.command(
    name="interactive", help="インタラクティブモードでJSON-RPC呼び出し"
)
@click.pass_context
def interactive(ctx):
    client_instance = ctx.obj["client"]
    print(
        "インタラクティブモード開始。終了するには 'exit' と入力", flush=True
    )
    while True:
        try:
            line = input("> ").strip()
            if line.lower() in ("exit", "quit"):
                break
            if ":" not in line:
                print("形式: method:arg1=val1,arg2=val2,...", flush=True)
                continue

            method_name, arg_str = line.split(":", 1)
            method_name = method_name.strip()

            if method_name not in method_details:
                print(f"未登録メソッド: {method_name}", flush=True)
                continue

            args_dict = {}
            if arg_str:
                for arg_pair in arg_str.split(","):
                    if "=" in arg_pair:
                        key, value = arg_pair.split("=", 1)
                        args_dict[key.strip()] = value.strip()
                    else:
                        print(
                            "引数の形式が不正です。"
                            "arg=val の形式を使用してください。"
                            , flush=True
                        )
                        break
                else:  # Only if loop completed without break
                    result = client_instance.call(method_name, **args_dict)
                    print("=>", result, flush=True)
                    continue
            else:
                result = client_instance.call(method_name)
                print("=>", result, flush=True)
                continue

        except Exception as e:
            print("Error:", e, flush=True)
