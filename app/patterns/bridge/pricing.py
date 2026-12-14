from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal


class VehicleCategoryImplementor(ABC):
    def __init__(self, daily_rate: Decimal):
        self.daily_rate = daily_rate

    @abstractmethod
    def category_name(self) -> str:
        pass


class SedanCategory(VehicleCategoryImplementor):
    def category_name(self) -> str:
        return "Sedan"


class SUVCategory(VehicleCategoryImplementor):
    def category_name(self) -> str:
        return "SUV"


class VanCategory(VehicleCategoryImplementor):
    def category_name(self) -> str:
        return "Van"


class LuxuryCategory(VehicleCategoryImplementor):
    def category_name(self) -> str:
        return "Luxury"


class RentalPlan(ABC):
    def __init__(self, category: VehicleCategoryImplementor):
        self.category = category

    @abstractmethod
    def calculate_charge(self, start_date: date, return_date: date) -> Decimal:
        pass


class DailyRental(RentalPlan):
    def calculate_charge(self, start_date: date, return_date: date) -> Decimal:
        rental_days = max(1, (return_date - start_date).days + 1)
        return self.category.daily_rate * rental_days


class WeeklyRental(RentalPlan):
    def calculate_charge(self, start_date: date, return_date: date) -> Decimal:
        rental_days = max(1, (return_date - start_date).days + 1)
        weeks, remainder = divmod(rental_days, 7)
        weekly_rate = self.category.daily_rate * Decimal("7") * Decimal("0.90")
        return weekly_rate * weeks + self.category.daily_rate * remainder


class MonthlyRental(RentalPlan):
    def calculate_charge(self, start_date: date, return_date: date) -> Decimal:
        rental_days = max(1, (return_date - start_date).days + 1)
        months, remainder = divmod(rental_days, 30)
        monthly_rate = self.category.daily_rate * Decimal("30") * Decimal("0.80")
        return monthly_rate * months + self.category.daily_rate * remainder
