from __future__ import annotations

from typing import Literal

import boto3
from botocore.exceptions import ClientError

BucketACL = Literal[
    "private",
    "public-read",
    "public-read-write",
    "authenticated-read",
]

VersioningStatus = Literal["Enabled", "Suspended"]


class Buckets:
    def __init__(self, client: boto3.client, endpoint: str):
        self._client = client
        self._endpoint = endpoint.rstrip("/")

    def list(self) -> list[dict]:
        response = self._client.list_buckets()
        return response.get("Buckets", [])

    def create(self, name: str) -> None:
        self._client.create_bucket(Bucket=name)

    def delete(self, name: str, *, recursive: bool = False) -> None:
        if recursive:
            key_marker = version_marker = None
            while True:
                params = {"Bucket": name}
                if key_marker:
                    params["KeyMarker"] = key_marker
                if version_marker:
                    params["VersionIdMarker"] = version_marker
                page = self._client.list_object_versions(**params)
                objects = [
                    {"Key": item["Key"], "VersionId": item["VersionId"]}
                    for item in (*page.get("Versions", []), *page.get("DeleteMarkers", []))
                ]
                if objects:
                    self._client.delete_objects(Bucket=name, Delete={"Objects": objects, "Quiet": True})
                if not page.get("IsTruncated"):
                    break
                key_marker = page["NextKeyMarker"]
                version_marker = page.get("NextVersionIdMarker")
        self._client.delete_bucket(Bucket=name)

    def exists(self, name: str) -> bool:
        try:
            self._client.head_bucket(Bucket=name)
            return True
        except ClientError as error:
            if error.response["Error"]["Code"] in {"404", "NoSuchBucket", "NotFound"}:
                return False
            raise

    def get_acl(self, name: str) -> dict:
        return self._client.get_bucket_acl(
            Bucket=name,
        )

    def set_acl(
        self,
        name: str,
        acl: BucketACL,
    ) -> None:
        self._client.put_bucket_acl(
            Bucket=name,
            ACL=acl,
        )

    def get_cors(self, name: str) -> dict:
        return self._client.get_bucket_cors(
            Bucket=name,
        )

    def set_cors(
        self,
        name: str,
        rules: list[dict],
    ) -> None:
        self._client.put_bucket_cors(
            Bucket=name,
            CORSConfiguration={
                "CORSRules": rules,
            },
        )

    def delete_cors(self, name: str) -> None:
        self._client.delete_bucket_cors(
            Bucket=name,
        )

    def get_policy(self, name: str) -> dict:
        return self._client.get_bucket_policy(
            Bucket=name,
        )

    def set_policy(
        self,
        name: str,
        policy: str,
    ) -> None:
        self._client.put_bucket_policy(
            Bucket=name,
            Policy=policy,
        )

    def delete_policy(self, name: str) -> None:
        self._client.delete_bucket_policy(
            Bucket=name,
        )

    def get_versioning(self, name: str) -> dict:
        return self._client.get_bucket_versioning(
            Bucket=name,
        )

    def set_versioning(
        self,
        name: str,
        status: VersioningStatus,
    ) -> None:
        self._client.put_bucket_versioning(
            Bucket=name,
            VersioningConfiguration={
                "Status": status,
            },
        )

    def enable_versioning(self, name: str) -> None:
        self.set_versioning(name, "Enabled")

    def suspend_versioning(self, name: str) -> None:
        self.set_versioning(name, "Suspended")

    def get_versioning_status(self, name: str) -> dict:
        return self.get_versioning(name)

    def lock_bucket(self, name: str, validity: int, unit: str) -> None:
        if validity <= 0:
            raise ValueError("validity must be positive")
        unit = unit.lower()
        if unit not in {"days", "years"}:
            raise ValueError("unit must be days or years")
        retention = {"Mode": "COMPLIANCE", unit.capitalize(): validity}
        self._client.put_object_lock_configuration(
            Bucket=name,
            ObjectLockConfiguration={
                "ObjectLockEnabled": "Enabled",
                "Rule": {"DefaultRetention": retention},
            },
        )

    def unlock_bucket(self, name: str) -> None:
        self._client.put_object_lock_configuration(Bucket=name, ObjectLockConfiguration={})

    def get_bucket_lock_config(self, name: str) -> dict:
        try:
            response = self._client.get_object_lock_configuration(Bucket=name)
        except ClientError as error:
            if error.response["Error"]["Code"] == "ObjectLockConfigurationNotFoundError":
                return {"status": "Unlocked"}
            raise
        configuration = response.get("ObjectLockConfiguration", {})
        retention = configuration.get("Rule", {}).get("DefaultRetention")
        return {"status": "Locked" if retention else "Unlocked", "retention": retention}

    def get_bucket_lock_status(self, name: str) -> bool:
        return self.get_bucket_lock_config(name)["status"] == "Locked"

    def public_url(self, name: str) -> str:
        from urllib.parse import quote

        return f"{self._endpoint}/{quote(name, safe='')}"
