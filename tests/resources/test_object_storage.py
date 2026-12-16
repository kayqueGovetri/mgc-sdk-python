from datetime import datetime, timezone
from io import BytesIO

from botocore.exceptions import ClientError

from mgc.resources.object_storage.buckets import Buckets
from mgc.resources.object_storage.objects import Objects


class FakeS3:
    def __init__(self):
        self.calls = []
        self.pages = []

    def list_objects_v2(self, **kwargs):
        self.calls.append(("list", kwargs))
        return self.pages.pop(0)

    def delete_object(self, **kwargs):
        self.calls.append(("delete", kwargs))

    def get_object(self, **kwargs):
        self.calls.append(("get", kwargs))
        return {"Body": BytesIO(b"contents")}

    def head_bucket(self, **kwargs):
        raise ClientError({"Error": {"Code": "403", "Message": "forbidden"}}, "HeadBucket")

    def put_object_lock_configuration(self, **kwargs):
        self.calls.append(("bucket-lock", kwargs))

    def get_object_lock_configuration(self, **kwargs):
        return {"ObjectLockConfiguration": {"Rule": {"DefaultRetention": {"Mode": "COMPLIANCE", "Days": 30}}}}

    def put_object_retention(self, **kwargs):
        self.calls.append(("object-lock", kwargs))

    def get_object_retention(self, **kwargs):
        return {"Retention": {"Mode": "COMPLIANCE", "RetainUntilDate": "2030-01-01"}}


def test_object_list_all_uses_continuation_token_and_delete_all():
    client = FakeS3()
    client.pages = [
        {"Contents": [{"Key": "a"}], "NextContinuationToken": "next"},
        {"Contents": [{"Key": "b"}]},
        {"Contents": [{"Key": "a"}], "NextContinuationToken": "next"},
        {"Contents": [{"Key": "b"}]},
    ]
    objects = Objects(client)

    assert [item["Key"] for item in objects.list_all("bucket")] == ["a", "b"]
    assert objects.delete_all("bucket") == ["a", "b"]
    assert client.calls[1] == (
        "list",
        {"Bucket": "bucket", "Prefix": "", "MaxKeys": 1000, "ContinuationToken": "next"},
    )
    assert client.calls[-2:] == [
        ("delete", {"Bucket": "bucket", "Key": "a"}),
        ("delete", {"Bucket": "bucket", "Key": "b"}),
    ]


def test_object_download_and_bucket_permission_error():
    client = FakeS3()
    objects = Objects(client)
    assert objects.download("bucket", "key", version_id="v1") == b"contents"
    assert client.calls == [("get", {"Bucket": "bucket", "Key": "key", "VersionId": "v1"})]

    buckets = Buckets(client, "https://br-se1.magaluobjects.com")
    assert buckets.public_url("my bucket") == "https://br-se1.magaluobjects.com/my%20bucket"
    try:
        buckets.exists("bucket")
    except ClientError as error:
        assert error.response["Error"]["Code"] == "403"
    else:
        raise AssertionError("permission errors must not look like a missing bucket")


def test_object_and_bucket_lock_calls():
    client = FakeS3()
    buckets = Buckets(client, "https://br-se1.magaluobjects.com")
    objects = Objects(client)
    buckets.lock_bucket("bucket", 30, "days")
    retention_date = datetime(2030, 1, 1, tzinfo=timezone.utc)
    objects.lock_object("bucket", "key", retention_date)

    assert buckets.get_bucket_lock_status("bucket") is True
    assert objects.get_object_lock_status("bucket", "key") is True
    assert client.calls == [
        (
            "bucket-lock",
            {
                "Bucket": "bucket",
                "ObjectLockConfiguration": {
                    "ObjectLockEnabled": "Enabled",
                    "Rule": {"DefaultRetention": {"Mode": "COMPLIANCE", "Days": 30}},
                },
            },
        ),
        (
            "object-lock",
            {
                "Bucket": "bucket",
                "Key": "key",
                "Retention": {"Mode": "COMPLIANCE", "RetainUntilDate": retention_date},
            },
        ),
    ]


def test_recursive_bucket_delete_removes_versions_and_delete_markers():
    class VersionedS3:
        def __init__(self):
            self.calls = []
            self.pages = [
                {
                    "Versions": [{"Key": "object", "VersionId": "v1"}],
                    "IsTruncated": True,
                    "NextKeyMarker": "object",
                    "NextVersionIdMarker": "v1",
                },
                {"DeleteMarkers": [{"Key": "object", "VersionId": "marker"}]},
            ]

        def list_object_versions(self, **kwargs):
            self.calls.append(("list", kwargs))
            return self.pages.pop(0)

        def delete_objects(self, **kwargs):
            self.calls.append(("delete-objects", kwargs))

        def delete_bucket(self, **kwargs):
            self.calls.append(("delete-bucket", kwargs))

    client = VersionedS3()
    Buckets(client, "https://br-se1.magaluobjects.com").delete("bucket", recursive=True)
    assert client.calls == [
        ("list", {"Bucket": "bucket"}),
        (
            "delete-objects",
            {
                "Bucket": "bucket",
                "Delete": {"Objects": [{"Key": "object", "VersionId": "v1"}], "Quiet": True},
            },
        ),
        ("list", {"Bucket": "bucket", "KeyMarker": "object", "VersionIdMarker": "v1"}),
        (
            "delete-objects",
            {
                "Bucket": "bucket",
                "Delete": {"Objects": [{"Key": "object", "VersionId": "marker"}], "Quiet": True},
            },
        ),
        ("delete-bucket", {"Bucket": "bucket"}),
    ]


def test_download_all_preserves_object_key_under_destination(tmp_path):
    class DownloadS3:
        def __init__(self):
            self.calls = []

        def list_objects_v2(self, **kwargs):
            return {"Contents": [{"Key": "reports/2026/data.csv"}]}

        def download_file(self, bucket, key, filename):
            self.calls.append((bucket, key, filename))

    client = DownloadS3()
    result = Objects(client).download_all("bucket", str(tmp_path), prefix="reports/")
    target = tmp_path / "reports" / "2026" / "data.csv"
    assert result == [str(target)]
    assert client.calls == [("bucket", "reports/2026/data.csv", str(target))]
