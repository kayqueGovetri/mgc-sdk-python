from mgc.resources._rest import RESTResource, path_part


class Network:
    def __init__(self, transport):
        base = "/network"
        self.vpcs = VPCs(transport, base)
        self.subnets = Subnets(transport, base)
        self.subnet_pools = SubnetPools(transport, base)
        self.ports = Ports(transport, base)
        self.security_groups = SecurityGroups(transport, base)
        self.rules = Rules(transport, base)
        self.public_ips = PublicIPs(transport, base)
        self.nat_gateways = NatGateways(transport, base)
        self.vpcs_routes = VPCsRoutes(transport, base)
        self.vpcs_peerings = VPCsPeerings(transport, base)


class VPCs(RESTResource):
    def _path(self, vpc_id=None):
        path = "v0/vpcs"
        return path if vpc_id is None else f"{path}/{path_part(vpc_id, 'vpc_id')}"

    async def list(self):
        return await self._call("GET", self._path())

    async def get(self, vpc_id: str):
        return await self._call("GET", self._path(vpc_id))

    async def create(self, body: dict):
        return await self._call("POST", "v1/vpcs", body=body)

    async def delete(self, vpc_id: str):
        return await self._call("DELETE", self._path(vpc_id))

    async def rename(self, vpc_id: str, name: str):
        path_part(name, "name")
        return await self._call("PATCH", f"{self._path(vpc_id)}/rename", body={"name": name})

    async def list_ports(self, vpc_id: str, *, detailed=False, limit=None, offset=None, sort=None):
        params = {"detailed": str(detailed).lower(), "_limit": limit, "_offset": offset, "_sort": sort}
        return await self._call("GET", f"{self._path(vpc_id)}/ports", params=params)

    async def create_port(self, vpc_id: str, body: dict, *, zone=None):
        return await self._call(
            "POST", f"{self._path(vpc_id)}/ports", body=body, headers={"x-zone": zone} if zone else None
        )

    async def list_public_ips(self, vpc_id: str):
        return await self._call("GET", f"{self._path(vpc_id)}/public_ips")

    async def create_public_ip(self, vpc_id: str, body: dict):
        return await self._call("POST", f"{self._path(vpc_id)}/public_ips", body=body)

    async def list_subnets(self, vpc_id: str):
        return await self._call("GET", f"{self._path(vpc_id)}/subnets")

    async def create_subnet(self, vpc_id: str, body: dict, *, zone=None):
        return await self._call(
            "POST", f"{self._path(vpc_id)}/subnets", body=body, headers={"x-zone": zone} if zone else None
        )


class SimpleNetworkResource(RESTResource):
    path = ""

    def _path(self, resource_id=None):
        return self.path if resource_id is None else f"{self.path}/{path_part(resource_id)}"

    async def list(self):
        return await self._call("GET", self.path)

    async def get(self, resource_id: str):
        return await self._call("GET", self._path(resource_id))

    async def delete(self, resource_id: str):
        return await self._call("DELETE", self._path(resource_id))


class Subnets(SimpleNetworkResource):
    path = "v0/subnets"

    async def list(self, vpc_id: str):
        return await self._call("GET", f"v0/vpcs/{path_part(vpc_id, 'vpc_id')}/subnets")

    async def update(self, subnet_id: str, body: dict):
        return await self._call("PATCH", self._path(subnet_id), body=body)


class Ports(SimpleNetworkResource):
    path = "v0/ports"

    async def update(self, port_id: str, body: dict):
        return await self._call("PATCH", self._path(port_id), body=body)

    async def attach_security_group(self, port_id: str, security_group_id: str):
        return await self._call(
            "POST", f"{self._path(port_id)}/attach/{path_part(security_group_id, 'security_group_id')}"
        )

    async def detach_security_group(self, port_id: str, security_group_id: str):
        return await self._call(
            "POST", f"{self._path(port_id)}/detach/{path_part(security_group_id, 'security_group_id')}"
        )


class SecurityGroups(SimpleNetworkResource):
    path = "v0/security_groups"

    async def create(self, body: dict):
        return await self._call("POST", self.path, body=body)


