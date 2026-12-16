from mgc.resources._rest import RESTResource, path_part


class LoadBalancer:
    def __init__(self, transport):
        base = "/load-balancer"
        self.network_load_balancers = NetworkLoadBalancers(transport, base)
        self.network_listeners = NetworkListeners(transport, base)
        self.network_backends = NetworkBackends(transport, base)
        self.network_backend_targets = NetworkBackendTargets(transport, base)
        self.network_health_checks = NetworkHealthChecks(transport, base)
        self.network_certificates = NetworkCertificates(transport, base)
        self.network_acls = NetworkACLs(transport, base)


class NetworkLoadBalancers(RESTResource):
    def _path(self, lb_id=None):
        root = "v0beta1/network-load-balancers"
        return root if lb_id is None else f"{root}/{path_part(lb_id, 'lb_id')}"

    async def create(self, body: dict):
        return await self._call("POST", self._path(), body=body)

    async def delete(self, lb_id: str, *, delete_public_ip=None):
        return await self._call("DELETE", self._path(lb_id), params={"delete_public_ip": delete_public_ip})

    async def get(self, lb_id: str):
        return await self._call("GET", self._path(lb_id))

    async def list(self, *, limit=None, offset=None, sort=None):
        return await self._call("GET", self._path(), params={"_limit": limit, "_offset": offset, "_sort": sort})

    async def list_all(self):
        return await self._list_all(self._path())

    async def update(self, lb_id: str, body: dict):
        return await self._call("PUT", self._path(lb_id), body=body)


class NestedLBService(RESTResource):
    segment = ""

    def _path(self, lb_id, resource_id=None):
        path = f"v0beta1/network-load-balancers/{path_part(lb_id, 'lb_id')}/{self.segment}"
        return path if resource_id is None else f"{path}/{path_part(resource_id, 'resource_id')}"

    async def create(self, lb_id: str, body: dict):
        return await self._call("POST", self._path(lb_id), body=body)

    async def delete(self, lb_id: str, resource_id: str):
        return await self._call("DELETE", self._path(lb_id, resource_id))

    async def get(self, lb_id: str, resource_id: str):
        return await self._call("GET", self._path(lb_id, resource_id))

    async def list(self, lb_id: str, *, limit=None, offset=None, sort=None):
        return await self._call("GET", self._path(lb_id), params={"_limit": limit, "_offset": offset, "_sort": sort})

    async def list_all(self, lb_id: str):
        return await self._list_all(self._path(lb_id))

    async def update(self, lb_id: str, resource_id: str, body: dict):
        return await self._call("PUT", self._path(lb_id, resource_id), body=body)


class NetworkListeners(NestedLBService):
    segment = "listeners"

    async def create(self, lb_id: str, backend_id: str, body: dict):
        path_part(backend_id, "backend_id")
        return await self._call("POST", self._path(lb_id), params={"backend_id": backend_id}, body=body)


class NetworkBackends(NestedLBService):
    segment = "backends"


class NetworkHealthChecks(NestedLBService):
    segment = "health-checks"


class NetworkCertificates(NestedLBService):
    segment = "tls-certificates"


class NetworkBackendTargets(RESTResource):
    def _path(self, lb_id, backend_id, target_id=None):
        path = (
            f"v0beta1/network-load-balancers/{path_part(lb_id, 'lb_id')}"
            f"/backends/{path_part(backend_id, 'backend_id')}/targets"
        )
        return path if target_id is None else f"{path}/{path_part(target_id, 'target_id')}"

    async def create(self, lb_id: str, backend_id: str, body: dict):
        return await self._call("POST", self._path(lb_id, backend_id), body=body)

    async def replace(self, lb_id: str, backend_id: str, body: dict):
        return await self._call("PUT", self._path(lb_id, backend_id), body=body)

    async def delete(self, lb_id: str, backend_id: str, target_id: str):
        return await self._call("DELETE", self._path(lb_id, backend_id, target_id))


class NetworkACLs(RESTResource):
    def _path(self, lb_id, acl_id=None):
        path = f"v0beta1/network-load-balancers/{path_part(lb_id, 'lb_id')}/acls"
        return path if acl_id is None else f"{path}/{path_part(acl_id, 'acl_id')}"

    async def create(self, lb_id: str, body: dict):
        return await self._call("POST", self._path(lb_id), body=body)

    async def delete(self, lb_id: str, acl_id: str):
        return await self._call("DELETE", self._path(lb_id, acl_id))

    async def replace(self, lb_id: str, body: dict):
        return await self._call("PUT", self._path(lb_id), body=body)
