import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class WahaApiError(RuntimeError):
    """Raised when a WAHA request or response is unsuccessful or invalid."""


class WahaClient:
    def __init__(self, base_url: str, api_key: str, timeout: float = 10.0) -> None:
        if not base_url.strip():
            raise ValueError("base_url must not be empty")
        if not api_key.strip():
            raise ValueError("api_key must not be empty")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def get_sessions(self) -> list[dict[str, Any]]:
        result = self._request("GET", "/api/sessions")
        if not isinstance(result, list) or not all(
            isinstance(session, dict) for session in result
        ):
            raise WahaApiError("GET /api/sessions returned an unexpected JSON shape")
        return result

    def start_session(self, session: str = "default") -> Any:
        if not session.strip():
            raise ValueError("session must not be empty")
        return self._request("POST", "/api/sessions/start", {"name": session})

    def send_text(self, chat_id: str, text: str, session: str = "default") -> dict[str, Any]:
        if not chat_id.strip():
            raise ValueError("chat_id must not be empty")
        if not text.strip():
            raise ValueError("text must not be empty")
        if not session.strip():
            raise ValueError("session must not be empty")

        result = self._request(
            "POST",
            "/api/sendText",
            {"session": session, "chatId": chat_id, "text": text},
        )
        if not isinstance(result, dict):
            raise WahaApiError("POST /api/sendText returned an unexpected JSON shape")
        return result

    def _request(
        self, method: str, path: str, payload: dict[str, str] | None = None
    ) -> Any:
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {
            "Accept": "application/json",
            "X-Api-Key": self.api_key,
        }
        if body is not None:
            headers["Content-Type"] = "application/json"

        request = Request(
            f"{self.base_url}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                status = response.status
                response_body = response.read()
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise WahaApiError(
                f"WAHA returned HTTP {error.code} for {method} {path}: {detail}"
            ) from error
        except URLError as error:
            raise WahaApiError(f"Could not reach WAHA at {self.base_url}: {error}") from error

        if not 200 <= status < 300:
            raise WahaApiError(f"WAHA returned HTTP {status} for {method} {path}")
        try:
            return json.loads(response_body)
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise WahaApiError(
                f"WAHA returned invalid JSON for {method} {path}"
            ) from error