class Rules(RESTResource):
    def _path(self, rule_id):
        return f"v0/rules/{path_part(rule_id, 'rule_id')}"

    async def list(self, security_group_id: str):
        return await self._call("GET", f"v0/security_groups/{path_part(security_group_id, 'security_group_id')}/rules")

    async def get(self, rule_id: str):
        return await self._call("GET", self._path(rule_id))

    async def create(self, security_group_id: str, body: dict):
        return await self._call(
            "POST", f"v0/security_groups/{path_part(security_group_id, 'security_group_id')}/rules", body=body
        )

    async def delete(self, rule_id: str):
        return await self._call("DELETE", self._path(rule_id))


class PublicIPs(SimpleNetworkResource):
    path = "v0/public_ips"

    async def attach_to_port(self, public_ip_id: str, port_id: str):
        return await self._call("POST", f"{self._path(public_ip_id)}/attach/{path_part(port_id, 'port_id')}")

    async def detach_from_port(self, public_ip_id: str, port_id: str):
        return await self._call("POST", f"{self._path(public_ip_id)}/detach/{path_part(port_id, 'port_id')}")


class NatGateways(SimpleNetworkResource):
    path = "v1/nat_gateways"

    async def create(self, body: dict):
        return await self._call("POST", self.path, body=body)

    async def list(self, vpc_id: str, *, limit=None, offset=None, sort=None):
        path_part(vpc_id, "vpc_id")
        params = {"vpc_id": vpc_id, "_limit": limit, "_offset": offset, "_sort": sort}
        return await self._call("GET", self.path, params=params)


class SubnetPools(SimpleNetworkResource):
    path = "v0/subnetpools"

    async def list(self, *, limit=None, offset=None, sort=None):
        return await self._call("GET", self.path, params={"_limit": limit, "_offset": offset, "_sort": sort})

    async def create(self, body: dict):
        return await self._call("POST", self.path, body=body)

    async def book_cidr(self, subnet_pool_id: str, body: dict):
        return await self._call("POST", f"{self._path(subnet_pool_id)}/book_cidr", body=body)

    async def unbook_cidr(self, subnet_pool_id: str, body: dict):
        return await self._call("POST", f"{self._path(subnet_pool_id)}/unbook_cidr", body=body)


class VPCsRoutes(RESTResource):
    def _path(self, vpc_id, route_id=None):
        path = f"v1/vpcs/{path_part(vpc_id, 'vpc_id')}/route_table/routes"
        return path if route_id is None else f"{path}/{path_part(route_id, 'route_id')}"

    async def list(self, vpc_id: str, *, zone=None, sort=None, page=None, items_per_page=None):
        params = {"zone": zone, "sort": sort, "page": page, "items_per_page": items_per_page}
        return await self._call("GET", self._path(vpc_id), params=params)

    async def list_all(self, vpc_id: str, *, zone=None, sort=None):
        return await self._list_all_pages(self._path(vpc_id), filters={"zone": zone, "sort": sort})

    async def get(self, vpc_id: str, route_id: str):
        return await self._call("GET", self._path(vpc_id, route_id))

    async def create(self, vpc_id: str, body: dict):
        return await self._call("POST", self._path(vpc_id), body=body)

    async def delete(self, vpc_id: str, route_id: str):
        return await self._call("DELETE", self._path(vpc_id, route_id))


class VPCsPeerings(RESTResource):
    def _path(self, peering_id=None):
        path = "v1/vpcs_peerings"
        return path if peering_id is None else f"{path}/{path_part(peering_id, 'peering_id')}"

    async def list(self, *, vpc_id=None, sort=None, page=None, items_per_page=None):
        params = {"vpc_id": vpc_id, "sort": sort, "page": page, "items_per_page": items_per_page}
        return await self._call("GET", self._path(), params=params)

    async def list_all(self, *, vpc_id=None, sort=None):
        return await self._list_all_pages(self._path(), filters={"vpc_id": vpc_id, "sort": sort})

    async def get(self, peering_id: str):
        return await self._call("GET", self._path(peering_id))

    async def create(self, body: dict):
        return await self._call("POST", self._path(), body=body)

    async def delete(self, peering_id: str):
        return await self._call("DELETE", self._path(peering_id))
