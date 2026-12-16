# Objects

Object Storage uses synchronous boto3 calls and separate S3 credentials.

```python
import os
from mgc.resources.object_storage.object_storage import ObjectStorage

storage = ObjectStorage(
    access_key=os.environ["MGC_OBJECT_STORAGE_ACCESS_KEY"],
    secret_key=os.environ["MGC_OBJECT_STORAGE_SECRET_KEY"],
)
try:
    storage.objects.upload("my-bucket", "hello.txt", b"hello", content_type="text/plain")
    data = storage.objects.download("my-bucket", "hello.txt")
    print(data)
finally:
    storage.close()
```

Available object methods: `upload`, `upload_stream`, `upload_dir`, `download`, `download_stream`, `download_all`, `list`, `list_all`, `delete`, `delete_all`, `metadata`, `list_versions`, `list_all_versions`, `get_presigned_url`, `copy`, `copy_all`, `lock_object`, `unlock_object`, `get_object_lock_status`, and `get_object_lock_info`.

`list` returns the raw S3 page. `list_all` walks continuation tokens and returns the `Contents` entries. `download_all` preserves object keys under the supplied destination directory, including the requested prefix. `delete_all` deletes every object matching the optional prefix; use a narrow prefix when possible.

Object and bucket locking use S3 Object Lock. Compliance retention cannot be shortened by S3; unlocking a retained object may fail until its retention date. See [service coverage](../../service-coverage.md).
