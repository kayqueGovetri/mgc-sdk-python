from datetime import datetime
from pathlib import Path

from botocore.exceptions import ClientError


class Objects:
    """S3-compatible object operations using the configured boto3 client."""

    def __init__(self, client):
        self._client = client

    def upload(
        self, bucket: str, key: str, data: bytes, *, content_type="application/octet-stream", storage_class=None
    ):
        kwargs = {"Bucket": bucket, "Key": key, "Body": data, "ContentType": content_type}
        if storage_class:
            kwargs["StorageClass"] = storage_class
        self._client.put_object(**kwargs)

    def upload_stream(self, bucket: str, key: str, stream, *, content_type="application/octet-stream"):
        self._client.upload_fileobj(stream, bucket, key, ExtraArgs={"ContentType": content_type})

    def upload_dir(self, bucket: str, source_dir: str, *, prefix=""):
        source = Path(source_dir)
        if not source.is_dir():
            raise ValueError("source_dir must be a directory")
        uploaded = []
        for file in source.rglob("*"):
            if file.is_file():
                key = f"{prefix.rstrip('/')}/{file.relative_to(source).as_posix()}".lstrip("/")
                self._client.upload_file(str(file), bucket, key)
                uploaded.append(key)
        return uploaded

    def download(self, bucket: str, key: str, *, version_id=None) -> bytes:
        kwargs = {"Bucket": bucket, "Key": key}
        if version_id:
            kwargs["VersionId"] = version_id
        return self._client.get_object(**kwargs)["Body"].read()

    def download_stream(self, bucket: str, key: str, *, version_id=None):
        kwargs = {"Bucket": bucket, "Key": key}
        if version_id:
            kwargs["VersionId"] = version_id
        return self._client.get_object(**kwargs)["Body"]

    def download_all(self, bucket: str, destination_dir: str, *, prefix=""):
        destination = Path(destination_dir)
        downloaded = []
        for item in self.list_all(bucket, prefix=prefix):
            key = item["Key"]
            relative = key.lstrip("/")
            if not relative or ".." in Path(relative).parts:
                continue
            path = destination / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            self._client.download_file(bucket, key, str(path))
            downloaded.append(str(path))
        return downloaded

    def list(self, bucket: str, *, prefix="", limit=1000, continuation_token=None):
        kwargs = {"Bucket": bucket, "Prefix": prefix, "MaxKeys": limit}
        if continuation_token:
            kwargs["ContinuationToken"] = continuation_token
        return self._client.list_objects_v2(**kwargs)

    def list_all(self, bucket: str, *, prefix=""):
        objects = []
        token = None
        while True:
            page = self.list(bucket, prefix=prefix, continuation_token=token)
            objects.extend(page.get("Contents", []))
            token = page.get("NextContinuationToken")
            if not token:
                return objects

    def delete(self, bucket: str, key: str, *, version_id=None):
        kwargs = {"Bucket": bucket, "Key": key}
        if version_id:
            kwargs["VersionId"] = version_id
        self._client.delete_object(**kwargs)

    def delete_all(self, bucket: str, *, prefix=""):
        deleted = []
        for item in self.list_all(bucket, prefix=prefix):
            self.delete(bucket, item["Key"])
            deleted.append(item["Key"])
        return deleted

    def metadata(self, bucket: str, key: str, *, version_id=None):
        kwargs = {"Bucket": bucket, "Key": key}
        if version_id:
            kwargs["VersionId"] = version_id
        return self._client.head_object(**kwargs)

    def list_versions(self, bucket: str, key: str, *, key_marker=None, version_id_marker=None):
        kwargs = {"Bucket": bucket, "Prefix": key}
        if key_marker:
            kwargs["KeyMarker"] = key_marker
        if version_id_marker:
            kwargs["VersionIdMarker"] = version_id_marker
        return self._client.list_object_versions(**kwargs)

    def list_all_versions(self, bucket: str, key: str):
        versions = []
        key_marker = version_marker = None
        while True:
            page = self.list_versions(bucket, key, key_marker=key_marker, version_id_marker=version_marker)
            versions.extend(item for item in page.get("Versions", []) if item["Key"] == key)
            if not page.get("IsTruncated"):
                return versions
            key_marker = page["NextKeyMarker"]
            version_marker = page.get("NextVersionIdMarker")

    def get_presigned_url(self, bucket: str, key: str, *, expires_in=3600, method="get_object"):
        return self._client.generate_presigned_url(method, Params={"Bucket": bucket, "Key": key}, ExpiresIn=expires_in)

    def copy(self, source_bucket: str, source_key: str, destination_bucket: str, destination_key: str):
        self._client.copy_object(
            Bucket=destination_bucket,
            Key=destination_key,
            CopySource={"Bucket": source_bucket, "Key": source_key},
        )

    def copy_all(self, source_bucket: str, destination_bucket: str, *, source_prefix="", destination_prefix=""):
        copied = []
        for item in self.list_all(source_bucket, prefix=source_prefix):
            source_key = item["Key"]
            destination_key = (
                f"{destination_prefix.rstrip('/')}/{source_key.removeprefix(source_prefix).lstrip('/')}".lstrip("/")
            )
            self.copy(source_bucket, source_key, destination_bucket, destination_key)
            copied.append(destination_key)
        return copied

    def lock_object(self, bucket: str, key: str, retain_until_date: datetime):
        if retain_until_date.tzinfo is None:
            raise ValueError("retain_until_date must include a timezone")
        self._client.put_object_retention(
            Bucket=bucket,
            Key=key,
            Retention={"Mode": "COMPLIANCE", "RetainUntilDate": retain_until_date},
        )

    def unlock_object(self, bucket: str, key: str):
        self._client.put_object_retention(Bucket=bucket, Key=key, Retention={}, BypassGovernanceRetention=True)

    def get_object_lock_info(self, bucket: str, key: str):
        try:
            response = self._client.get_object_retention(Bucket=bucket, Key=key)
        except ClientError as error:
            if error.response["Error"]["Code"] == "NoSuchObjectLockConfiguration":
                return {"locked": False}
            raise
        retention = response.get("Retention", {})
        return {
            "locked": bool(retention.get("Mode")),
            "mode": retention.get("Mode"),
            "retain_until_date": retention.get("RetainUntilDate"),
        }

    def get_object_lock_status(self, bucket: str, key: str) -> bool:
        return self.get_object_lock_info(bucket, key)["locked"]
