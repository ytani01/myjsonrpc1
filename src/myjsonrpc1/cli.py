import click
import uvicorn
import inspect
from myjsonrpc1.server import app
from myjsonrpc1.client import JsonRpcClient

import importlib
import os
from pathlib import Path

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

# 動的CLIサブコマンド生成とインタラクティブモードの改善をここに実装
