import requests
from jsonrpcclient import parse, request
from jsonrpcclient.responses import Ok, Error
from typing import Union, Any, Iterable, cast, Optional


class JsonRpcError(Exception):
    def __init__(self, message: str, code: Optional[int] = None, data: Any = None):
        super().__init__(message)
        self.code = code
        self.data = data


class JsonRpcClient:
    def __init__(self, server_url: str):
        self.server_url = server_url

    def call(self, method: str, **params) -> Any:
        req = request(method, params=params)
        response_json = requests.post(self.server_url, json=req).json()
        parsed_response: Union[Ok, Error, Iterable[Union[Ok, Error]]] = parse(
            response_json
        )

        if isinstance(parsed_response, list):
            # Assuming single response in a list for now
            parsed_response = parsed_response[0]

        if isinstance(parsed_response, Ok):
            return parsed_response.result
        elif isinstance(parsed_response, Error):
            error_response = cast(Error, parsed_response)
            raise JsonRpcError(
                error_response.message,
                code=error_response.code,
                data=error_response.data,
            )
        else:
            raise JsonRpcError("Unknown JSON-RPC response error")
