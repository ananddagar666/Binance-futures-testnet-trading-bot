#Binance Futures Testnet REST client.

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
from typing import Any
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


logger = logging.getLogger(__name__)


class BinanceClientError(Exception):

    """Base exception for Binance client failures."""


class BinanceConfigError(BinanceClientError):

    """Raised when required client configuration is missing."""


class BinanceAPIError(BinanceClientError):

    """Raised when Binance returns a non-success response."""

    def __init__(self, message: str, status_code: int | None = None, payload: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class BinanceFuturesClient:
    
    """Small signed REST client for Binance USD-M Futures Testnet."""

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        base_url: str | None = None,
        timeout: int = 10,
    ) -> None:
        load_env_file()
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        self.base_url = (base_url or os.getenv("BINANCE_BASE_URL") or "https://testnet.binancefuture.com").rstrip("/")
        self.timeout = timeout

        if not self.api_key or not self.api_secret:
            raise BinanceConfigError(
                "Missing Binance credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
            )

    def _sign_params(self, params: dict[str, Any]) -> dict[str, Any]:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return {**params, "signature": signature}

    def _request(self, method: str, path: str, params: dict[str, Any]) -> dict[str, Any]:
        signed_params = self._sign_params(params)
        url = f"{self.base_url}{path}?{urlencode(signed_params, doseq=True)}"
        headers = {"X-MBX-APIKEY": self.api_key}
        safe_params = {key: value for key, value in signed_params.items() if key != "signature"}

        logger.info("API request | method=%s url=%s params=%s", method, f"{self.base_url}{path}", safe_params)

        request = Request(url=url, headers=headers, method=method, data=b"" if method == "POST" else None)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                status_code = response.status
                response_text = response.read().decode("utf-8")
        except HTTPError as exc:
            status_code = exc.code
            response_text = exc.read().decode("utf-8")
        except URLError as exc:
            logger.exception("Network error while calling Binance API")
            raise BinanceClientError(f"Network error while calling Binance API: {exc}") from exc

        try:
            payload = json.loads(response_text)
        except json.JSONDecodeError:
            payload = {"raw_response": response_text}

        logger.info(
            "API response | status_code=%s payload=%s",
            status_code,
            payload,
        )

        if status_code >= 400:
            message = payload.get("msg", "Binance API request failed") if isinstance(payload, dict) else str(payload)
            logger.error("Binance API error | status_code=%s payload=%s", status_code, payload)
            raise BinanceAPIError(message, status_code=status_code, payload=payload)

        return payload

    def get_server_time(self) -> int:
        """Return Binance server time in milliseconds."""
        url = f"{self.base_url}/fapi/v1/time"
        logger.info("API request | method=GET url=%s params={}", url)

        request = Request(url=url, method="GET")
        try:
            with urlopen(request, timeout=self.timeout) as response:
                response_text = response.read().decode("utf-8")
        except URLError as exc:
            logger.exception("Network error while fetching Binance server time")
            raise BinanceClientError(f"Network error while fetching Binance server time: {exc}") from exc

        try:
            payload = json.loads(response_text)
        except json.JSONDecodeError as exc:
            raise BinanceClientError("Could not parse Binance server time response.") from exc

        logger.info("API response | status_code=200 payload=%s", payload)
        return int(payload["serverTime"])

    def place_order(self, params: dict[str, Any]) -> dict[str, Any]:
        order_params = {
            **params,
            "timestamp": self.get_server_time(),
            "recvWindow": 60000,
            "newOrderRespType": "RESULT",
        }
        return self._request("POST", "/fapi/v1/order", order_params)


def load_env_file(path: str = ".env") -> None:
    """Load simple KEY=VALUE pairs from a local .env file if one exists."""
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
