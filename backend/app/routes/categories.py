from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import BusinessType, Vendor
from app.schemas import CategoryWithCount

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=list[CategoryWithCount])
def get_categories(db: Session = Depends(get_db)):
    results = (
        db.query(
            BusinessType,
            func.count(Vendor.id).label("vendor_count"),
        )
        .outerjoin(Vendor, Vendor.category_id == BusinessType.id)
        .group_by(BusinessType.id)
        .order_by(BusinessType.name)
        .all()
    )
    return [
        CategoryWithCount(id=bt.id, name=bt.name, slug=bt.slug, vendor_count=count)
        for bt, count in results
    ]


@router.get("/{slug}", response_model=CategoryWithCount)
def get_category(slug: str, db: Session = Depends(get_db)):
    result = (
        db.query(
            BusinessType,
            func.count(Vendor.id).label("vendor_count"),
        )
        .outerjoin(Vendor, Vendor.category_id == BusinessType.id)
        .filter(BusinessType.slug == slug)
        .group_by(BusinessType.id)
        .first()
    )
    if not result:
        raise HTTPException(status_code=404, detail="Category not found")
    bt, count = result
    return CategoryWithCount(id=bt.id, name=bt.name, slug=bt.slug, vendor_count=count)
