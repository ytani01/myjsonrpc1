import click
import uvicorn
import inspect
import importlib
from pathlib import Path

from . import __version__
from myjsonrpc1.client import JsonRpcClient
# from myjsonrpc1.server import app

from pyclickutils import click_common_opts, get_logger


@click.group(invoke_without_command=True)
@click_common_opts(click, __version__)
def cli(ctx, debug):
    """JSON-RPC サーバー・クライアント共通 CLI"""

    __log = get_logger(__name__, debug)
    __log.debug("command name=%a", ctx.command.name)

    if ctx.invoked_subcommand:
        __log.debug("subcommand=%a", ctx.invoked_subcommand)
    else:
        click.echo(ctx.get_help())


@cli.command()
@click.option("--host", default="0.0.0.0", show_default=True)
@click.option("--port", default=8000, show_default=True)
@click.option("--reload/--no-reload", default=True, show_default=True)
@click_common_opts(click, __version__)
def server(ctx, host, port, reload, debug):
    """非同期JSON-RPCサーバーを起動"""

    __log = get_logger(__name__, debug)
    __log.debug("command name=%a", ctx.command.name)\

    hostname = host
    if hostname == "0.0.0.0":
        hostname = "localhost"
    __log.debug("API docs-> http://%s:%s/docs/", hostname, port)

    uvicorn.run("myjsonrpc1.server:app", host=host, port=port, reload=reload)


@cli.group(invoke_without_command=True)
@click.option("--server", default="http://127.0.0.1:8000/api")
@click_common_opts(click, __version__)
def client(ctx, server, debug):
    """JSON-RPCクライアント"""

    __log = get_logger(__name__, debug)
    __log.debug("command name=%a", ctx.command.name)

    ctx.ensure_object(dict)
    ctx.obj["client"] = JsonRpcClient(server, debug=debug)

    if ctx.invoked_subcommand:
        __log.debug("subcommand=%a", ctx.invoked_subcommand)
    else:
        click.echo(ctx.get_help())    


def get_method_details():
    """メソッド情報を取得するヘルパー関数"""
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
    """Create CLI commands dynamically."""
    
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
    """Register the command with the client group."""

    client.add_command(
        create_dynamic_command(
            method_name, details["func"], details["params"], details["help"]
        )
    )


@client.command()
@click_common_opts(click, __version__)
def interactive(ctx, debug):
    """Interactive mode."""

    __log = get_logger(__name__, debug)
    __log.debug("command name=%a", ctx.command.name)
    
    client_instance = ctx.obj["client"]
    click.echo(click.style(
        "Interactive mode. 'exit' or 'quit' or Ctrl-D(EOF) for quit.",
        fg="yellow"
    ))
    while True:
        try:
            line = input("> ").strip()
            if line.lower() in ("exit", "quit"):
                break
            if ":" not in line:
                click.echo(click.style(
                    "format: method:arg1=val1,arg2=val2,...",
                    fg="red"
                ))
                continue

            method_name, arg_str = line.split(":", 1)
            method_name = method_name.strip()

            if method_name not in method_details:
                click.echo(click.style(
                    f"Unkown method: {method_name}",
                    fg="red"
                ))
                continue

            args_dict = {}
            if arg_str:
                for arg_pair in arg_str.split(","):
                    if "=" in arg_pair:
                        key, value = arg_pair.split("=", 1)
                        args_dict[key.strip()] = value.strip()
                    else:
                        click.echo(click.style(
                            "引数の形式が不正です。"
                            "arg=val の形式を使用してください。",
                            fg="red"
                        ))
                        break
                else:  # Only if loop completed without break
                    result = client_instance.call(method_name, **args_dict)
                    click.echo(click.style(f"=> {result}", fg="green"))
                    continue
            else:
                result = client_instance.call(method_name)
                click.echo(click.style(f"=> {result}", fg="green"))
                continue

        except EOFError:
            click.echo(click.style("EOF"))
            break

        except Exception as _e:
            __log.error("%s: %s", type(_e).__name__, _e)
