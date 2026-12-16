# Quick start

HTTP services are asynchronous. Use `Client` as an async context manager and pass the API key from an environment variable.

```python
import asyncio
import os

from mgc.client import Client


async def main():
    async with Client(api_key=os.environ["MGC_API_TOKEN"]) as client:
        page = await client.compute.virtual_machines.list(limit=10)
        for instance in page["instances"]:
            print(instance["id"], instance["status"])


asyncio.run(main())
```

The same client exposes `block_storage`, `audit`, `availability_zones`, `ssh_keys`, `tags`, and `kubernetes`. Global services use the global API endpoint even when a regional client is configured. See [service coverage](../service-coverage.md) for the current operation status.

For calls that need a project or trace ID, scope the headers to the current async task:

```python
with client.request_scope(project_id="PROJECT_ID", request_id="TRACE_ID"):
    page = await client.network.vpcs.list()
```

Nested scopes restore the previous values when they exit. Methods with an explicit `project_id` argument can override the scoped project for one call.

Object Storage uses separate S3 access and secret keys. Its boto3 methods are synchronous:

```python
from mgc.resources.object_storage.object_storage import ObjectStorage

storage = ObjectStorage(access_key="ACCESS_KEY", secret_key="SECRET_KEY")
try:
    print(storage.buckets.list())
finally:
    storage.close()
```
