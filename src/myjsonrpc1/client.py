import requests
from jsonrpcclient import parse, request
from jsonrpcclient.responses import Ok, Error
from typing import Union, Any, Iterable, cast, Optional

from pyclickutils import get_logger


class JsonRpcError(Exception):
    def __init__(self, message: str, code: Optional[int] = None, data: Any = None):
        super().__init__(message)
        self.code = code
        self.data = data


class JsonRpcClient:
    def __init__(self, server_url: str, debug):
        self.__dbg = debug
        self.__log = get_logger(__class__.__name__, self.__dbg)
        self.__log.debug("server_url=%a", server_url)

        self.server_url = server_url        

    def call(self, method: str, **params) -> Any:
        self.__log.debug("method=%a, params=%s", method, params)
        
        req = request(method, params=params)
        response_json = requests.post(self.server_url, json=req).json()
        self.__log.debug("response_json=%s", response_json)
        
        parsed_response: Union[Ok, Error, Iterable[Union[Ok, Error]]] = parse(
            response_json
        )
        self.__log.debug("parsed_response=%s", parsed_response)

        if isinstance(parsed_response, list):
            # Assuming single response in a list for now
            parsed_response = parsed_response[0]

        if isinstance(parsed_response, Ok):
            return parsed_response.result

        elif isinstance(parsed_response, Error):
            error_response = cast(Error, parsed_response)
            self.__log.debug("error_response=%s", error_response)

            self.__log.debug(
                "error_response.message=%s", error_response.message
            )
            self.__log.debug(
                "error_response.code=%s", error_response.code
            )
            self.__log.debug(
                "error_response.data=%s", error_response.data
            )
            self.__log.debug(
                "error_response..type=%s",
                error_response.data['errors'][0]['type']
            )
            self.__log.debug(
                "error_response..loc=%s",
                error_response.data['errors'][0]['loc']
            )
            self.__log.debug(
                "error_response..msg=%s",
                error_response.data['errors'][0]['msg']
            )
            self.__log.debug(
                "error_response..input=%s",
                error_response.data['errors'][0]['input']
            )

            raise JsonRpcError(
                f"{error_response.message}, "
                f"{error_response.code}, "
                f"{error_response.data['errors'][0]}"
            )
        else:
            raise JsonRpcError("Unknown JSON-RPC response error")
