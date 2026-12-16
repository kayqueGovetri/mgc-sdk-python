# MGC SDK for Python

[![PyPI](https://img.shields.io/pypi/v/mgc-sdk-python)](https://pypi.org/)
[![Python](https://img.shields.io/pypi/pyversions/mgc-sdk-python)](https://pypi.org/)

An unofficial, open-source Python SDK for interacting with the Magalu Cloud API.

This project aims to provide a Pythonic and developer-friendly interface for Magalu Cloud services, inspired by the official Go SDK while remaining completely independent from Magalu Cloud and its maintainers. The project is community-driven and maintained by contributors.

> **Disclaimer**
>
> This is an unofficial SDK and is not affiliated with, endorsed by, or maintained by Magalu Cloud. For the official SDKs and tools, visit the Magalu Cloud GitHub organization.

## Features

- Pythonic API design
- Async support using `httpx`
- Explicit resource namespaces and dictionary responses
- Modular service architecture
- Easy authentication using API keys
- JWT access tokens, project headers, request IDs, and retries
- Open-source and community-driven
- Designed for automation, scripting, and backend applications

## Installation

### Using pip

```bash
pip install mgc-sdk-python
```

### Using uv

```bash
uv add mgc-sdk-python
```

### Development installation

```bash
git clone https://github.com/kayqueGovetri/mgc-sdk-python.git

cd mgc-sdk-python

make sync-dev
```

## Quick Start

```python
import asyncio

from mgc.client import Client


async def main() -> None:
    async with Client(api_key="YOUR_API_KEY") as client:
        virtual_machines = await client.compute.virtual_machines.list()

    print(virtual_machines)


if __name__ == "__main__":
    asyncio.run(main())
```

## Authentication

The SDK authenticates HTTP requests with an API key or JWT access token. Read credentials from the environment:

```python
import os
from mgc.client import Client

client = Client(
    api_key=os.environ["MGC_API_TOKEN"]
)
# Or: Client(jwt_token=os.environ["MGC_JWT_TOKEN"])
```

## Supported Services

Current method coverage, compared with `mgc-sdk-go` commit `2925cff`. Matching method names do not yet establish wire contract parity; see the [operation-by-operation coverage table](docs-site/docs/service-coverage.md).

Selected read-only calls were validated against the live API on 2026-12-16; see the [live validation report](docs-site/docs/live-validation.md).

| Product | Python namespace | Method surface |
| --- | --- | --- |
| Compute | `client.compute` | Instances, images, machine types, snapshots; Python-only backups |
| Block Storage | `client.block_storage` | Volumes, snapshots, volume types, schedulers |
| Object Storage | `client.object_storage` | Synchronous boto3 buckets and objects, including versioning and locks |
| Audit | `client.audit` | Events and event types |
| Availability Zones | `client.availability_zones` | Global zone listing |
| Container Registry | `client.container_registry` | Registries, repositories, images, credentials, proxy caches, users, members, scans |
| DBaaS | `client.dbaas` | Instances, replicas, clusters, engines, instance types, parameters, parameter groups |
| IAM | `client.iam` | Members, roles, grants, permissions, service accounts, scopes |
| Kubernetes | `client.kubernetes` | Clusters, node pools, flavors, versions |
| Load Balancer | `client.load_balancer` | Balancers, listeners, backends, targets, health checks, certificates, ACLs |
| Network | `client.network` | VPCs, subnets, ports, subnet pools, security groups, rules, public IPs, NAT, routes, peerings |
| SSH Keys | `client.ssh_keys` | Global SSH key management |
| Tags | `client.tags` | Tags, values, resource types, tagged resources |

HTTP services use the async `Client`. Object Storage uses separate S3 credentials and synchronous boto3 methods. The default region is `br-se1`; use `ClientConfig(region=Region.BR_NE1)` for `br-ne1`. Global products route to `https://api.magalu.cloud`. See the [quick start](docs-site/docs/getting-started/quickstart.md) and [migration notes](docs-site/docs/migration.md).

Use `with client.request_scope(project_id="PROJECT_ID", request_id="TRACE_ID"):` around an HTTP call to set project and request headers for that async task.

## Project Structure

```text
mgc-sdk-python/
├── src/mgc/client.py                 # public client and product namespaces
├── src/mgc/transport.py              # shared async HTTP transport
├── src/mgc/resources/                # HTTP and Object Storage services
├── tests/                            # mocked HTTP and S3 tests
├── docs-site/docs/                   # guides and operation inventory
├── examples/
└── pyproject.toml
```

## Why This Project?

While Magalu Cloud provides official tooling and SDKs, Python developers may prefer a native Python experience for:

- Automation
- Infrastructure management
- Data engineering
- Backend services
- Serverless applications
- Scripts and CLI tools

This project seeks to fill that gap with a modern Python SDK.

## Contributing

Contributions are welcome.

You can contribute by:

- Reporting bugs
- Suggesting new features
- Improving documentation
- Adding support for new services
- Writing tests

### Running tests

```bash
make test
```

### Linting

```bash
make lint
```

### Formatting check

```bash
make ruff-format-check
```

## Roadmap

- [x] Go SDK product namespaces and operation names
- [ ] Contract tests for every Go operation
- [ ] Live API validation
- [ ] CLI integration
- [ ] Complete documentation
- [ ] Automated releases

## Related Projects

- Official Magalu Cloud Go SDK
- Official Magalu Cloud Organization

See the [LICENSE](LICENSE) file for details.

---

Built and maintained by the open-source community.
