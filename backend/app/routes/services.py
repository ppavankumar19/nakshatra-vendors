from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Service, VendorService, Vendor
from app.schemas import ServiceBase, ServiceWithVendors, BusinessTypeBase

router = APIRouter(prefix="/api/services", tags=["services"])


@router.get("", response_model=list[ServiceBase])
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).order_by(Service.name).all()


@router.get("/{slug}", response_model=ServiceWithVendors)
def get_service(slug: str, db: Session = Depends(get_db)):
    service = (
        db.query(Service)
        .options(joinedload(Service.business_type))
        .filter(Service.slug == slug)
        .first()
    )
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    vendors = (
        db.query(Vendor)
        .join(VendorService)
        .filter(VendorService.service_id == service.id)
        .order_by(Vendor.name)
        .all()
    )

    return ServiceWithVendors(
        id=service.id,
        name=service.name,
        slug=service.slug,
        business_type_id=service.business_type_id,
        business_type=BusinessTypeBase.model_validate(service.business_type),
        vendors=vendors,
    )
