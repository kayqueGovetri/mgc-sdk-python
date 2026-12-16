import asyncio

import httpx
import pytest

from mgc.client import Client
from mgc.config import ClientConfig
from mgc.exceptions import HTTPError, RetryError, ValidationError
from mgc.resources.container_registry import ContainerRegistry
from mgc.resources.dbaas import DBaaS
from mgc.resources.iam import IAM
from mgc.resources.kubernetes import Kubernetes
from mgc.resources.load_balancer import LoadBalancer
from mgc.resources.network import Network
from mgc.transport import Transport


def run(coro):
    return asyncio.run(coro)


class Auth:
    def get_access_token(self):
        return {"X-API-Key": "secret-key"}


def make_transport(handler, *, attempts=1):
    config = ClientConfig(max_attempts=attempts, retry_initial_interval=0)
    transport = Transport(auth=Auth(), config=config)
    run(transport._client.aclose())
    transport._client = httpx.AsyncClient(
        base_url=transport._build_base_url(),
        headers=transport._build_headers(),
        transport=httpx.MockTransport(handler),
    )
    return transport


def test_global_request_uses_global_url_and_keeps_credentials_out_of_output(capsys):
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"results": []})

    transport = make_transport(handler)
    result = run(transport.get("profile/v0/ssh-keys", global_=True, request_id="trace-1"))

    assert result == {"results": []}
    assert str(requests[0].url) == "https://api.magalu.cloud/profile/v0/ssh-keys"
    assert requests[0].headers["X-Request-ID"] == "trace-1"
    assert requests[0].headers["X-API-Key"] == "secret-key"
    assert "secret-key" not in capsys.readouterr().out
    run(transport.close())


def test_retry_and_http_errors():
    calls = []

    def handler(request):
        calls.append(request)
        if len(calls) == 1:
            return httpx.Response(429, text="busy")
        return httpx.Response(200, json={"ok": True})

    transport = make_transport(handler, attempts=2)
    assert run(transport.get("compute/v1/instances", project_id="project-1")) == {"ok": True}
    assert len(calls) == 2
    assert calls[0].headers["X-Project-Id"] == "project-1"
    run(transport.close())

    def rejected(request):
        return httpx.Response(404, text="missing")

    transport = make_transport(rejected, attempts=2)
    with pytest.raises(HTTPError) as error:
        run(transport.get("compute/v1/instances/absent"))
    assert error.value.status_code == 404
    run(transport.close())

    def unavailable(request):
        return httpx.Response(503, text="offline")

    transport = make_transport(unavailable, attempts=2)
    with pytest.raises(RetryError) as error:
        run(transport.get("compute/v1/instances"))
    assert error.value.attempts == 2
    assert isinstance(error.value.last_error, HTTPError)
    run(transport.close())


def test_global_services_paths_and_validation():
    paths = []

    def handler(request):
        paths.append((request.method, str(request.url)))
        return httpx.Response(200, json={"results": []})

    transport = make_transport(handler)
    from mgc.resources.global_services import AvailabilityZones, SSHKeys

    assert run(AvailabilityZones(transport).list()) == []
    assert run(SSHKeys(transport).list()) == []
    with pytest.raises(ValidationError):
        run(SSHKeys(transport).get(""))
    assert paths == [
        ("GET", "https://api.magalu.cloud/profile/v0/availability-zones?show_is_blocked=false"),
        ("GET", "https://api.magalu.cloud/profile/v0/ssh-keys"),
    ]
    run(transport.close())


def test_request_scope_applies_and_restores_headers():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"results": []})

    transport = make_transport(handler)

    async def calls():
        with transport.request_scope(project_id="project-1", request_id="trace-1"):
            await Network(transport).vpcs.list()
        await Network(transport).vpcs.list()

    run(calls())
    assert requests[0].headers["X-Project-Id"] == "project-1"
    assert requests[0].headers["X-Request-ID"] == "trace-1"
    assert "X-Project-Id" not in requests[1].headers
    assert "X-Request-ID" not in requests[1].headers
    run(transport.close())


def test_audit_event_filters_use_go_query_names():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"results": []})

    from mgc.resources.global_services import Audit

    transport = make_transport(handler)
    run(Audit(transport).events.list(source_like="compute", tenant_id="tenant-1", data={"actor": "user"}))
    assert requests[0].url.params["source__like"] == "compute"
    assert requests[0].url.params["X-Tenant-ID"] == "tenant-1"
    assert requests[0].url.params["data.actor"] == "user"
    with pytest.raises(ValidationError):
        run(Audit(transport).events.list(data=["wrong-shape"]))
    assert len(requests) == 1
    run(transport.close())


