from dataclasses import dataclass

from .region import Region


@dataclass(slots=True, frozen=True)
class ClientConfig:
    """Configure SDK transport options.

    Attributes:
        region: Magalu Cloud region used to build API requests.
        timeout: Request timeout in seconds.
    """

    region: str = Region.BR_SE1
    timeout: float = 900.0
    base_url: str = "https://api.magalu.cloud"
    global_base_url: str = "https://api.magalu.cloud"
    max_attempts: int = 3
    retry_initial_interval: float = 1.0
    retry_max_interval: float = 30.0
    retry_backoff_factor: float = 2.0
