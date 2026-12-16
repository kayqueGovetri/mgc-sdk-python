# Global and audit services

The HTTP client exposes these namespaces:

| Namespace | Service | Methods |
|---|---|---|
| `client.audit` | `events`, `event_types` | `list`, `list_all` |
| `client.availability_zones` | direct | `list` |
| `client.ssh_keys` | direct | `list`, `create`, `get`, `delete` |
| `client.tags` | `tags` | `list`, `get`, `create`, `update`, `delete` |
| `client.tags` | `values` | `list`, `get`, `create`, `update`, `delete` |
| `client.tags` | `resource_types` | `list` |
| `client.tags` | `resources` | `list`, `get`, `attach_tags`, `detach_tag` |

Availability Zones, SSH Keys, and Tags use the global endpoint. Audit uses the selected region. List options on Tags are passed as API query names in a `filters` dictionary.

```python
async with Client(api_key=token) as client:
    regions = await client.availability_zones.list()
    keys = await client.ssh_keys.list(limit=20)
    tags = await client.tags.tags.list()
```

Tag names and resource IDs are URL encoded. Empty required IDs and names raise `ValidationError` before a request is sent.
