import os
from fastapi import APIRouter, Depends, Query, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.session import get_db
from app.models.enums import UserRole
from app.repositories.vehicle_category_repository import VehicleCategoryRepository
from app.repositories.vehicle_repository import VehicleRepository
from app.schemas.vehicle import (
    VehicleCategoryCreate,
    VehicleCategoryResponse,
    VehicleCategoryUpdate,
    VehicleCreate,
    VehicleResponse,
    VehicleUpdate,
)
from app.services.vehicle_category_service import VehicleCategoryService
from app.services.vehicle_image_storage import upload_vehicle_image_to_blob
from app.services.vehicle_service import VehicleService


router = APIRouter(tags=["Vehicles"])
IMAGE_FORMATS = {
    ".jpg": ("image/jpeg", lambda content: content.startswith(b"\xff\xd8\xff")),
    ".jpeg": ("image/jpeg", lambda content: content.startswith(b"\xff\xd8\xff")),
    ".png": ("image/png", lambda content: content.startswith(b"\x89PNG\r\n\x1a\n")),
    ".webp": ("image/webp", lambda content: content.startswith(b"RIFF") and content[8:12] == b"WEBP"),
}
VEHICLE_IMAGE_DIRECTORY = Path("app/static/images")


@router.get("/rental-plans")
def list_rental_plans(db: Session = Depends(get_db)):
    from app.repositories.rental_plan_repository import RentalPlanRepository

    return [
        {"id": plan.id, "name": plan.name, "duration_type": plan.duration_type.value}
        for plan in RentalPlanRepository(db).list_active()
    ]


def get_category_service(db: Session = Depends(get_db)) -> VehicleCategoryService:
    return VehicleCategoryService(VehicleCategoryRepository(db))


def get_vehicle_service(db: Session = Depends(get_db)) -> VehicleService:
    return VehicleService(VehicleRepository(db), VehicleCategoryRepository(db))


@router.get("/categories", response_model=list[VehicleCategoryResponse])
def list_categories(service: VehicleCategoryService = Depends(get_category_service)):
    return service.list()


@router.post("/categories", response_model=VehicleCategoryResponse, dependencies=[Depends(require_roles(UserRole.ADMIN))])
def create_category(payload: VehicleCategoryCreate, service: VehicleCategoryService = Depends(get_category_service)):
    return service.create(payload)


@router.get("/categories/{category_id}", response_model=VehicleCategoryResponse)
def get_category(category_id: int, service: VehicleCategoryService = Depends(get_category_service)):
    return service.get(category_id)


@router.patch("/categories/{category_id}", response_model=VehicleCategoryResponse, dependencies=[Depends(require_roles(UserRole.ADMIN))])
def update_category(category_id: int, payload: VehicleCategoryUpdate, service: VehicleCategoryService = Depends(get_category_service)):
    return service.update(category_id, payload)


@router.get("/vehicles", response_model=list[VehicleResponse])
def list_vehicles(
    status: str | None = Query(default=None),
    category_id: int | None = Query(default=None),
    service: VehicleService = Depends(get_vehicle_service),
):
    return service.list(status_filter=status, category_id=category_id)


@router.post("/vehicles", response_model=VehicleResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def create_vehicle(payload: VehicleCreate, service: VehicleService = Depends(get_vehicle_service)):
    return service.create(payload)


@router.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(vehicle_id: int, service: VehicleService = Depends(get_vehicle_service)):
    return service.get(vehicle_id)


@router.patch("/vehicles/{vehicle_id}", response_model=VehicleResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
def update_vehicle(vehicle_id: int, payload: VehicleUpdate, service: VehicleService = Depends(get_vehicle_service)):
    return service.update(vehicle_id, payload)


@router.post("/vehicles/{vehicle_id}/deactivate", response_model=VehicleResponse, dependencies=[Depends(require_roles(UserRole.ADMIN))])
def deactivate_vehicle(vehicle_id: int, service: VehicleService = Depends(get_vehicle_service)):
    return service.deactivate(vehicle_id)


async def store_vehicle_images(
    vehicle_id: int,
    files: list[UploadFile],
    replace: bool = False,
    service: VehicleService = Depends(get_vehicle_service),
):
    if not files:
        raise HTTPException(status_code=400, detail="Select at least one image.")
    if len(files) > 8:
        raise HTTPException(status_code=400, detail="Upload no more than 8 images at a time.")

    vehicle = service.get(vehicle_id)
    validated_uploads = []
    total_size = 0
    for uploaded_file in files:
        suffix = Path(uploaded_file.filename or "").suffix.lower()
        image_format = IMAGE_FORMATS.get(suffix)
        if image_format is None or uploaded_file.content_type != image_format[0]:
            raise HTTPException(status_code=400, detail="Use valid JPEG, PNG, or WebP images.")
        content = await uploaded_file.read()
        total_size += len(content)
        if len(content) > 5 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Each image must be no larger than 5 MB.")
        if not image_format[1](content):
            raise HTTPException(status_code=400, detail="Image contents do not match the file type.")
        validated_uploads.append((suffix, image_format[0], content))

    if total_size > 20 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Combined image size must not exceed 20 MB.")

    image_paths = [] if replace else list(vehicle.image_paths or [])
    if not replace and vehicle.image_path and vehicle.image_path not in image_paths:
        image_paths.insert(0, vehicle.image_path)

    on_vercel = os.getenv("VERCEL") == "1"
    if not on_vercel:
        VEHICLE_IMAGE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    for suffix, content_type, content in validated_uploads:
        if on_vercel:
            image_paths.append(
                await upload_vehicle_image_to_blob(vehicle_id, suffix, content_type, content)
            )
            continue

        image_name = f"{vehicle_id}-{uuid4().hex}{suffix}"
        (VEHICLE_IMAGE_DIRECTORY / image_name).write_bytes(content)
        image_paths.append(f"/static/images/{image_name}")

    return service.update(
        vehicle_id,
        VehicleUpdate(image_path=image_paths[0], image_paths=image_paths),
    )


@router.post("/vehicles/{vehicle_id}/image", response_model=VehicleResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
async def upload_vehicle_image(
    vehicle_id: int,
    file: UploadFile = File(...),
    replace: bool = Query(default=False),
    service: VehicleService = Depends(get_vehicle_service),
):
    return await store_vehicle_images(vehicle_id, [file], replace, service)


@router.post("/vehicles/{vehicle_id}/images", response_model=VehicleResponse, dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.STAFF))])
async def upload_vehicle_images(
    vehicle_id: int,
    files: list[UploadFile] = File(...),
    replace: bool = Query(default=False),
    service: VehicleService = Depends(get_vehicle_service),
):
    return await store_vehicle_images(vehicle_id, files, replace, service)
