"""S3-compatible object-storage adapter."""

import asyncio
import hashlib
import tempfile
from typing import BinaryIO, Protocol, cast

from botocore.exceptions import BotoCoreError, ClientError

from app.storage.base import (
    AsyncReadable,
    EmptyObjectError,
    ObjectTooLargeError,
    StorageError,
    StoredObject,
)

CHUNK_SIZE_BYTES = 1024 * 1024


class S3Client(Protocol):
    """Subset of the boto3 S3 client used by this adapter."""

    def head_bucket(self, *, Bucket: str) -> object: ...

    def create_bucket(self, **kwargs: object) -> object: ...

    def upload_fileobj(self, Fileobj: BinaryIO, Bucket: str, Key: str) -> None: ...

    def get_object(self, *, Bucket: str, Key: str) -> dict[str, object]: ...

    def delete_object(self, *, Bucket: str, Key: str) -> object: ...


class ReadableBody(Protocol):
    def read(self) -> bytes: ...


class S3ObjectStorage:
    """Store document bytes in MinIO or another S3-compatible service."""

    def __init__(self, client: S3Client, *, bucket_name: str, region: str) -> None:
        self._client = client
        self._bucket_name = bucket_name
        self._region = region

    async def initialize(self) -> None:
        try:
            await asyncio.to_thread(
                self._client.head_bucket, Bucket=self._bucket_name
            )
        except ClientError as exc:
            status = exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
            if status not in {404}:
                raise StorageError("S3 bucket check failed") from exc
            try:
                parameters: dict[str, object] = {"Bucket": self._bucket_name}
                if self._region != "us-east-1":
                    parameters["CreateBucketConfiguration"] = {
                        "LocationConstraint": self._region
                    }
                await asyncio.to_thread(self._client.create_bucket, **parameters)
            except (BotoCoreError, ClientError) as create_exc:
                if isinstance(create_exc, ClientError) and create_exc.response.get(
                    "Error", {}
                ).get("Code") in {"BucketAlreadyExists", "BucketAlreadyOwnedByYou"}:
                    return
                raise StorageError("S3 bucket creation failed") from create_exc
        except BotoCoreError as exc:
            raise StorageError("S3 bucket check failed") from exc

    async def save(
        self,
        source: AsyncReadable,
        *,
        key: str,
        max_size_bytes: int,
    ) -> StoredObject:
        self._validate_key(key)
        digest = hashlib.sha256()
        size_bytes = 0

        try:
            with tempfile.TemporaryFile("w+b") as temporary:
                while chunk := await source.read(CHUNK_SIZE_BYTES):
                    size_bytes += len(chunk)
                    if size_bytes > max_size_bytes:
                        raise ObjectTooLargeError
                    digest.update(chunk)
                    await asyncio.to_thread(temporary.write, chunk)

                if size_bytes == 0:
                    raise EmptyObjectError

                await asyncio.to_thread(temporary.seek, 0)
                await asyncio.to_thread(
                    self._client.upload_fileobj,
                    temporary,
                    self._bucket_name,
                    key,
                )
        except (EmptyObjectError, ObjectTooLargeError):
            raise
        except (BotoCoreError, ClientError, OSError) as exc:
            raise StorageError("S3 object upload failed") from exc

        return StoredObject(
            key=key,
            size_bytes=size_bytes,
            checksum_sha256=digest.hexdigest(),
        )

    async def read(self, key: str) -> bytes:
        self._validate_key(key)
        try:
            response = await asyncio.to_thread(
                self._client.get_object, Bucket=self._bucket_name, Key=key
            )
            body = cast(ReadableBody, response["Body"])
            return await asyncio.to_thread(body.read)
        except (BotoCoreError, ClientError, KeyError, AttributeError, OSError) as exc:
            raise StorageError("S3 object read failed") from exc

    async def delete(self, key: str) -> None:
        self._validate_key(key)
        try:
            await asyncio.to_thread(
                self._client.delete_object, Bucket=self._bucket_name, Key=key
            )
        except (BotoCoreError, ClientError) as exc:
            raise StorageError("S3 object deletion failed") from exc

    @staticmethod
    def _validate_key(key: str) -> None:
        if not key:
            raise StorageError("Storage key must not be empty")


MinioObjectStorage = S3ObjectStorage
