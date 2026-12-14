import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.services import vehicle_image_storage


def test_upload_vehicle_image_to_blob_returns_public_url(monkeypatch):
    captured = {}

    async def put_blob(pathname, content, **options):
        captured.update(pathname=pathname, content=content, options=options)
        return SimpleNamespace(url="https://example.blob.vercel-storage.com/vehicle.jpg")

    monkeypatch.setattr(vehicle_image_storage.blob, "put_blob", put_blob)

    result = asyncio.run(
        vehicle_image_storage.upload_vehicle_image_to_blob(
            12,
            ".jpg",
            "image/jpeg",
            b"\xff\xd8\xfftest",
        )
    )

    assert result == "https://example.blob.vercel-storage.com/vehicle.jpg"
    assert captured["pathname"].startswith("vehicles/12/")
    assert captured["content"] == b"\xff\xd8\xfftest"
    assert captured["options"] == {
        "access": "public",
        "content_type": "image/jpeg",
        "add_random_suffix": True,
    }


@pytest.mark.parametrize(
    ("blob_error", "status_code"),
    [
        ("credentials", 503),
        ("upload", 502),
    ],
)
def test_upload_vehicle_image_to_blob_reports_storage_errors(monkeypatch, blob_error, status_code):
    error_type = (
        vehicle_image_storage.blob.BlobCredentialsError
        if blob_error == "credentials"
        else vehicle_image_storage.blob.BlobError
    )

    async def put_blob(*args, **kwargs):
        raise error_type("storage failure")

    monkeypatch.setattr(vehicle_image_storage.blob, "put_blob", put_blob)

    with pytest.raises(HTTPException) as error:
        asyncio.run(
            vehicle_image_storage.upload_vehicle_image_to_blob(
                12,
                ".jpg",
                "image/jpeg",
                b"\xff\xd8\xfftest",
            )
        )

    assert error.value.status_code == status_code
