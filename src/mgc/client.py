from mgc.config import ClientConfig

from .auth import AuthProvider
from .resources.block_storage.block_storage import BlockStorage
from .resources.compute.compute import Compute
from .resources.container_registry import ContainerRegistry
from .resources.dbaas import DBaaS
from .resources.global_services import Audit, AvailabilityZones, SSHKeys, Tags
from .resources.iam import IAM
from .resources.kubernetes import Kubernetes
from .resources.load_balancer import LoadBalancer
from .resources.network import Network
from .resources.object_storage.object_storage import ObjectStorage
from .transport import Transport


class ApiKeyAuth(AuthProvider):
    """Authenticate SDK requests with a Magalu Cloud API key."""

    def __init__(self, api_key: str):
        """Initialize API key authentication.

        Args:
            api_key: Magalu Cloud API key used in request headers.
        """
        self._api_key = api_key

    def get_access_token(self) -> dict[str, str]:
        """Return the API key authentication header."""
        auth_headers = {
            "x-api-key": self._api_key,
        }
        return auth_headers


class JWTAuth(AuthProvider):
    def __init__(self, token: str):
        self._token = token

    def get_access_token(self) -> dict[str, str]:
        return {"Authorization": self._token if self._token.startswith("Bearer ") else f"Bearer {self._token}"}


class Client:
    """Asynchronous root client for the Magalu Cloud SDK."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        jwt_token: str | None = None,
        config: ClientConfig | None = None,
        object_storage_access_key: str | None = None,
        object_storage_secret_key: str | None = None,
    ):
        """Create a client with authenticated access to SDK resources.

        Args:
            api_key: Magalu Cloud API key used to authenticate requests.
            config: Optional client configuration. Defaults to `ClientConfig()`.
        """
        if bool(api_key) == bool(jwt_token):
            raise ValueError("provide exactly one of api_key or jwt_token")
        if bool(object_storage_access_key) != bool(object_storage_secret_key):
            raise ValueError("object storage requires both access and secret keys")
        self._config = config or ClientConfig()

        self._transport = Transport(
            auth=ApiKeyAuth(api_key) if api_key else JWTAuth(jwt_token),
            config=self._config,
        )

        self.compute = Compute(self._transport)
        self.block_storage = BlockStorage(self._transport)
        self.audit = Audit(self._transport)
        self.availability_zones = AvailabilityZones(self._transport)
        self.ssh_keys = SSHKeys(self._transport)
        self.tags = Tags(self._transport)
        self.kubernetes = Kubernetes(self._transport)
        self.container_registry = ContainerRegistry(self._transport)
        self.load_balancer = LoadBalancer(self._transport)
        self.network = Network(self._transport)
        self.iam = IAM(self._transport)
        self.dbaas = DBaaS(self._transport)
        self.object_storage = (
            ObjectStorage(object_storage_access_key, object_storage_secret_key, region=self._config.region)
            if object_storage_access_key
            else None
        )

    async def close(self) -> None:
        """Close the underlying HTTP transport."""
        await self._transport.close()
        if self.object_storage:
            self.object_storage.close()

    def request_scope(self, *, project_id: str | None = None, request_id: str | None = None):
        """Set task-local headers for calls made inside the scope."""
        return self._transport.request_scope(project_id=project_id, request_id=request_id)

    async def __aenter__(self):
        """Enter the asynchronous context manager and return this client."""
        return self

    async def __aexit__(self, exc_type, exc, tb):
        """Close the client when leaving an asynchronous context manager."""
        await self.close()
