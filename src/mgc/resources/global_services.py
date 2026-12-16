from mgc.exceptions import ValidationError
from mgc.resources._rest import RESTResource, path_part


class Audit:
    def __init__(self, transport):
        self.events = AuditEvents(transport, "/audit")
        self.event_types = AuditEventTypes(transport, "/audit")


class AuditEvents(RESTResource):
    @staticmethod
    def _filters(
        *, id=None, source_like=None, type_like=None, product_like=None, auth_id=None, tenant_id=None, data=None
    ):
        if data is not None and not isinstance(data, dict):
            raise ValidationError("data", "must be a dictionary")
        return {
            "id": id,
            "source__like": source_like,
            "type__like": type_like,
            "product__like": product_like,
            "authid": auth_id,
            "X-Tenant-ID": tenant_id,
            **{f"data.{key}": value for key, value in (data or {}).items()},
        }

    async def list(
        self,
        *,
        limit=None,
        offset=None,
        id=None,
        source_like=None,
        type_like=None,
        product_like=None,
        auth_id=None,
        tenant_id=None,
        data=None,
    ):
        filters = self._filters(
            id=id,
            source_like=source_like,
            type_like=type_like,
            product_like=product_like,
            auth_id=auth_id,
            tenant_id=tenant_id,
            data=data,
        )
        return await self._call("GET", "v0/events", params={**filters, "_limit": limit, "_offset": offset})

    async def list_all(
        self, *, id=None, source_like=None, type_like=None, product_like=None, auth_id=None, tenant_id=None, data=None
    ):
        filters = self._filters(
            id=id,
            source_like=source_like,
            type_like=type_like,
            product_like=product_like,
            auth_id=auth_id,
            tenant_id=tenant_id,
            data=data,
        )
        return await self._list_all("v0/events", filters=filters)


class AuditEventTypes(RESTResource):
    async def list(self, *, limit=None, offset=None, tenant_id=None):
        params = {"_limit": limit, "_offset": offset, "X-Tenant-ID": tenant_id}
        return await self._call("GET", "v0/event-types", params=params)

    async def list_all(self, *, tenant_id=None):
        return await self._list_all("v0/event-types", filters={"X-Tenant-ID": tenant_id})


class AvailabilityZones(RESTResource):
    def __init__(self, transport):
        super().__init__(transport, "/profile", global_=True)

    async def list(self, *, show_blocked=False):
        result = await self._call("GET", "v0/availability-zones", params={"show_is_blocked": str(show_blocked).lower()})
        return result["results"]


class SSHKeys(RESTResource):
    def __init__(self, transport):
        super().__init__(transport, "/profile", global_=True)

    async def list(self, *, limit=None, offset=None, sort=None):
        result = await self._call("GET", "v0/ssh-keys", params={"_limit": limit, "_offset": offset, "_sort": sort})
        return result["results"]

    async def create(self, *, name: str, key: str):
        path_part(name, "name")
        path_part(key, "key")
        return await self._call("POST", "v0/ssh-keys", body={"name": name, "key": key})

    async def get(self, key_id: str):
        return await self._call("GET", f"v0/ssh-keys/{path_part(key_id)}")

    async def delete(self, key_id: str):
        return await self._call("DELETE", f"v0/ssh-keys/{path_part(key_id)}")


class Tags:
    def __init__(self, transport):
        self.tags = TagItems(transport, "/tags", global_=True)
        self.values = TagValues(transport, "/tags", global_=True)
        self.resource_types = TagResourceTypes(transport, "/tags", global_=True)
        self.resources = TagResources(transport, "/tags", global_=True)


class TagItems(RESTResource):
    async def list(self, *, filters=None):
        return (await self._call("GET", "v0/tags", params=filters))["results"]

    async def get(self, name: str):
        return await self._call("GET", f"v0/tags/{path_part(name, 'name')}")

    async def create(self, body: dict):
        if not isinstance(body, dict):
            raise ValidationError("body", "must be a dictionary")
        path_part(body.get("name"), "name")
        return await self._call("POST", "v0/tags", body=body)

    async def update(self, name: str, body: dict):
        return await self._call("PATCH", f"v0/tags/{path_part(name, 'name')}", body=body)

    async def delete(self, name: str):
        return await self._call("DELETE", f"v0/tags/{path_part(name, 'name')}")


class TagValues(RESTResource):
    def _path(self, tag_name, value_name=None):
        path = f"v0/tags/{path_part(tag_name, 'tag_name')}/values"
        return path if value_name is None else f"{path}/{path_part(value_name, 'value_name')}"

    async def list(self, tag_name: str, *, filters=None):
        return (await self._call("GET", self._path(tag_name), params=filters))["results"]

    async def get(self, tag_name: str, value_name: str):
        return await self._call("GET", self._path(tag_name, value_name))

    async def create(self, tag_name: str, body: dict):
        if not isinstance(body, dict):
            raise ValidationError("body", "must be a dictionary")
        path_part(body.get("name"), "name")
        return await self._call("POST", self._path(tag_name), body=body)

    async def update(self, tag_name: str, value_name: str, body: dict):
        return await self._call("PATCH", self._path(tag_name, value_name), body=body)

    async def delete(self, tag_name: str, value_name: str):
        return await self._call("DELETE", self._path(tag_name, value_name))


class TagResourceTypes(RESTResource):
    async def list(self, *, filters=None):
        return (await self._call("GET", "v0/resource-types", params=filters))["results"]


class TagResources(RESTResource):
    async def list(self, *, filters=None):
        return (await self._call("GET", "v0/resources", params=filters))["results"]

    async def get(self, external_id: str):
        return await self._call("GET", f"v0/resources/{path_part(external_id, 'external_id')}")

    async def attach_tags(self, external_id: str, body: dict):
        return await self._call("POST", f"v0/resources/{path_part(external_id, 'external_id')}/tags", body=body)

    async def detach_tag(self, external_id: str, tag_name: str):
        path = f"v0/resources/{path_part(external_id, 'external_id')}/tags/{path_part(tag_name, 'tag_name')}"
        return await self._call("DELETE", path)
