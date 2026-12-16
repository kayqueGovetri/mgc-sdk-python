# Migration notes

The current development branch changes several behaviors from the 0.0.3 codebase:

- The northeast region value is `br-ne1` instead of `br-ne-1`.
- Block Storage requests use `/volume/v1/...` rather than `/block-storage/v1/...`.
- Virtual machine creation uses `/compute/v1/instances`; list and get send `x-api-version: 1.1` and comma-separated `expand` values.
- HTTP failures now raise `HTTPError` with `status_code`, `body`, and `request_id`; exhausted retries raise `RetryError`. Code that inspected a generic `Exception.args` payload should catch these types instead.
- `Client` accepts either `api_key` or `jwt_token`, but not both. Object Storage requires separate S3 credentials. To access it through `Client`, pass both `object_storage_access_key` and `object_storage_secret_key`; otherwise construct `ObjectStorage` directly.
- `ClientConfig.timeout` defaults to 900 seconds, matching the Go SDK. Override it for shorter application deadlines.
- `Client.request_scope(project_id=..., request_id=...)` sets task-local headers for calls that do not expose those values as arguments.
- `object_storage.buckets.delete(name, recursive=True)` now removes current objects and version history before deleting the bucket. Use the default `recursive=False` when you only intend to delete an empty bucket.

`compute.backups` remains available as a Python-specific service. New services use snake_case names and dictionary request or response bodies.
