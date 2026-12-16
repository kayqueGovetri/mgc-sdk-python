class InvalidVolumeTypeNameError(ValueError):
    """Raised when a block storage volume type name is invalid."""


class ValidationError(ValueError):
    def __init__(self, field: str, message: str = "cannot be empty"):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


class HTTPError(Exception):
    def __init__(self, status_code: int, body: str, request_id: str | None = None):
        self.status_code = status_code
        self.body = body
        self.request_id = request_id
        super().__init__(f"HTTP {status_code}: {body}")


class RetryError(Exception):
    def __init__(self, attempts: int, last_error: Exception):
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(f"request failed after {attempts} attempts: {last_error}")
