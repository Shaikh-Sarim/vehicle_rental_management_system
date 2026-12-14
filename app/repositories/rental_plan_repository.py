from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.rental_plan import RentalPlan


class RentalPlanRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, plan_id: int) -> RentalPlan | None:
        return self.db.get(RentalPlan, plan_id)

    def list_active(self) -> list[RentalPlan]:
        statement = select(RentalPlan).where(RentalPlan.is_active.is_(True)).order_by(RentalPlan.id)
        return list(self.db.scalars(statement))
