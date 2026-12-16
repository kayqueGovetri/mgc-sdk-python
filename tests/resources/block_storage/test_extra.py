import asyncio

import httpx

from mgc.config import ClientConfig
from mgc.resources.block_storage.extra import Schedulers, VolumeTypes
from mgc.transport import Transport


class Auth:
    def get_access_token(self):
        return {"X-API-Key": "test"}


def run(coro):
    return asyncio.run(coro)


def test_scheduler_scope_and_volume_type_pagination():
    requests = []

    def handler(request):
        requests.append(request)
        if request.url.path.endswith("schedulers"):
            return httpx.Response(200, json={"schedulers": []})
        return httpx.Response(200, json={"types": [{"id": "type-1"}]})

    transport = Transport(auth=Auth(), config=ClientConfig(max_attempts=1))
    run(transport._client.aclose())
    transport._client = httpx.AsyncClient(
        base_url=transport._build_base_url(),
        transport=httpx.MockTransport(handler),
        headers=transport._build_headers(),
    )

    assert run(Schedulers(transport, "/volume").list_all(project_id="project-1")) == []
    assert run(VolumeTypes(transport, "/volume").list_all()) == [{"id": "type-1"}]
    assert requests[0].url.path == "/br-se1/volume/v1/schedulers"
    assert requests[0].headers["X-Project-Id"] == "project-1"
    assert requests[1].url.params["_limit"] == "50"
    run(transport.close())
