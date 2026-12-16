# Live read-only validation

On **2026-12-16 at 20:06 UTC**, the Python SDK was exercised against the live Magalu Cloud API using the local MGC CLI login in `br-se1`. The run made only read-only calls. Response values and credentials were not logged; the checks recorded response types, top-level keys, counts, and HTTP status.

Successful HTTP checks covered:

| Product | Read operations exercised |
| --- | --- |
| Audit | Events and event types list; event types list_all |
| Availability Zones, SSH Keys, Tags | Zone and key lists; tag, tagged-resource, and resource-type lists |
| Compute | Instance list/get; image and machine-type list/list_all; snapshot list |
| Block Storage | Volume list/get; snapshot and scheduler lists; volume-type list/list_all |
| Network | VPC list/get; VPC ports, public IPs, and subnets; subnet list; NAT gateways, routes, ports, subnet pools, security groups, public IPs, and peerings |
| Kubernetes | Cluster list/get; node-pool, flavor, and version lists |
| Container Registry | Registry list/get; repository, member, and proxy-cache lists |
| DBaaS | Instance, cluster, replica, instance-type, engine, and parameter-group lists |
| IAM | Member, role, service-account, permission, and scope lists |
| Load Balancer | Balancer list/get; listener, backend, health-check, and certificate lists |

Object Storage read checks succeeded for bucket list, bucket existence, bucket versioning, object list, and object metadata using the S3 credentials in the local MGC config.

The first pass exposed a bad unscoped subnet-list route and a positional volume-get mismatch with the docs. Both were fixed and their live calls succeeded on the second pass. Two separately stored local API keys returned 403 for the availability-zones probe; the CLI login token worked.

This validates the exercised read paths and response parsing for this account and date. It does not validate mutation methods, read methods requiring resources absent from this account, retries under live failures, or future API behavior.
