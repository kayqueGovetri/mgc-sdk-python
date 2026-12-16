from mgc.resources._rest import RESTResource, path_part


class DBaaS:
    def __init__(self, transport):
        base = "/database"
        self.instances = DatabaseInstances(transport, base)
        self.instance_types = DatabaseInstanceTypes(transport, base)
        self.engines = Engines(transport, base)
        self.replicas = Replicas(transport, base)
        self.clusters = DatabaseClusters(transport, base)
        self.parameters = Parameters(transport, base)
        self.parameter_groups = ParameterGroups(transport, base)


class DatabaseResource(RESTResource):
    path = ""

    def _path(self, resource_id=None):
        return self.path if resource_id is None else f"{self.path}/{path_part(resource_id)}"

    async def _list(self, *, limit=None, offset=None, filters=None):
        return await self._call("GET", self.path, params={**(filters or {}), "_limit": limit, "_offset": offset})

    async def _all(self, *, filters=None):
        return await self._list_all(self.path, filters=filters, page_size=25)

    async def _collect(self, list_page, **filters):
        items = []
        offset = 0
        while True:
            page = await list_page(limit=25, offset=offset, **filters)
            batch = page["results"]
            items.extend(batch)
            if len(batch) < 25:
                return items
            offset += 25


class DatabaseInstances(DatabaseResource):
    path = "v2/instances"

    async def list(
        self,
        *,
        limit=None,
        offset=None,
        status=None,
        engine_id=None,
        volume_size=None,
        volume_size_gt=None,
        volume_size_gte=None,
        volume_size_lt=None,
        volume_size_lte=None,
        expanded_fields=None,
    ):
        filters = {
            "status": status,
            "engine_id": engine_id,
            "volume.size": volume_size,
            "volume.size__gt": volume_size_gt,
            "volume.size__gte": volume_size_gte,
            "volume.size__lt": volume_size_lt,
            "volume.size__lte": volume_size_lte,
            "_expand": ",".join(expanded_fields) if expanded_fields else None,
        }
        return await self._list(limit=limit, offset=offset, filters=filters)

    async def list_all(self, **filters):
        return await self._collect(self.list, **filters)

    async def get(self, instance_id: str, *, expanded_fields=None):
        params = {"_expand": ",".join(expanded_fields)} if expanded_fields else None
        return await self._call("GET", self._path(instance_id), params=params)

    async def create(self, body: dict):
        return await self._call("POST", self.path, body=body)

    async def delete(self, instance_id: str):
        return await self._call("DELETE", self._path(instance_id))

    async def update(self, instance_id: str, body: dict):
        return await self._call("PATCH", self._path(instance_id), body=body)

    async def resize(self, instance_id: str, body: dict):
        return await self._call("POST", f"{self._path(instance_id)}/resize", body=body)

    async def start(self, instance_id: str):
        return await self._call("POST", f"{self._path(instance_id)}/start")

    async def stop(self, instance_id: str):
        return await self._call("POST", f"{self._path(instance_id)}/stop")

    def _snapshot_path(self, instance_id, snapshot_id=None):
        path = f"{self._path(instance_id)}/snapshots"
        return path if snapshot_id is None else f"{path}/{path_part(snapshot_id, 'snapshot_id')}"

    async def list_snapshots(self, instance_id: str, *, limit=None, offset=None, type=None, status=None):
        params = {"_limit": limit, "_offset": offset, "type": type, "status": status}
        return await self._call("GET", self._snapshot_path(instance_id), params=params)

    async def list_all_snapshots(self, instance_id: str, *, type=None, status=None):
        return await self._list_all(
            self._snapshot_path(instance_id), filters={"type": type, "status": status}, page_size=25
        )

    async def create_snapshot(self, instance_id: str, body: dict):
        return await self._call("POST", self._snapshot_path(instance_id), body=body)

    async def get_snapshot(self, instance_id: str, snapshot_id: str):
        return await self._call("GET", self._snapshot_path(instance_id, snapshot_id))

    async def update_snapshot(self, instance_id: str, snapshot_id: str, body: dict):
        return await self._call("PATCH", self._snapshot_path(instance_id, snapshot_id), body=body)

    async def delete_snapshot(self, instance_id: str, snapshot_id: str):
        return await self._call("DELETE", self._snapshot_path(instance_id, snapshot_id))

    async def restore_snapshot(self, instance_id: str, snapshot_id: str, body: dict):
        return await self._call("POST", f"{self._snapshot_path(instance_id, snapshot_id)}/restore", body=body)


