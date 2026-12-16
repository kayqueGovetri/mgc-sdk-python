from __future__ import annotations

from typing import Any

from mgc.transport import Transport


class Images:
    """Manage compute image operations."""

    def __init__(self, transport: Transport):
        """Create an image resource client.

        Args:
            transport: Shared transport used to send API requests.
        """
        self._transport = transport

    async def list(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        sort: str | None = None,
        expand: list[str] | None = None,
        availability_zone: str | None = None,
    ) -> dict[str, Any]:
        """List available compute images.

        Args:
            limit: Maximum number of images to return.
            offset: Number of images to skip before returning results.
            sort: Optional API sort expression.
            expand: Optional related fields to expand in the response.

        Returns:
            Parsed API response containing image data.
        """

        params = {
            "_limit": limit,
            "_offset": offset,
        }

        if sort:
            params["_sort"] = sort

        if expand:
            params["expand"] = expand

        if availability_zone:
            params["availability-zone"] = availability_zone

        return await self._transport.get(
            "compute/v1/images",
            params=params,
        )

    async def list_all(self, *, sort=None, availability_zone=None):
        images = []
        offset = 0
        while True:
            page = await self.list(limit=50, offset=offset, sort=sort, availability_zone=availability_zone)
            batch = page["images"]
            images.extend(batch)
            if len(batch) < 50:
                return images
            offset += 50

    async def create_custom(self, body: dict, *, project_id=None):
        kwargs = {"project_id": project_id} if project_id else {}
        return await self._transport.post("compute/v1/images/custom", json=body, **kwargs)

    async def get_custom(self, image_id: str, *, project_id=None):
        from mgc.resources._rest import path_part

        kwargs = {"project_id": project_id} if project_id else {}
        return await self._transport.get(f"compute/v1/images/custom/{path_part(image_id)}", **kwargs)

    async def list_custom(self, *, limit=None, offset=None, sort=None, name=None, project_id=None):
        kwargs = {"project_id": project_id} if project_id else {}
        params = {"_limit": limit, "_offset": offset, "_sort": sort, "name": name}
        params = {key: value for key, value in params.items() if value is not None}
        return await self._transport.get("compute/v1/images/custom", params=params, **kwargs)

    async def delete_custom(self, image_id: str, *, project_id=None):
        from mgc.resources._rest import path_part

        kwargs = {"project_id": project_id} if project_id else {}
        return await self._transport.delete(f"compute/v1/images/custom/{path_part(image_id)}", **kwargs)

    async def update_custom(self, image_id: str, body: dict, *, project_id=None):
        from mgc.resources._rest import path_part

        kwargs = {"project_id": project_id} if project_id else {}
        return await self._transport.patch(f"compute/v1/images/custom/{path_part(image_id)}", json=body, **kwargs)
