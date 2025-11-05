import os
import pytest
from io import BytesIO
from uuid import uuid4

from infra.storage.storage_factory import get_storage_adapter
from infra.storage.local_adapter import LocalAdapter
from core.ports.storage_adapter import StorageAdapter
from infra.storage.s3_adapter import S3Adapter
from infra.config.bunddle import settings

# def get_storage_adapter(env: str, settings= settings) -> StorageAdapter:
#     """Return the appropriate storage adapter based on environment."""
#     settings = settings.storage
#     if env == "local":
#         return LocalAdapter(base_path=settings.local_base_path)
#     elif env == "s3":
#         return S3Adapter(bucket_name=settings.s3_bucket_name)
#     raise ValueError(f"Unknown storage environment: {env}")

def test_local_adapter_upload_download_delete(tmp_path):
    adapter = LocalAdapter(base_path=str(tmp_path))
    project_id = uuid4()
    filename = "test.txt"
    content = b"hello world"

    # Upload
    url = adapter.upload(project_id, filename, BytesIO(content))
    assert tmp_path.joinpath(str(project_id), filename).exists()
    assert url.endswith(filename)

    # Download
    downloaded = adapter.download(project_id, filename)
    assert downloaded.read() == content

    # Delete
    adapter.delete(project_id, filename)
    assert not tmp_path.joinpath(str(project_id), filename).exists()


# def test_s3_adapter_real_upload_download_delete():
#     adapter = S3Adapter(bucket_name="my-agent-storage")
#     project_id = uuid4()
#     filename = "integration-test.txt"
#     content = b"real S3 integration test"

#     # Upload
#     url = adapter.upload(project_id, filename, BytesIO(content))
#     assert url.endswith(filename)

#     # Download
#     downloaded = adapter.download(project_id, filename)
#     assert downloaded.read() == content

#     # Delete
#     adapter.delete(project_id, filename)

#     # Confirm deletion
#     with pytest.raises(Exception):
#         adapter.download(project_id, filename)
