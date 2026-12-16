from mgc.resources._rest import RESTResource, path_part


class VolumeTypes(RESTResource):
    async def list(
        self, *, limit=None, offset=None, sort=None, name=None, availability_zone=None, allows_encryption=None
    ):
        params = {
            "_limit": limit,
            "_offset": offset,
            "_sort": sort,
            "name": name,
            "availability-zone": availability_zone,
            "allows-encryption": str(allows_encryption).lower() if allows_encryption is not None else None,
        }
        return await self._call("GET", "v1/volume-types", params=params)

    async def list_all(self, *, sort=None, name=None, availability_zone=None, allows_encryption=None):
        types = []
        offset = 0
        while True:
            page = await self.list(
                limit=50,
                offset=offset,
                sort=sort,
                name=name,
                availability_zone=availability_zone,
                allows_encryption=allows_encryption,
            )
            batch = page["types"]
            types.extend(batch)
            if len(batch) < 50:
                return types
            offset += 50


class Schedulers(RESTResource):
    async def list(self, *, limit=None, offset=None, sort=None, expand=None, project_id=None):
        params = {"_limit": limit, "_offset": offset, "_sort": sort}
        if expand:
            params["expand"] = expand
        return await self._call("GET", "v1/schedulers", params=params, project_id=project_id)

    async def list_all(self, *, sort=None, expand=None, project_id=None):
        schedulers = []
        offset = 0
        while True:
            page = await self.list(limit=50, offset=offset, sort=sort, expand=expand, project_id=project_id)
            batch = page["schedulers"]
            schedulers.extend(batch)
            if len(batch) < 50:
                return schedulers
            offset += 50

    async def create(self, body: dict, *, project_id=None):
        return await self._call("POST", "v1/schedulers", body=body, project_id=project_id)

    async def get(self, scheduler_id: str, *, expand=None, project_id=None):
        return await self._call(
            "GET", f"v1/schedulers/{path_part(scheduler_id)}", params={"expand": expand}, project_id=project_id
        )

    async def delete(self, scheduler_id: str, *, project_id=None):
        return await self._call("DELETE", f"v1/schedulers/{path_part(scheduler_id)}", project_id=project_id)

    async def attach_volume(self, scheduler_id: str, body: dict, *, project_id=None):
        return await self._call(
            "POST", f"v1/schedulers/{path_part(scheduler_id)}/attach", body=body, project_id=project_id
        )

    async def detach_volume(self, scheduler_id: str, body: dict, *, project_id=None):
        return await self._call(
            "POST", f"v1/schedulers/{path_part(scheduler_id)}/detach", body=body, project_id=project_id
        )
