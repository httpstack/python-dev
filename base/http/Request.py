import os
from urllib.parse import parse_qs
from base.logging.Logger import Logger
from typing import Dict, List, Any, Optional
import requests
import asyncio
from os import environ as _Environ



async def fetch():
    pass

class Request:
    def __init__(self, environ: dict = {}) -> None:
        
        self.log = Logger(level="INFO", file="/usr/lib/cgi-bin/app/logs/app.log")

        # If the environ is provided, use it to override os.environ
        _Environ.update(environ)
        
        self._method = _Environ.get("REQUEST_METHOD", "GET")
        _Environ.update({"REQUEST_METHOD": self._method})
        raw_uri = _Environ.get("REQUEST_URI", "/")
        # Remove leading /cgi-bin if present and normalize to start with '/'
        uri = raw_uri
        if uri.startswith("/cgi-bin"):
            uri = uri[len("/cgi-bin"):]
            if not uri:
                uri = "/"
            elif not uri.startswith("/"):
                uri = "/" + uri
        self._uri: str = uri

        self._query_params: dict[str, str] = self._parse_query(
            _Environ.get("QUERY_STRING", "")
        )

        self._path_params: dict[str, str] = {}
        self._params: dict[str, str] = {}

        self._body: str = self._read_body(dict(_Environ))
        self._headers: dict[str, str] = self._extract_headers(dict(_Environ))

    # ---------- Internals ----------

    def _parse_query(self, query: str) -> dict[str, str]:
        parsed = parse_qs(query, keep_blank_values=True)
        return {k: v[0] for k, v in parsed.items()}

    def _read_body(self, environ: dict) -> str:
        stream = environ.get("wsgi.input")
        if not stream:
            return ""
        try:
            return stream.read().decode("utf-8")
        except Exception:
            return ""

    def _extract_headers(self, environ: dict) -> dict[str, str]:
        headers = {}
        for key, value in environ.items():
            if key.startswith("HTTP_"):
                headers[key[5:].replace("_", "-").lower()] = value
        return headers

    # ---------- Routing API ----------

    def set_path_params(self, params: dict[str, str]) -> None:
        self._path_params = params
        self._rebuild_params()

    def set_query_params(self, params: dict[str, str]) -> None:
        self._query_params = params
        self._rebuild_params()

    def _rebuild_params(self) -> None:
        # path params override query params
        self._params = {**self._query_params, **self._path_params}

    # ---------- Accessors ----------

    def get_params(self) -> dict[str, str]:
        return self._params

    def get_param(self, key: str) -> str | None:
        return self._params.get(key)

    def get_query_params(self) -> dict[str, str]:
        return self._query_params

    def get_path_params(self) -> dict[str, str]:
        return self._path_params

    def get_method(self) -> str:
        return self._method

    def get_uri(self) -> str:
        return self._uri

    def get_body(self) -> str:
        return self._body

    def get_headers(self) -> dict[str, str]:
        return self._headers

    def get_header(self, name: str) -> str | None:
        return self._headers.get(name.lower())

    def get_sub_routes(self) -> list[str]:
        parts = self._uri.strip("/").split("/")
        return parts[1:] if len(parts) > 1 else []
