from datetime import date
from io import BytesIO

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_

from app.database import get_db
from app.models import Vendor, BusinessType
from app.schemas import VendorList, VendorWithCategory, CategoryBase

router = APIRouter(prefix="/api/vendors", tags=["vendors"])


def _build_query(db: Session, keyword: str, location: str, category: str):
    query = db.query(Vendor).options(joinedload(Vendor.category))
    if keyword:
        pattern = f"%{keyword}%"
        query = query.filter(
            or_(
                Vendor.name.ilike(pattern),
                Vendor.location.ilike(pattern),
            )
        )
    if location:
        query = query.filter(Vendor.location.ilike(f"%{location}%"))
    if category:
        query = query.join(BusinessType).filter(BusinessType.slug == category)
    return query


def _to_schema(vendor: Vendor) -> VendorWithCategory:
    return VendorWithCategory(
        id=vendor.id,
        name=vendor.name,
        phone=vendor.phone,
        location=vendor.location,
        category_id=vendor.category_id,
        created_at=vendor.created_at,
        category=CategoryBase.model_validate(vendor.category) if vendor.category else None,
    )


@router.get("/export")
def export_vendors(
    category: str = Query(default=""),
    keyword: str = Query(default=""),
    location: str = Query(default=""),
    db: Session = Depends(get_db),
):
    vendors = (
        _build_query(db, keyword, location, category)
        .order_by(Vendor.name)
        .all()
    )

    wb = Workbook()
    ws = wb.active
    ws.title = "Vendors"

    headers = ["#", "Company Name", "Phone", "Location", "Category", "Added Date"]
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(fill_type="solid", fgColor="EA580C")

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for row_idx, v in enumerate(vendors, 2):
        ws.cell(row=row_idx, column=1, value=row_idx - 1)
        ws.cell(row=row_idx, column=2, value=v.name)
        ws.cell(row=row_idx, column=3, value=v.phone or "")
        ws.cell(row=row_idx, column=4, value=v.location or "")
        ws.cell(row=row_idx, column=5, value=v.category.name if v.category else "")
        ws.cell(row=row_idx, column=6, value=v.created_at.strftime("%Y-%m-%d") if v.created_at else "")

    ws.column_dimensions["A"].width = 6
    ws.column_dimensions["B"].width = 42
    ws.column_dimensions["C"].width = 18
    ws.column_dimensions["D"].width = 32
    ws.column_dimensions["E"].width = 26
    ws.column_dimensions["F"].width = 14

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    today = date.today().strftime("%Y-%m-%d")
    filename = f"vendors_{category or 'all'}_{today}.xlsx"

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("", response_model=VendorList)
def get_vendors(
    category: str = Query(default=""),
    keyword: str = Query(default=""),
    location: str = Query(default=""),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = _build_query(db, keyword, location, category)
    total = query.count()
    vendors = (
        query.order_by(Vendor.name)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return VendorList(
        vendors=[_to_schema(v) for v in vendors],
        total=total,
        page=page,
        page_size=page_size,
    )
