from mgc.resources._rest import RESTResource, path_part


class ContainerRegistry:
    def __init__(self, transport):
        base = "/container-registry"
        self.registries = Registries(transport, base)
        self.repositories = Repositories(transport, base)
        self.images = RegistryImages(transport, base)
        self.credentials = Credentials(transport, base)
        self.proxy_caches = ProxyCaches(transport, base)
        self.users = RegistryUsers(transport, base)
        self.members = RegistryMembers(transport, base)
        self.scans = RegistryScans(transport, base)


class Registries(RESTResource):
    async def create(self, body: dict):
        return await self._call("POST", "v0/registries", body=body)

    async def list(self, *, limit=None, offset=None, sort=None):
        return await self._call("GET", "v0/registries", params={"_limit": limit, "_offset": offset, "_sort": sort})

    async def list_all(self, *, sort=None):
        return await self._list_all("v0/registries", filters={"_sort": sort})

    async def get(self, registry_id: str):
        return await self._call("GET", f"v0/registries/{path_part(registry_id, 'registry_id')}")

    async def delete(self, registry_id: str):
        return await self._call("DELETE", f"v0/registries/{path_part(registry_id, 'registry_id')}")


class Repositories(RESTResource):
    def _path(self, registry_id, repository_name=None, *, by_id=False):
        version = "v1" if by_id else "v0"
        path = f"{version}/registries/{path_part(registry_id, 'registry_id')}/repositories"
        return path if repository_name is None else f"{path}/{path_part(repository_name, 'repository_name')}"

    async def list(self, registry_id: str, *, limit=None, offset=None, sort=None):
        return await self._call(
            "GET", self._path(registry_id), params={"_limit": limit, "_offset": offset, "_sort": sort}
        )

    async def list_all(self, registry_id: str, *, sort=None):
        return await self._list_all(self._path(registry_id), filters={"_sort": sort})

    async def get(self, registry_id: str, repository_name: str):
        return await self._call("GET", self._path(registry_id, repository_name))

    async def get_by_id(self, registry_id: str, repository_id: str):
        return await self._call("GET", self._path(registry_id, repository_id, by_id=True))

    async def delete(self, registry_id: str, repository_name: str):
        return await self._call("DELETE", self._path(registry_id, repository_name))


class RegistryImages(RESTResource):
    def _path(self, registry_id, repository_name, digest_or_tag=None):
        path = self._base_path_for_images(registry_id, repository_name)
        return path if digest_or_tag is None else f"{path}/{path_part(digest_or_tag, 'digest_or_tag')}"

    @staticmethod
    def _base_path_for_images(registry_id, repository_name):
        return (
            f"v0/registries/{path_part(registry_id, 'registry_id')}"
            f"/repositories/{path_part(repository_name, 'repository_name')}/images"
        )

    async def list(self, registry_id: str, repository_name: str, *, limit=None, offset=None, sort=None, expand=None):
        params = {"_limit": limit, "_offset": offset, "_sort": sort, "expand": expand}
        return await self._call("GET", self._path(registry_id, repository_name), params=params)

    async def list_all(self, registry_id: str, repository_name: str, *, sort=None, expand=None):
        return await self._list_all(self._path(registry_id, repository_name), filters={"_sort": sort, "expand": expand})

    async def get(self, registry_id: str, repository_name: str, digest_or_tag: str):
        return await self._call("GET", self._path(registry_id, repository_name, digest_or_tag))

    async def delete(self, registry_id: str, repository_name: str, digest_or_tag: str):
        return await self._call("DELETE", self._path(registry_id, repository_name, digest_or_tag))


class Credentials(RESTResource):
    async def get(self):
        return await self._call("GET", "v0/credentials")

    async def reset_password(self):
        return await self._call("POST", "v0/credentials/password")


