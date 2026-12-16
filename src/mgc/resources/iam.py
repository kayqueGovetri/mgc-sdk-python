from mgc.resources._rest import RESTResource, path_part


class IAM:
    def __init__(self, transport):
        base = "/iam/api/v1"
        self.members = Members(transport, base, global_=True)
        self.roles = Roles(transport, base, global_=True)
        self.permissions = Permissions(transport, base, global_=True)
        self.access_control = AccessControl(transport, base, global_=True)
        self.service_accounts = ServiceAccounts(transport, base, global_=True)
        self.scopes = Scopes(transport, base, global_=True)


class Members(RESTResource):
    def __init__(self, transport, base_path, *, global_):
        super().__init__(transport, base_path, global_=global_)
        self.grants = MemberGrants(transport, base_path, global_=global_)

    async def list(self, *, email=None):
        return await self._call("GET", "members", params={"email": email})

    async def create(self, body: dict):
        return await self._call("POST", "members", body=body)

    async def delete(self, member_id: str):
        return await self._call("DELETE", f"members/{path_part(member_id, 'member_id')}")


class MemberGrants(RESTResource):
    async def get(self, member_id: str):
        return await self._call("GET", f"members/{path_part(member_id, 'member_id')}/grants")

    async def add(self, member_id: str, body: dict):
        return await self._call("PATCH", f"members/{path_part(member_id, 'member_id')}/grants", body=body)

    async def batch_update(self, body: dict):
        return await self._call("PATCH", "members/grants/batch", body=body)


class Roles(RESTResource):
    def _path(self, role_name=None):
        return "roles" if role_name is None else f"roles/{path_part(role_name, 'role_name')}"

    async def list(self, *, role_name=None):
        return await self._call("GET", "roles", params={"role_name": role_name})

    async def create(self, body: dict):
        return await self._call("POST", "roles", body=body)

    async def delete(self, role_name: str):
        return await self._call("DELETE", self._path(role_name))

    async def permissions(self, role_name: str):
        return await self._call("GET", f"{self._path(role_name)}/permissions")

    async def edit_permissions(self, role_name: str, body: dict):
        return await self._call("PATCH", f"{self._path(role_name)}/permissions", body=body)

    async def members(self, role_name: str):
        return await self._call("GET", f"{self._path(role_name)}/members")


class Permissions(RESTResource):
    async def products_and_permissions(self, *, product_name=None):
        return await self._call("GET", "permissions", params={"product_name": product_name})


class AccessControl(RESTResource):
    async def get(self):
        return await self._call("GET", "access-control")

    async def create(self, body: dict):
        return await self._call("POST", "access-control", body=body)

    async def update(self, body: dict):
        return await self._call("PATCH", "access-control", body=body)


class Scopes(RESTResource):
    async def groups_and_products_and_scopes(self):
        return await self._call("GET", "scopes")


class ServiceAccounts(RESTResource):
    def _path(self, service_account_id=None, api_key_id=None):
        path = "service-accounts"
        if service_account_id is not None:
            path += f"/{path_part(service_account_id, 'service_account_id')}"
        if api_key_id is not None:
            path += f"/api-keys/{path_part(api_key_id, 'api_key_id')}"
        return path

    async def list(self):
        return await self._call("GET", self._path())

    async def create(self, body: dict):
        return await self._call("POST", self._path(), body=body)

    async def delete(self, service_account_id: str):
        return await self._call("DELETE", self._path(service_account_id))

    async def edit(self, service_account_id: str, body: dict):
        return await self._call("PATCH", self._path(service_account_id), body=body)

    async def api_keys(self, service_account_id: str):
        return await self._call("GET", f"{self._path(service_account_id)}/api-keys")

    async def create_api_key(self, service_account_id: str, body: dict):
        return await self._call("POST", f"{self._path(service_account_id)}/api-keys", body=body)

    async def revoke_api_key(self, service_account_id: str, api_key_id: str):
        return await self._call("DELETE", self._path(service_account_id, api_key_id))

    async def edit_api_key(self, service_account_id: str, api_key_id: str, body: dict):
        return await self._call("PATCH", self._path(service_account_id, api_key_id), body=body)
