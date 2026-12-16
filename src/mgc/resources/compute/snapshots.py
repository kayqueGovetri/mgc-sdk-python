from __future__ import annotations

from typing import Any

from mgc.transport import Transport


class Snapshots:
    """Manage compute snapshot operations."""

    def __init__(self, transport: Transport):
        """Create a snapshot resource client.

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
    ) -> dict[str, Any]:
        """List snapshots.

        Args:
            limit: Maximum number of snapshots to return.
            offset: Number of snapshots to skip before returning results.
            sort: Optional API sort expression.
            expand: Optional related fields to expand in the response.

        Returns:
            Parsed API response containing snapshot data.
        """

        params = {
            "_limit": limit,
            "_offset": offset,
        }

        if sort:
            params["_sort"] = sort

        if expand:
            params["expand"] = expand

        return await self._transport.get(
            "compute/v1/snapshots",
            params=params,
        )

    async def get(
        self,
        snapshot_id: str,
        *,
        expand: list[str] | None = None,
    ) -> dict[str, Any]:
        """Get a snapshot by ID.

        Args:
            snapshot_id: ID of the snapshot to retrieve.
            expand: Optional related fields to expand in the response.

        Returns:
            Parsed API response containing snapshot data.
        """

        params = {}

        if expand:
            params["expand"] = expand

        return await self._transport.get(
            f"compute/v1/snapshots/{snapshot_id}",
            params=params,
        )

    async def create(
        self,
        *,
        instance_id: str,
        name: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Create a snapshot from a virtual machine.

        Args:
            instance_id: ID of the source virtual machine.
            name: Optional name for the snapshot.
            description: Optional description for the snapshot.

        Returns:
            Parsed API response containing the created snapshot data.
        """

        payload = {
            "instance_id": instance_id,
        }

        if name:
            payload["name"] = name

        if description:
            payload["description"] = description

        return await self._transport.post(
            "compute/v1/snapshots",
            json=payload,
        )

    async def delete(
        self,
        snapshot_id: str,
    ) -> None:
        """Delete a snapshot.

        Args:
            snapshot_id: ID of the snapshot to delete.
        """

        await self._transport.delete(
            f"compute/v1/snapshots/{snapshot_id}",
        )

    async def restore(
        self,
        snapshot_id: str,
        body: dict,
    ) -> dict[str, Any]:
        """Restore a snapshot.

        Args:
            snapshot_id: ID of the snapshot to restore.
            body: New instance settings, including name and machine_type.

        Returns:
            Parsed API response containing restore data.
        """

        return await self._transport.post(
            f"compute/v1/snapshots/{snapshot_id}",
            json=body,
        )

    async def list_all(self, *, sort=None, expand=None):
        snapshots = []
        offset = 0
        while True:
            page = await self.list(limit=50, offset=offset, sort=sort, expand=expand)
            batch = page["snapshots"]
            snapshots.extend(batch)
            if len(batch) < 50:
                return snapshots
            offset += 50

    async def rename(self, snapshot_id: str, name: str):
        from mgc.resources._rest import path_part

        path_part(name, "name")
        return await self._transport.patch(f"compute/v1/snapshots/{path_part(snapshot_id)}/rename", json={"name": name})

    async def copy(self, snapshot_id: str, destination_region: str):
        from mgc.resources._rest import path_part

        path_part(destination_region, "destination_region")
        return await self._transport.post(
            f"compute/v1/snapshots/{path_part(snapshot_id)}/copy",
            json={"destination_region": destination_region},
        )

    async def create_from_instance(
        self,
        *,
        instance_id: str,
        name: str | None = None,
    ) -> dict[str, Any]:
        """Create a snapshot from a virtual machine instance.

        Args:
            instance_id: ID of the source virtual machine.
            name: Optional name for the snapshot.

        Returns:
            Parsed API response containing the created snapshot data.
        """

        payload = {
            "instance_id": instance_id,
        }

        if name:
            payload["name"] = name

        return await self._transport.post(
            "compute/v1/snapshots",
            json=payload,
        )