class ProxyCaches(RESTResource):
    def _path(self, cache_id=None):
        return "v0/proxy-caches" if cache_id is None else f"v0/proxy-caches/{path_part(cache_id, 'cache_id')}"

    async def list(self, *, limit=None, offset=None, sort=None):
        return await self._call("GET", self._path(), params={"_limit": limit, "_offset": offset, "_sort": sort})

    async def list_all(self, *, sort=None):
        return await self._list_all(self._path(), filters={"_sort": sort})

    async def create(self, body: dict):
        return await self._call("POST", self._path(), body=body)

    async def delete(self, cache_id: str):
        return await self._call("DELETE", self._path(cache_id))

    async def update(self, cache_id: str, body: dict):
        return await self._call("PATCH", self._path(cache_id), body=body)

    async def get(self, cache_id: str):
        return await self._call("GET", self._path(cache_id))

    async def list_status(self, cache_id: str):
        return await self._call("GET", f"{self._path(cache_id)}/status")

    async def create_status(self, body: dict):
        return await self._call("POST", f"{self._path()}/status", body=body)


class RegistryUsers(RESTResource):
    async def create(self):
        return await self._call("POST", "v0/users")

    async def get(self):
        return await self._call("GET", "v0/users")

    async def delete(self, user_id: str):
        return await self._call("DELETE", f"v0/users/{path_part(user_id, 'user_id')}")


class RegistryMembers(RESTResource):
    def _path(self, registry_id, member_id=None):
        path = f"v0/registries/{path_part(registry_id, 'registry_id')}/members"
        return path if member_id is None else f"{path}/{path_part(member_id, 'member_id')}"

    async def add(self, registry_id: str, body: dict):
        return await self._call("POST", self._path(registry_id), body=body)

    async def list(self, registry_id: str, *, limit=None, offset=None, sort=None):
        return await self._call(
            "GET", self._path(registry_id), params={"_limit": limit, "_offset": offset, "_sort": sort}
        )

    async def list_all(self, registry_id: str, *, sort=None):
        return await self._list_all(self._path(registry_id), filters={"_sort": sort})

    async def get(self, registry_id: str, member_id: str):
        return await self._call("GET", self._path(registry_id, member_id))

    async def update(self, registry_id: str, member_id: str, body: dict):
        return await self._call("PATCH", self._path(registry_id, member_id), body=body)

    async def delete(self, registry_id: str, member_id: str):
        return await self._call("DELETE", self._path(registry_id, member_id))


class RegistryScans(RESTResource):
    def _image_path(self, registry_id, repository_id, digest_or_tag):
        return (
            f"v1/registries/{path_part(registry_id, 'registry_id')}"
            f"/repositories/{path_part(repository_id, 'repository_id')}"
            f"/images/{path_part(digest_or_tag, 'digest_or_tag')}/scans"
        )

    async def schedule(self, registry_id: str, repository_id: str, digest_or_tag: str):
        return await self._call("POST", self._image_path(registry_id, repository_id, digest_or_tag))

    async def list_by_image(self, registry_id: str, repository_id: str, digest_or_tag: str, *, filters=None):
        return await self._call("GET", self._image_path(registry_id, repository_id, digest_or_tag), params=filters)

    async def list_by_image_all(self, registry_id: str, repository_id: str, digest_or_tag: str, *, filters=None):
        return await self._list_all(self._image_path(registry_id, repository_id, digest_or_tag), filters=filters)

    async def get(self, scan_id: str):
        return await self._call("GET", f"v1/scans/{path_part(scan_id, 'scan_id')}")

    async def list_vulnerabilities(self, scan_id: str, *, filters=None):
        return await self._call("GET", f"v1/scans/{path_part(scan_id, 'scan_id')}/vulnerabilities", params=filters)

    async def list_vulnerabilities_all(self, scan_id: str, *, filters=None):
        return await self._list_all(f"v1/scans/{path_part(scan_id, 'scan_id')}/vulnerabilities", filters=filters)

    async def stop(self, scan_id: str):
        return await self._call("POST", f"v1/scans/{path_part(scan_id, 'scan_id')}/stop")
