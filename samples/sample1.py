from myjsonrpc1.client import JsonRpcClient

URL = "http://localhost:8000/api"
DEBUG=False

client = JsonRpcClient(URL, debug=DEBUG)

print(client.call("ping"))
print(client.call("echo", instr="Hello, world!"))
print(client.call("add", x=2, y=3))
print(client.call("sub", x=2, y=3))

try:
    print(client.call("add", a=2, b=3))
except Exception as _e:
    print(f"{type(_e).__name__}: {_e}")

try:
    print(client.call("add", x=2, y=0.3))
except Exception as _e:
    print(f"{type(_e).__name__}: {_e}")
