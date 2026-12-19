"""Unit tests for the S3-compatible object-storage adapter."""

import hashlib
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
from botocore.exceptions import ClientError
from pydantic import SecretStr

from app.config.settings import Settings
from app.storage.base import EmptyObjectError, ObjectTooLargeError, StorageError
from app.storage.factory import create_object_storage
from app.storage.s3 import S3ObjectStorage


def test_aws_s3_client_uses_sdk_endpoint_and_credentials() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://localhost/test",
        storage_backend="s3",
        s3_endpoint_url="http://minio:9000",
        s3_access_key_id=SecretStr("minio-user"),
        s3_secret_access_key=SecretStr("minio-password"),
        s3_region="ap-northeast-1",
    )

    with patch("app.storage.factory.boto3.client") as client:
        create_object_storage(settings)

    client.assert_called_once_with("s3", region_name="ap-northeast-1")


def test_minio_client_uses_configured_endpoint_and_credentials() -> None:
    settings = Settings(
        database_url="postgresql+asyncpg://localhost/test",
        storage_backend="minio",
        s3_endpoint_url="http://minio:9000",
        s3_access_key_id=SecretStr("minio-user"),
        s3_secret_access_key=SecretStr("minio-password"),
        s3_region="us-east-1",
    )

    with patch("app.storage.factory.boto3.client") as client:
        create_object_storage(settings)

    args, kwargs = client.call_args
    assert args == ("s3",)
    assert kwargs["endpoint_url"] == "http://minio:9000"
    assert kwargs["aws_access_key_id"] == "minio-user"
    assert kwargs["aws_secret_access_key"] == "minio-password"
    assert kwargs["region_name"] == "us-east-1"
    assert kwargs["config"].s3 == {"addressing_style": "path"}


class MemoryStream:
    def __init__(self, content: bytes) -> None:
        self._content = content
        self._position = 0

    async def read(self, size: int = -1) -> bytes:
        if self._position >= len(self._content):
            return b""
        end = len(self._content) if size < 0 else self._position + size
        chunk = self._content[self._position : end]
        self._position = end
        return chunk


@pytest.mark.asyncio
async def test_save_uploads_content_and_returns_metadata() -> None:
    client = MagicMock()
    uploaded = b""

    def capture_upload(fileobj: BytesIO, bucket: str, key: str) -> None:
        nonlocal uploaded
        uploaded = fileobj.read()

    client.upload_fileobj.side_effect = capture_upload
    storage = S3ObjectStorage(client, bucket_name="documents", region="us-east-1")
    content = b"document content"

    stored = await storage.save(
        MemoryStream(content), key="documents/example.pdf", max_size_bytes=1024
    )

    assert uploaded == content
    assert stored.size_bytes == len(content)
    assert stored.checksum_sha256 == hashlib.sha256(content).hexdigest()
    client.upload_fileobj.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("content", "limit", "expected_error"),
    [(b"", 10, EmptyObjectError), (b"too large", 3, ObjectTooLargeError)],
)
async def test_save_rejects_invalid_content_without_uploading(
    content: bytes, limit: int, expected_error: type[Exception]
) -> None:
    client = MagicMock()
    storage = S3ObjectStorage(client, bucket_name="documents", region="us-east-1")

    with pytest.raises(expected_error):
        await storage.save(MemoryStream(content), key="object", max_size_bytes=limit)

    client.upload_fileobj.assert_not_called()


@pytest.mark.asyncio
async def test_read_and_delete_use_configured_bucket() -> None:
    client = MagicMock()
    client.get_object.return_value = {"Body": BytesIO(b"stored bytes")}
    storage = S3ObjectStorage(client, bucket_name="documents", region="us-east-1")

    assert await storage.read("document.pdf") == b"stored bytes"
    await storage.delete("document.pdf")

    client.get_object.assert_called_once_with(Bucket="documents", Key="document.pdf")
    client.delete_object.assert_called_once_with(
        Bucket="documents", Key="document.pdf"
    )


@pytest.mark.asyncio
async def test_initialize_creates_missing_bucket() -> None:
    client = MagicMock()
    client.head_bucket.side_effect = ClientError(
        {"Error": {"Code": "404"}, "ResponseMetadata": {"HTTPStatusCode": 404}},
        "HeadBucket",
    )
    storage = S3ObjectStorage(client, bucket_name="documents", region="us-east-1")

    await storage.initialize()

    client.create_bucket.assert_called_once_with(Bucket="documents")


@pytest.mark.asyncio
async def test_client_failure_is_exposed_as_storage_error() -> None:
    client = MagicMock()
    client.get_object.side_effect = ClientError(
        {"Error": {"Code": "NoSuchKey"}}, "GetObject"
    )
    storage = S3ObjectStorage(client, bucket_name="documents", region="us-east-1")

    with pytest.raises(StorageError, match="read failed"):
        await storage.read("missing.pdf")