def test_jwt_authentication():
    client = Client(jwt_token="token")
    assert client._transport._client.headers["Authorization"] == "Bearer token"
    run(client.close())


def test_kubernetes_project_scope_and_nodepool_versioned_path():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"results": [{"id": "pool-1"}]})

    transport = make_transport(handler)
    result = run(Kubernetes(transport).node_pools.list("cluster-1", project_id="project-1"))

    assert result == [{"id": "pool-1"}]
    assert str(requests[0].url) == "https://api.magalu.cloud/br-se1/kubernetes/v1alpha0/clusters/cluster-1/node-pools"
    assert requests[0].headers["X-Project-Id"] == "project-1"
    run(transport.close())


def test_container_registry_uses_versioned_repository_and_scan_paths():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"id": "example"})

    transport = make_transport(handler)
    registry = ContainerRegistry(transport)
    assert run(registry.repositories.get_by_id("registry-1", "repository-1")) == {"id": "example"}
    assert run(registry.scans.schedule("registry-1", "repository-1", "latest")) == {"id": "example"}
    assert [request.url.path for request in requests] == [
        "/br-se1/container-registry/v1/registries/registry-1/repositories/repository-1",
        "/br-se1/container-registry/v1/registries/registry-1/repositories/repository-1/images/latest/scans",
    ]
    run(transport.close())


def test_load_balancer_listener_uses_backend_query_and_put_for_updates():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"id": "listener-1"})

    transport = make_transport(handler)
    load_balancer = LoadBalancer(transport)
    body = {"name": "https"}
    run(load_balancer.network_listeners.create("lb-1", "backend-1", body))
    run(load_balancer.network_listeners.update("lb-1", "listener-1", body))
    assert requests[0].url.path == "/br-se1/load-balancer/v0beta1/network-load-balancers/lb-1/listeners"
    assert requests[0].url.params["backend_id"] == "backend-1"
    assert requests[0].method == "POST"
    assert requests[1].method == "PUT"
    run(transport.close())


def test_network_v1_pagination_and_zone_header():
    requests = []

    def handler(request):
        requests.append(request)
        if request.method == "POST":
            return httpx.Response(200, json={"id": "port-1"})
        return httpx.Response(200, json={"result": [{"id": "route-1"}], "meta": {"page": {"total": 1}}})

    transport = make_transport(handler)
    network = Network(transport)
    assert run(network.vpcs_routes.list_all("vpc-1")) == [{"id": "route-1"}]
    run(network.vpcs.create_port("vpc-1", {"name": "port"}, zone="br-se1-a"))
    assert requests[0].url.path == "/br-se1/network/v1/vpcs/vpc-1/route_table/routes"
    assert requests[0].url.params["items_per_page"] == "100"
    assert requests[1].headers["x-zone"] == "br-se1-a"
    run(transport.close())


def test_subnet_list_uses_vpc_scoped_route():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"subnets": []})

    transport = make_transport(handler)
    assert run(Network(transport).subnets.list("vpc-1")) == {"subnets": []}
    assert requests[0].url.path == "/br-se1/network/v0/vpcs/vpc-1/subnets"
    run(transport.close())


def test_iam_global_route_and_member_grants():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"roles": []})

    transport = make_transport(handler)
    iam = IAM(transport)
    run(iam.members.grants.get("member-1"))
    assert requests[0].url.path == "/iam/api/v1/members/member-1/grants"
    assert requests[0].url.host == "api.magalu.cloud"
    run(transport.close())


def test_rest_mutation_rejects_non_dictionary_body_without_a_request():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={})

    transport = make_transport(handler)
    with pytest.raises(ValidationError, match="body: must be a dictionary"):
        run(Network(transport).vpcs.create([{"name": "wrong-shape"}]))
    assert requests == []
    run(transport.close())


def test_dbaas_instance_list_maps_filters_and_snapshot_path():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"results": []})

    transport = make_transport(handler)
    dbaas = DBaaS(transport)
    assert run(dbaas.instances.list_all(volume_size_gt=100)) == []
    run(dbaas.instances.get_snapshot("db-1", "snapshot-1"))
    assert requests[0].url.path == "/br-se1/database/v2/instances"
    assert requests[0].url.params["volume.size__gt"] == "100"
    assert requests[0].url.params["_limit"] == "25"
    assert requests[1].url.path == "/br-se1/database/v2/instances/db-1/snapshots/snapshot-1"
    run(transport.close())
