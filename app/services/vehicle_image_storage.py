from uuid import uuid4

from fastapi import HTTPException
from vercel import blob


async def upload_vehicle_image_to_blob(
    vehicle_id: int,
    suffix: str,
    content_type: str,
    content: bytes,
) -> str:
    pathname = f"vehicles/{vehicle_id}/{uuid4().hex}{suffix}"
    try:
        result = await blob.put_blob(
            pathname,
            content,
            access="public",
            content_type=content_type,
            add_random_suffix=True,
        )
    except blob.BlobCredentialsError as exc:
        raise HTTPException(
            status_code=503,
            detail="Vehicle photo storage is not connected. Connect a Vercel Blob store and redeploy.",
        ) from exc
    except blob.BlobError as exc:
        raise HTTPException(
            status_code=502,
            detail="Vercel Blob could not store the photo. Check the Blob store access setting and try again.",
        ) from exc

    return result.url
