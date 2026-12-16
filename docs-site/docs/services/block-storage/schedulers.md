# Block Storage schedulers

Schedulers use the regional `/volume/v1/schedulers` API. Methods are asynchronous. `list` returns one page and `list_all` returns the combined `schedulers` entries.

```python
from mgc.client import Client

async with Client(api_key="YOUR_API_TOKEN") as client:
    schedulers = await client.block_storage.schedulers.list_all()
    scheduler = await client.block_storage.schedulers.get("SCHEDULER_ID")
```

The service also provides `create(body)`, `delete(scheduler_id)`, `attach_volume(scheduler_id, body)`, and `detach_volume(scheduler_id, body)`. Request bodies use the API's JSON field names. All methods accept `project_id` for the `X-Project-Id` header. See the [operation inventory](../../service-coverage.md) for the pinned Go baseline.
