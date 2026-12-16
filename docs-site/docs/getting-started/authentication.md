# Authentication and configuration

Use exactly one HTTP credential: an API key or a JWT access token. Read secrets from the environment or a secret manager.

```python
import os
from mgc.client import Client

client = Client(api_key=os.environ["MGC_API_TOKEN"])
# Alternatively: Client(jwt_token=os.environ["MGC_JWT_TOKEN"])
```

`jwt_token` accepts a token with or without the `Bearer ` prefix. Close the client with `await client.close()` or use `async with Client(...)`.

## Region and request settings

```python
from mgc.config import ClientConfig
from mgc.region import Region

config = ClientConfig(region=Region.BR_NE1, timeout=60)
client = Client(api_key=os.environ["MGC_API_TOKEN"], config=config)
```

The default region is `br-se1`; the northeast region is `br-ne1`. Global products use `https://api.magalu.cloud` independently of the configured region. `ClientConfig` also accepts `base_url` and `global_base_url` for local testing or custom endpoints.

The transport retries network failures, HTTP 429, and HTTP 5xx up to three attempts by default. Other HTTP failures raise `mgc.exceptions.HTTPError` with `status_code`, `body`, and `request_id`. Exhausted retries raise `RetryError` with `attempts` and `last_error`.

Operations that expose `project_id` send it as `X-Project-Id`. The transport accepts `request_id` and sends `X-Request-ID`. See individual service methods for supported per-call arguments.

## Object Storage credentials

Object Storage uses separate S3 access and secret keys. Construct `ObjectStorage` directly, or provide `object_storage_access_key` and `object_storage_secret_key` to `Client` to populate `client.object_storage`. Its methods are synchronous because it uses boto3.
