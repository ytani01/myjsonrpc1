The codebase has the following structure:

- `src/myjsonrpc1/`: Contains the main source code.
    - `__init__.py`: Package initialization.
    - `cli.py`: Defines the command-line interface.
    - `client.py`: Implements the JSON-RPC client.
    - `server.py`: Implements the JSON-RPC server.
    - `py.typed`: Indicates the package supports type hints.
    - `funcs/`: Directory for JSON-RPC functions.
        - `add.py`: Example function for addition.
        - `ping.py`: Example function for ping.
- `docs/`: Contains project documentation.
- `samples/`: Currently empty, likely for example usage.
- `tests/`: Currently empty, for unit and integration tests.
- `pyproject.toml`: Project metadata, dependencies, and build configuration.
- `uv.lock`: Dependency lock file managed by `uv`.
- `.python-version`: Specifies the Python version to be used (e.g., by `pyenv`).