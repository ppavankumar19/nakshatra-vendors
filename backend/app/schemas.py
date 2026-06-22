from pydantic import BaseModel
from datetime import datetime


class CategoryBase(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {"from_attributes": True}


class CategoryWithCount(CategoryBase):
    vendor_count: int


class VendorBase(BaseModel):
    id: int
    name: str
    phone: str | None
    location: str | None
    category_id: int | None
    created_at: datetime | None

    model_config = {"from_attributes": True}


class VendorWithCategory(VendorBase):
    category: CategoryBase | None


class VendorList(BaseModel):
    vendors: list[VendorWithCategory]
    total: int
    page: int
    page_size: int


class Stats(BaseModel):
    total_vendors: int
    total_categories: int
    total_cities: int
