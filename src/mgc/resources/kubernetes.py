from mgc.resources._rest import RESTResource, path_part


class Kubernetes:
    def __init__(self, transport):
        self.clusters = Clusters(transport, "/kubernetes")
        self.node_pools = NodePools(transport, "/kubernetes")
        self.flavors = Flavors(transport, "/kubernetes")
        self.versions = Versions(transport, "/kubernetes")


class Clusters(RESTResource):
    async def list(self, *, limit=None, offset=None, sort=None, expand=None, project_id=None):
        params = {"_limit": limit, "_offset": offset, "_sort": sort}
        if expand:
            params["expand"] = ",".join(expand)
        return (await self._call("GET", "v0/clusters", params=params, project_id=project_id))["results"]

    async def create(self, body: dict, *, project_id=None):
        path_part(body.get("name"), "name")
        return await self._call("POST", "v0/clusters", body=body, project_id=project_id)

    async def get(self, cluster_id: str, *, project_id=None):
        return await self._call("GET", f"v0/clusters/{path_part(cluster_id, 'cluster_id')}", project_id=project_id)

    async def delete(self, cluster_id: str, *, project_id=None):
        return await self._call("DELETE", f"v0/clusters/{path_part(cluster_id, 'cluster_id')}", project_id=project_id)

    async def update(self, cluster_id: str, body: dict, *, project_id=None):
        return await self._call(
            "PATCH", f"v0/clusters/{path_part(cluster_id, 'cluster_id')}", body=body, project_id=project_id
        )

    async def get_kube_config(self, cluster_id: str, *, project_id=None):
        return await self._call(
            "GET", f"v0/clusters/{path_part(cluster_id, 'cluster_id')}/kubeconfig", project_id=project_id
        )


class NodePools(RESTResource):
    def _path(self, cluster_id, node_pool_id=None):
        path = f"v0/clusters/{path_part(cluster_id, 'cluster_id')}/node_pools"
        return path if node_pool_id is None else f"{path}/{path_part(node_pool_id, 'node_pool_id')}"

    async def nodes(self, cluster_id: str, node_pool_id: str, *, project_id=None):
        return (await self._call("GET", f"{self._path(cluster_id, node_pool_id)}/nodes", project_id=project_id))[
            "results"
        ]

    async def list(self, cluster_id: str, *, limit=None, offset=None, sort=None, project_id=None):
        path = f"v1alpha0/clusters/{path_part(cluster_id, 'cluster_id')}/node-pools"
        params = {"_limit": limit, "_offset": offset, "_sort": sort}
        return (await self._call("GET", path, params=params, project_id=project_id))["results"]

    async def create(self, cluster_id: str, body: dict, *, project_id=None):
        return await self._call("POST", self._path(cluster_id), body=body, project_id=project_id)

    async def get(self, cluster_id: str, node_pool_id: str, *, project_id=None):
        return await self._call("GET", self._path(cluster_id, node_pool_id), project_id=project_id)

    async def update(self, cluster_id: str, node_pool_id: str, body: dict, *, project_id=None):
        return await self._call("PATCH", self._path(cluster_id, node_pool_id), body=body, project_id=project_id)

    async def delete(self, cluster_id: str, node_pool_id: str, *, project_id=None):
        return await self._call("DELETE", self._path(cluster_id, node_pool_id), project_id=project_id)


class Flavors(RESTResource):
    async def list(self, *, limit=None, offset=None, sort=None, expand=None):
        params = {"_limit": limit, "_offset": offset, "_sort": sort}
        if expand:
            params["expand"] = ",".join(expand)
        results = (await self._call("GET", "v1/flavors", params=params))["results"]
        if not results:
            raise ValueError("no flavors available")
        return results[0]


class Versions(RESTResource):
    async def list(self, *, include_deprecated=False):
        results = (await self._call("GET", "v1/versions"))["results"]
        return results if include_deprecated else [item for item in results if not item.get("deprecated", False)]
