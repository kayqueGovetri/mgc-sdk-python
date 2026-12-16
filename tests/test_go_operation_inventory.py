"""Keep the pinned Go operation inventory connected to the public Python client."""

import asyncio
import re
from pathlib import Path

import pytest

from mgc.client import Client

SERVICES = {
    "audit": {"EventService": "audit.events", "EventTypeService": "audit.event_types"},
    "availabilityzones": {"Service": "availability_zones"},
    "blockstorage": {
        "SchedulerService": "block_storage.schedulers",
        "SnapshotService": "block_storage.snapshots",
        "VolumeService": "block_storage.volumes",
        "VolumeTypeService": "block_storage.volume_types",
    },
    "compute": {
        "ImageService": "compute.images",
        "InstanceService": "compute.virtual_machines",
        "InstanceTypeService": "compute.machine_types",
        "SnapshotService": "compute.snapshots",
    },
    "containerregistry": {
        "CredentialsService": "container_registry.credentials",
        "ImagesService": "container_registry.images",
        "MembersService": "container_registry.members",
        "ProxyCachesService": "container_registry.proxy_caches",
        "RegistriesService": "container_registry.registries",
        "RepositoriesService": "container_registry.repositories",
        "ScansService": "container_registry.scans",
        "UsersService": "container_registry.users",
    },
    "dbaas": {
        "ClusterService": "dbaas.clusters",
        "EngineService": "dbaas.engines",
        "InstanceService": "dbaas.instances",
        "InstanceTypeService": "dbaas.instance_types",
        "ParameterGroupService": "dbaas.parameter_groups",
        "ParameterService": "dbaas.parameters",
        "ReplicaService": "dbaas.replicas",
    },
    "iam": {
        "AccessControlService": "iam.access_control",
        "MemberGrantsService": "iam.members.grants",
        "MemberService": "iam.members",
        "PermissionService": "iam.permissions",
        "RoleService": "iam.roles",
        "ScopeService": "iam.scopes",
        "ServiceAccountService": "iam.service_accounts",
    },
    "kubernetes": {
        "ClusterService": "kubernetes.clusters",
        "FlavorService": "kubernetes.flavors",
        "NodePoolService": "kubernetes.node_pools",
        "VersionService": "kubernetes.versions",
    },
    "lbaas": {
        "NetworkACLService": "load_balancer.network_acls",
        "NetworkBackendService": "load_balancer.network_backends",
        "NetworkBackendTargetService": "load_balancer.network_backend_targets",
        "NetworkCertificateService": "load_balancer.network_certificates",
        "NetworkHealthCheckService": "load_balancer.network_health_checks",
        "NetworkListenerService": "load_balancer.network_listeners",
        "NetworkLoadBalancerService": "load_balancer.network_load_balancers",
    },
    "network": {
        "NatGatewayService": "network.nat_gateways",
        "PortService": "network.ports",
        "PublicIPService": "network.public_ips",
        "RuleService": "network.rules",
        "SecurityGroupService": "network.security_groups",
        "SubnetPoolService": "network.subnet_pools",
        "SubnetService": "network.subnets",
        "VPCService": "network.vpcs",
        "VpcsPeeringsService": "network.vpcs_peerings",
        "VpcsRoutesService": "network.vpcs_routes",
    },
    "objectstorage": {"BucketService": "object_storage.buckets", "ObjectService": "object_storage.objects"},
    "sshkeys": {"KeyService": "ssh_keys"},
    "tag": {
        "ResourceService": "tags.resources",
        "ResourceTypeLister": "tags.resource_types",
        "TagService": "tags.tags",
        "TagValueService": "tags.values",
    },
}


def snake_case(name):
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def operation_rows():
    table = Path(__file__).resolve().parents[1] / "docs-site/docs/service-coverage.md"
    for line in table.read_text().splitlines():
        match = re.fullmatch(r"\| (\w+) \| (\w+) \| `(\w+)` \| Available \|", line)
        if match:
            yield match.groups()


ROWS = list(operation_rows())


@pytest.fixture(scope="module")
def client():
    instance = Client(api_key="test", object_storage_access_key="test", object_storage_secret_key="test")
    yield instance
    asyncio.run(instance.close())


@pytest.mark.parametrize("product,service,operation", ROWS)
def test_go_operation_is_exposed(client, product, service, operation):
    resource = client
    for part in SERVICES[product][service].split("."):
        resource = getattr(resource, part)
    method = "list_public_ips" if operation == "ListPublicIPs" else snake_case(operation)
    assert hasattr(resource, method), f"{product}.{service}.{operation} missing at {method}"


def test_inventory_size_is_pinned():
    assert len(ROWS) == 340
