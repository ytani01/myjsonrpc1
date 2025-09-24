Here are some suggested commands for developing in this project:

**Running the Server:**
*   `cli server` (starts server on default host/port)
*   `cli server --host 0.0.0.0 --port 8000` (starts server on specified host/port)

**Running the Client:**
*   `cli client --server http://127.0.0.1:8000/api ping_method` (calls the ping method)
*   `cli client --server http://127.0.0.1:8000/api add_method 5 3` (calls the add method with arguments)
*   `cli client interactive` (starts interactive client mode)

**Development Commands:**
*   **Linting:** `ruff check .`
*   **Formatting:** `ruff format .`
*   **Type Checking:** `mypy .`

**Other:**
*   `git status`
*   `git add .`
*   `git commit -m "<message>"`