class DatabaseClusters(DatabaseResource):
    path = "v2/clusters"

    async def list(
        self,
        *,
        limit=None,
        offset=None,
        status=None,
        engine_id=None,
        volume_size=None,
        volume_size_gt=None,
        volume_size_gte=None,
        volume_size_lt=None,
        volume_size_lte=None,
        parameter_group_id=None,
    ):
        filters = {
            "status": status,
            "engine_id": engine_id,
            "volume.size": volume_size,
            "volume.size__gt": volume_size_gt,
            "volume.size__gte": volume_size_gte,
            "volume.size__lt": volume_size_lt,
            "volume.size__lte": volume_size_lte,
            "parameter_group_id": parameter_group_id,
        }
        return await self._list(limit=limit, offset=offset, filters=filters)

    async def list_all(self, **filters):
        return await self._collect(self.list, **filters)

    async def create(self, body: dict):
        return await self._call("POST", self.path, body=body)

    async def get(self, cluster_id: str):
        return await self._call("GET", self._path(cluster_id))

    async def update(self, cluster_id: str, body: dict):
        return await self._call("PATCH", self._path(cluster_id), body=body)

    async def resize(self, cluster_id: str, body: dict):
        return await self._call("POST", f"{self._path(cluster_id)}/resize", body=body)

    async def delete(self, cluster_id: str):
        return await self._call("DELETE", self._path(cluster_id))

    async def start(self, cluster_id: str):
        return await self._call("POST", f"{self._path(cluster_id)}/start")

    async def stop(self, cluster_id: str):
        return await self._call("POST", f"{self._path(cluster_id)}/stop")

    async def start_import_mode(self, cluster_id: str):
        return await self._call("POST", f"{self._path(cluster_id)}/start-import-mode")

    async def stop_import_mode(self, cluster_id: str):
        return await self._call("POST", f"{self._path(cluster_id)}/stop-import-mode")


class Replicas(DatabaseResource):
    path = "v2/replicas"

    async def list(self, *, limit=None, offset=None, source_id=None):
        return await self._list(limit=limit, offset=offset, filters={"source_id": source_id})

    async def list_all(self, *, source_id=None):
        return await self._all(filters={"source_id": source_id})

    async def get(self, replica_id: str):
        return await self._call("GET", self._path(replica_id))

    async def create(self, body: dict):
        return await self._call("POST", self.path, body=body)

    async def delete(self, replica_id: str):
        return await self._call("DELETE", self._path(replica_id))

    async def resize(self, replica_id: str, body: dict):
        return await self._call("POST", f"{self._path(replica_id)}/resize", body=body)

    async def start(self, replica_id: str):
        return await self._call("POST", f"{self._path(replica_id)}/start")

    async def stop(self, replica_id: str):
        return await self._call("POST", f"{self._path(replica_id)}/stop")


class DatabaseInstanceTypes(DatabaseResource):
    path = "v2/instance-types"

    async def list(self, *, limit=None, offset=None, status=None, engine_id=None, compatible_product=None):
        filters = {"status": status, "engine_id": engine_id, "compatible_product": compatible_product}
        return await self._list(limit=limit, offset=offset, filters=filters)

    async def list_all(self, *, status=None, engine_id=None, compatible_product=None):
        return await self._all(
            filters={"status": status, "engine_id": engine_id, "compatible_product": compatible_product}
        )

    async def get(self, instance_type_id: str):
        return await self._call("GET", self._path(instance_type_id))


class Engines(DatabaseResource):
    path = "v2/engines"

    async def list(self, *, limit=None, offset=None, status=None):
        return await self._list(limit=limit, offset=offset, filters={"status": status})

    async def list_all(self, *, status=None):
        return await self._all(filters={"status": status})

    async def get(self, engine_id: str):
        return await self._call("GET", self._path(engine_id))

    async def list_engine_parameters(self, engine_id: str, *, limit=None, offset=None, dynamic=None, modifiable=None):
        params = {
            "_limit": limit,
            "_offset": offset,
            "dynamic": str(dynamic).lower() if dynamic is not None else None,
            "modifiable": str(modifiable).lower() if modifiable is not None else None,
        }
        response = await self._call("GET", f"{self._path(engine_id)}/parameters", params=params)
        return response["results"]


class ParameterGroups(DatabaseResource):
    path = "v2/parameter-groups"

    async def list(self, *, limit=None, offset=None, type=None, engine_id=None):
        return await self._list(limit=limit, offset=offset, filters={"type": type, "engine_id": engine_id})

    async def list_all(self, *, type=None, engine_id=None):
        return await self._all(filters={"type": type, "engine_id": engine_id})

    async def create(self, body: dict):
        return await self._call("POST", self.path, body=body)

    async def get(self, group_id: str):
        return await self._call("GET", self._path(group_id))

    async def update(self, group_id: str, body: dict):
        return await self._call("PATCH", self._path(group_id), body=body)

    async def delete(self, group_id: str):
        return await self._call("DELETE", self._path(group_id))


class Parameters(DatabaseResource):
    def _path(self, group_id, parameter_id=None):
        path = f"v2/parameter-groups/{path_part(group_id, 'group_id')}/parameters"
        return path if parameter_id is None else f"{path}/{path_part(parameter_id, 'parameter_id')}"

    async def list(self, group_id: str, *, limit=None, offset=None):
        return await self._call("GET", self._path(group_id), params={"_limit": limit, "_offset": offset})

    async def list_all(self, group_id: str):
        return await self._list_all(self._path(group_id), page_size=25)

    async def create(self, group_id: str, body: dict):
        return await self._call("POST", self._path(group_id), body=body)

    async def update(self, group_id: str, parameter_id: str, body: dict):
        return await self._call("PATCH", self._path(group_id, parameter_id), body=body)

    async def delete(self, group_id: str, parameter_id: str):
        return await self._call("DELETE", self._path(group_id, parameter_id))
