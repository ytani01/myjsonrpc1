import requests  # type: ignore
from jsonrpcclient import parse, request
from jsonrpcclient.responses import Ok, Error
from typing import Union, Any, Iterable, cast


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
            error_obj = error_response.error  # type: ignore
            raise Exception(
                f"JSON-RPC Error: {error_obj.message} (Code: {error_obj.code})"
            )
        else:
            raise Exception("Unknown JSON-RPC response error")
