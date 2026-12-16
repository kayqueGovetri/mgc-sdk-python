from urllib.parse import quote

from mgc.exceptions import ValidationError


def path_part(value: str | None, field: str = "id") -> str:
    if not value:
        raise ValidationError(field)
    return quote(value, safe="")


class RESTResource:
    def __init__(self, transport, base_path: str, *, global_: bool = False):
        self._transport = transport
        self._base_path = base_path.strip("/")
        self._global = global_

    async def _call(
        self, method: str, path: str, *, params=None, body=None, headers=None, project_id=None, request_id=None
    ):
        kwargs = {"global_": self._global}
        if params is not None:
            kwargs["params"] = {key: value for key, value in params.items() if value is not None}
        if body is not None:
            if not isinstance(body, dict):
                raise ValidationError("body", "must be a dictionary")
            kwargs["json"] = body
        if headers:
            kwargs["headers"] = headers
        if project_id:
            kwargs["project_id"] = project_id
        if request_id:
            kwargs["request_id"] = request_id
        return await self._transport.request(method, f"{self._base_path}/{path.lstrip('/')}", **kwargs)

    async def _list_all(self, path: str, *, filters=None, result_key="results", page_size=50):
        filters = dict(filters or {})
        items = []
        offset = 0
        while True:
            page = await self._call("GET", path, params={**filters, "_limit": page_size, "_offset": offset})
            batch = page[result_key]
            items.extend(batch)
            if len(batch) < page_size:
                return items
            offset += page_size

    async def _list_all_pages(self, path: str, *, filters=None):
        items = []
        page_number = 1
        while True:
            params = {**(filters or {}), "page": page_number, "items_per_page": 100}
            response = await self._call("GET", path, params=params)
            items.extend(response["result"])
            if page_number * 100 >= response["meta"]["page"]["total"]:
                return items
            page_number += 1
