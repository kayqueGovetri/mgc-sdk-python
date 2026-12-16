# Additional HTTP products

All HTTP product methods are asynchronous and return decoded JSON dictionaries or lists. Resource IDs are explicit arguments. Multi-field mutation bodies are dictionaries using the Go API's JSON field names. A `list` method returns one page; `list_all` methods walk pages and return the items.

| Namespace | Services |
|---|---|
| `client.container_registry` | `registries`, `repositories`, `images`, `credentials`, `proxy_caches`, `users`, `members`, `scans` |
| `client.dbaas` | `instances`, `instance_types`, `engines`, `replicas`, `clusters`, `parameters`, `parameter_groups` |
| `client.iam` | `members` (with `grants`), `roles`, `permissions`, `access_control`, `service_accounts`, `scopes` |
| `client.load_balancer` | `network_load_balancers`, `network_listeners`, `network_backends`, `network_backend_targets`, `network_health_checks`, `network_certificates`, `network_acls` |
| `client.network` | `vpcs`, `subnets`, `subnet_pools`, `ports`, `security_groups`, `rules`, `public_ips`, `nat_gateways`, `vpcs_routes`, `vpcs_peerings` |

```python
import os
from mgc.client import Client

async with Client(api_key=os.environ["MGC_API_TOKEN"]) as client:
    vpcs = await client.network.vpcs.list()
    engines = await client.dbaas.engines.list(limit=25)
    registries = await client.container_registry.registries.list_all()
    roles = await client.iam.roles.list()
    load_balancers = await client.load_balancer.network_load_balancers.list()
```

IAM uses the global API endpoint. Other products use the configured region. Network VPC routes and peerings use `page` and `items_per_page`; older endpoints use `_limit` and `_offset`. Network port and subnet creation accept an optional `zone` argument and send it as `x-zone`. The service operation [coverage table](../service-coverage.md) lists every Go method name; the Python spelling is snake_case.
