# Kubernetes

`client.kubernetes` exposes `clusters`, `node_pools`, `flavors`, and `versions`. HTTP calls are asynchronous and return dictionaries or lists parsed from the API.

```python
async with Client(api_key=token) as client:
    clusters = await client.kubernetes.clusters.list(project_id="PROJECT_ID")
    versions = await client.kubernetes.versions.list()
```

| Service | Methods |
|---|---|
| `clusters` | `list`, `create`, `get`, `delete`, `update`, `get_kube_config` |
| `node_pools` | `nodes`, `list`, `create`, `get`, `update`, `delete` |
| `flavors` | `list` |
| `versions` | `list` |

Cluster and node pool methods accept `project_id` and send `X-Project-Id`. Mutation methods take the Go API's JSON body as a Python dictionary. `versions.list()` omits deprecated versions by default; pass `include_deprecated=True` to include them.
