"""Object-storage adapter construction."""

import boto3
from botocore.config import Config

from app.config.settings import Settings
from app.storage.base import ObjectStorage
from app.storage.local import LocalObjectStorage
from app.storage.s3 import S3ObjectStorage


def create_object_storage(settings: Settings) -> ObjectStorage:
    """Create the configured storage adapter for an API or Worker process."""

    if settings.storage_backend == "local":
        return LocalObjectStorage(settings.upload_directory)

    if settings.storage_backend == "minio":
        client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key_id.get_secret_value(),
            aws_secret_access_key=settings.s3_secret_access_key.get_secret_value(),
            region_name=settings.s3_region,
            config=Config(s3={"addressing_style": "path"}),
        )
    else:
        client = boto3.client("s3", region_name=settings.s3_region)

    return S3ObjectStorage(
        client,
        bucket_name=settings.s3_bucket_name,
        region=settings.s3_region,
    )
