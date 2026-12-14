import asyncio
from io import BytesIO
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException, UploadFile
from starlette.datastructures import Headers

from app.api.dependencies import get_current_user
from app.api.routes import vehicles as vehicle_routes
from app.database.session import SessionLocal
from app.main import app
from app.repositories.vehicle_category_repository import VehicleCategoryRepository
from app.repositories.vehicle_repository import VehicleRepository
from app.schemas.vehicle import VehicleCategoryCreate, VehicleCreate, VehicleUpdate
from app.models.enums import UserRole, VehicleStatus
from app.models.vehicle import Vehicle
from app.models.vehicle_category import VehicleCategory
from app.services.vehicle_category_service import VehicleCategoryService
from app.services.vehicle_service import VehicleService


def test_vehicle_duplicate_registration_is_rejected():
    db = SessionLocal()
    try:
        category_service = VehicleCategoryService(VehicleCategoryRepository(db))
        category = category_service.create(
            VehicleCategoryCreate(name="Test Sedan", description="Test category", default_daily_rate=50)
        )
        vehicle_service = VehicleService(VehicleRepository(db), VehicleCategoryRepository(db))
        payload = VehicleCreate(
            category_id=category.id,
            registration_number="TEST-001",
            brand="Test",
            model="Sedan",
            manufacturing_year=2025,
            color="Black",
            transmission="Automatic",
            fuel_type="Petrol",
            seating_capacity=5,
            daily_rate=50,
        )

        vehicle = vehicle_service.create(payload)
        vehicle_service.update(
            vehicle.id,
            VehicleUpdate(
                image_path="/static/images/front.jpg",
                image_paths=["/static/images/front.jpg", "/static/images/side.jpg"],
            ),
        )
        db.refresh(vehicle)
        assert vehicle.image_path == "/static/images/front.jpg"
        assert vehicle.image_paths == ["/static/images/front.jpg", "/static/images/side.jpg"]
        with pytest.raises(HTTPException) as error:
            vehicle_service.create(payload)

        assert error.value.status_code == 409
    finally:
        for vehicle in db.query(Vehicle).filter(Vehicle.registration_number == "TEST-001").all():
            db.delete(vehicle)
        for category in db.query(VehicleCategory).filter(VehicleCategory.name == "Test Sedan").all():
            db.delete(category)
        db.commit()
        db.close()


def test_vehicle_and_category_listing_routes(client):
    category_response = client.get("/api/categories")
    vehicle_response = client.get("/api/vehicles")

    assert category_response.status_code == 200
    assert vehicle_response.status_code == 200


def test_vehicle_upload_persists_multiple_images(client, monkeypatch, tmp_path):
    db = SessionLocal()
    category = None
    vehicle = None
    try:
        category = VehicleCategory(name=f"Photo Test {uuid4().hex[:8]}", default_daily_rate=50)
        db.add(category)
        db.flush()
        vehicle = Vehicle(
            category_id=category.id,
            registration_number=f"PHOTO-{uuid4().hex[:8]}",
            brand="Photo",
            model="Test",
            manufacturing_year=2025,
            color="Black",
            transmission="Automatic",
            fuel_type="Petrol",
            seating_capacity=5,
            daily_rate=50,
            vehicle_status=VehicleStatus.AVAILABLE,
        )
        db.add(vehicle)
        db.commit()
        vehicle_id = vehicle.id

        monkeypatch.setattr(vehicle_routes, "VEHICLE_IMAGE_DIRECTORY", tmp_path)
        monkeypatch.setitem(
            app.dependency_overrides,
            get_current_user,
            lambda: SimpleNamespace(role=UserRole.ADMIN),
        )
        jpeg_bytes = b"\xff\xd8\xfftest image data"
        response = client.post(
            f"/api/vehicles/{vehicle_id}/images",
            files=[
                ("files", ("front.jpg", jpeg_bytes, "image/jpeg")),
                ("files", ("side.jpg", jpeg_bytes, "image/jpeg")),
            ],
        )

        assert response.status_code == 200, response.text
        result = response.json()
        assert len(result["image_paths"]) == 2
        assert result["image_path"] == result["image_paths"][0]
        assert all((tmp_path / path.rsplit("/", 1)[-1]).read_bytes() == jpeg_bytes for path in result["image_paths"])

        db.expire_all()
        saved_vehicle = db.get(Vehicle, vehicle_id)
        assert saved_vehicle.image_paths == result["image_paths"]

        replacement = client.post(
            f"/api/vehicles/{vehicle_id}/images?replace=true",
            files=[("files", ("replacement.jpg", jpeg_bytes, "image/jpeg"))],
        )
        assert replacement.status_code == 200, replacement.text
        replaced_paths = replacement.json()["image_paths"]
        assert len(replaced_paths) == 1
        assert replaced_paths[0] != result["image_paths"][0]
        db.expire_all()
        assert db.get(Vehicle, vehicle_id).image_paths == replaced_paths
    finally:
        if vehicle is not None:
            db.delete(vehicle)
        if category is not None:
            db.delete(category)
        db.commit()
        db.close()


def test_vehicle_upload_uses_blob_on_vercel(monkeypatch, tmp_path):
    blob_url = "https://example.blob.vercel-storage.com/vehicles/front.jpg"

    class FakeVehicleService:
        def get(self, vehicle_id):
            return SimpleNamespace(image_paths=[], image_path=None)

        def update(self, vehicle_id, payload):
            return payload

    async def upload_to_blob(vehicle_id, suffix, content_type, content):
        assert vehicle_id == 7
        assert suffix == ".jpg"
        assert content_type == "image/jpeg"
        return blob_url

    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setattr(vehicle_routes, "VEHICLE_IMAGE_DIRECTORY", tmp_path)
    monkeypatch.setattr(vehicle_routes, "upload_vehicle_image_to_blob", upload_to_blob)

    result = asyncio.run(
        vehicle_routes.store_vehicle_images(
            7,
            [
                UploadFile(
                    filename="front.jpg",
                    file=BytesIO(b"\xff\xd8\xfftest image data"),
                    headers=Headers({"content-type": "image/jpeg"}),
                )
            ],
            service=FakeVehicleService(),
        )
    )

    assert result.image_path == blob_url
    assert result.image_paths == [blob_url]
    assert list(tmp_path.iterdir()) == []
