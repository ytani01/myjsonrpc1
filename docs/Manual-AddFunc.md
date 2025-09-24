# 新しいサーバー関数の追加手順

## 概要
このドキュメントでは、`myjsonrpc1`プロジェクトに新しいJSON-RPCサーバー関数を追加する手順を説明します。以前のリファクタリングにより、新しい関数を追加する際のサーバーとCLIの変更が自動化されています。

## 手順

### 1. `src/myjsonrpc1/funcs/` ディレクトリに関数ファイルを作成する
新しいJSON-RPC関数は、`src/myjsonrpc1/funcs/` ディレクトリ内にPythonファイルとして作成します。ファイル名は、追加したい関数の名前に合わせてください（例: `subtract.py`）。

**例: `src/myjsonrpc1/funcs/subtract.py`**
```python
async def subtract(x: int, y: int) -> int:
    """2つの数値を減算して返します。"""
    return x - y
```
- 関数は`async`で定義してください。
- 型ヒントを適切に記述してください。これはCLIの引数解析に利用されます。
- ドキュメント文字列（docstring）を記述してください。これはCLIのヘルプテキストに利用されます。

### 2. サーバーとCLIの自動検出
`src/myjsonrpc1/server.py`と`src/myjsonrpc1/cli.py`は、`src/myjsonrpc1/funcs/`ディレクトリ内の新しい関数を自動的に検出して登録します。したがって、これらのファイルを直接変更する必要はありません。

### 3. 動作確認

#### サーバーの起動
新しい関数を追加した後、サーバーを起動します。
```bash
python -m myjsonrpc1.cli server
```

#### CLIクライアントからの呼び出し
CLIクライアントから新しい関数を呼び出すことができます。
```bash
python -m myjsonrpc1.cli client subtract --x 10 --y 5
```
または、インタラクティブモードで呼び出すことも可能です。
```bash
python -m myjsonrpc1.cli client interactive
> subtract:x=10,y=5
```

### 4. コードの検証
変更が正しく機能していることを確認するために、以下のコマンドを実行してください。
```bash
ruff check .
rwff format .
mypy src/
```