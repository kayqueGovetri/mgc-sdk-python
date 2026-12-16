import asyncio
from contextlib import contextmanager
from contextvars import ContextVar
from importlib.metadata import PackageNotFoundError, version
from typing import Any

import httpx

from .auth import AuthProvider
from .config import ClientConfig
from .exceptions import HTTPError, RetryError


def get_package_version() -> str:
    """Return the installed SDK package version or a fallback value."""
    try:
        return version("mgc-sdk-python")
    except PackageNotFoundError:
        return "0.0.0"


class Transport:
    """Asynchronous HTTP transport used by SDK resources."""

    def __init__(
        self,
        *,
        auth: AuthProvider,
        config: ClientConfig,
    ):
        """Create a transport with authentication and client configuration.

        Args:
            auth: Authentication provider used to build request headers.
            config: SDK configuration used for region and timeout settings.
        """
        self._auth = auth
        self._config = config
        self._scope = ContextVar("mgc_request_scope", default={})

        self._client = httpx.AsyncClient(
            base_url=self._build_base_url(),
            timeout=config.timeout,
            headers=self._build_headers(),
        )

    def _build_base_url(self) -> str:
        """Build the regional Magalu Cloud API base URL."""
        return f"{self._config.base_url.rstrip('/')}/{self._config.region}"

    def _build_headers(self) -> dict[str, str]:
        """Build default JSON, user agent, and authentication headers."""
        return {
            "Accept": "application/json",
            "User-Agent": f"mgc-python/{get_package_version()}",
            **self._auth.get_access_token(),
        }

    async def request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> Any:
        """Send an HTTP request and return the parsed API response.

        Args:
            method: HTTP method to use for the request.
            path: API path appended to the configured base URL.
            **kwargs: Additional arguments forwarded to `httpx.AsyncClient.request`.

        Returns:
            Parsed JSON response, text response, or `None` for `204 No Content`.

        Raises:
            HTTPError: If the API rejects the request without a retryable status.
            RetryError: If all attempts fail with a network error, 429, or 5xx.
        """

        global_ = kwargs.pop("global_", False)
        scope = self._scope.get()
        project_id = kwargs.pop("project_id", None) or scope.get("project_id")
        request_id = kwargs.pop("request_id", None) or scope.get("request_id")
        headers = dict(kwargs.pop("headers", {}))
        if project_id:
            headers["X-Project-Id"] = project_id
        if request_id:
            headers["X-Request-ID"] = request_id
        if headers:
            kwargs["headers"] = headers
        base_url = self._config.global_base_url.rstrip("/") if global_ else str(self._client.base_url).rstrip("/")
        url = f"{base_url}/{path.lstrip('/')}"
        attempts = max(1, self._config.max_attempts)
        for attempt in range(attempts):
            if attempt:
                delay = min(
                    self._config.retry_initial_interval * self._config.retry_backoff_factor ** (attempt - 1),
                    self._config.retry_max_interval,
                )
                await asyncio.sleep(delay)
            try:
                response = await self._client.request(method=method, url=url, **kwargs)
            except httpx.RequestError as error:
                last_error = error
                continue
            if response.status_code >= 500 or response.status_code == 429:
                last_error = HTTPError(response.status_code, response.text, response.headers.get("X-Request-ID"))
                continue
            if not 200 <= response.status_code < 300:
                raise HTTPError(response.status_code, response.text, response.headers.get("X-Request-ID"))
            if response.status_code == 204:
                return None
            if "application/json" in response.headers.get("content-type", ""):
                result = response.json()
                if result is None:
                    raise ValueError("response body is null")
                return result
            if not response.text:
                return None
            return response.text
        raise RetryError(attempts, last_error) from last_error

    @contextmanager
    def request_scope(self, *, project_id: str | None = None, request_id: str | None = None):
        """Apply project and request IDs to requests in the current task."""
        current = self._scope.get()
        overrides = {"project_id": project_id, "request_id": request_id}
        token = self._scope.set({**current, **{key: value for key, value in overrides.items() if value is not None}})
        try:
            yield
        finally:
            self._scope.reset(token)

    async def get(
        self,
        path: str,
        **kwargs,
    ):
        """Send a GET request to the API path."""
        return await self.request(
            "GET",
            path,
            **kwargs,
        )

    async def post(
        self,
        path: str,
        **kwargs,
    ):
        """Send a POST request to the API path."""
        return await self.request(
            "POST",
            path,
            **kwargs,
        )

    async def put(
        self,
        path: str,
        **kwargs,
    ):
        """Send a PUT request to the API path."""
        return await self.request(
            "PUT",
            path,
            **kwargs,
        )

    async def patch(
        self,
        path: str,
        **kwargs,
    ):
        """Send a PATCH request to the API path."""
        return await self.request(
            "PATCH",
            path,
            **kwargs,
        )

    async def delete(
        self,
        path: str,
        **kwargs,
    ):
        """Send a DELETE request to the API path."""
        return await self.request(
            "DELETE",
            path,
            **kwargs,
        )

    async def close(self):
        """Close the underlying asynchronous HTTP client."""
        await self._client.aclose()
